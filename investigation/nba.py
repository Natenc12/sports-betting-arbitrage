"""Replay the 22 recorded NBA alerts of the reserved sample with the shared order simulator.

Four files in investigation/orders describe each alert, every eligible cover quote the
simulation saw, every order it sent and the saved outcome. The replay answers the callbacks
of investigation.sequence.sequential from those files at 5 ms each way. It checks that the
recorded orders, fills, costs and outcomes follow from the recorded inputs alone, signal by
signal, and that the totals match the published ledger tables.

The rules come from the reserved-sample design.

- Size is the smallest whole quantity from 5 to 100 that puts $1 on each side.
- Buy the cheaper alert price first, the lower contract key on a tie.
- After the acknowledgment, send the cheapest eligible cover at its current price. After a
  refusal returns, or after a look with no eligible quote, wait 25 ms. Stop after eight
  cover attempts.
- An order fills only if the venue quote on arrival is valid, at or below the limit and deep
  enough for the whole quantity. Nothing fills in part.
- Each share costs p + rate * p * (1 - p) at the submitted limit p. An opening also reserves
  half a cent per share. An uncovered opening pays nothing.
- Final scores grade positions only after every decision. Margin is home minus away.

Quotes pass through the simulator as floats, so prices carry at most four decimals and
round-trip exactly.

The replay confirms that recorded orders follow from recorded quotes. It cannot show that a
contract missing from offers.csv was truly ineligible, how unrecorded prices or queue
positions would have behaved, or whether a different order could have filled. It covers
these 22 triggers at 5 ms and reconstructs no other delay. Everything is an offline
historical simulation and no orders were sent.
"""

from __future__ import annotations

import argparse
import csv
import io
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path

from .scores import Ticket, cells, pays
from .sequence import sequential
from .tables import read, require, unique

DEFAULT = Path(__file__).parent / "orders"
LAG, WAIT, TRIES, SIGNALS = 5, 25, 8, 22
RESERVE = Decimal("0.005")
PLACES = Decimal("1E-10")
HEADERS = {
    "signals": "signal,game,day,panel,axis,quantity,rate,"
    "a,a_line,a_limit,b,b_line,b_limit,home,away",
    "offers": "signal,decision_ms,contract,line,price",
    "attempts": "signal,slot,contract,decision_ms,arrival_ms,limit,book,ask,depth",
    "results": "signal,opened,covered,slot,alternate,spent,net",
}
BOOKS = ("valid", "no_quote", "stale", "tied", "book")
OPPOSITE = {"above": "below", "below": "above"}


def cost(price, rate, quantity):
    """Cash for a fill at the submitted limit, including the posted fee."""
    return quantity * (price + rate * price * (1 - price))


def _between(axis, low, high):
    """Possible final values strictly between two valid lines. A margin is never zero."""
    return [
        x for x in range(math.floor(low) + 1, math.ceil(high)) if axis == "total" or x
    ]


def covers(axis, above, below):
    """True when a leg paying over one line or a leg paying under the other always pays."""
    return not _between(axis, below, above)


def doubles(axis, above, below):
    """True when some possible final score pays both legs."""
    return bool(_between(axis, above, below))


def _pair(side, line, other):
    """Order two lines as (above, below), given the side of the first."""
    return (line, other) if side == "above" else (other, line)


@dataclass(frozen=True)
class Attempt:
    """One order the simulator sent. Slot 0 opens and slots 1 to 8 try to cover."""

    slot: int
    contract: int
    line: Decimal
    decision: int  # ms after the first decision, on the recorder clock
    arrival: int  # ms, when the venue's own sequence decides the fill
    limit: Decimal
    book: str
    ask: Decimal | None
    depth: int | None
    failures: tuple  # why the order did not fill, empty when it filled
    charge: Decimal  # cash paid, zero for a failure


@dataclass(frozen=True)
class Signal:
    """One recorded alert with its replayed orders. Grades are attached after every decision."""

    key: str
    game: str
    day: str
    panel: str
    axis: str
    quantity: int
    rate: Decimal
    legs: dict  # contract -> (side, line, alert limit) for contracts a and b
    first: int  # the cheaper alert contract, bought first
    looks: tuple = ()  # (ms, ((contract, line, price), ...)) at every cover observation
    attempts: tuple = ()
    score: tuple = ()  # (home, away)
    initial: int = 0  # payout of the alert pair at the final score
    actual: int = 0  # payout of the legs actually held at the final score

    @property
    def other(self):
        return next(k for k in self.legs if k != self.first)

    @property
    def opened(self):
        return any(a.slot == 0 and not a.failures for a in self.attempts)

    @property
    def cover(self):
        return next((a for a in self.attempts if a.slot and not a.failures), None)

    @property
    def covered(self):
        return self.cover is not None

    @property
    def slot(self):
        return self.cover.slot if self.covered else 0

    @property
    def alternate(self):
        return self.covered and self.cover.contract != self.other

    @property
    def margin(self):
        """Minimum net if both alert limits had filled, after the reserve."""
        q = self.quantity
        paid = sum(cost(limit, self.rate, q) for *_, limit in self.legs.values())
        return q - paid - RESERVE * q

    @property
    def spent(self):
        return sum((a.charge for a in self.attempts), Decimal(0))

    @property
    def payout(self):
        """The payout guaranteed at every score."""
        return self.quantity if self.covered else 0

    @property
    def net(self):
        reserve = RESERVE * self.quantity if self.opened else 0
        return self.payout - self.spent - reserve

    @property
    def held(self):
        side, line, _ = self.legs[self.first]
        legs = [(side, line)] if self.opened else []
        return legs + ([(OPPOSITE[side], self.cover.line)] if self.covered else [])

    @property
    def double(self):
        """True when the held pair could pay twice at some score."""
        if not self.covered:
            return False
        (side, line), (_, other) = self.held
        return doubles(self.axis, *_pair(side, line, other))


def _table(root, name):
    with (Path(root) / f"{name}.csv").open(encoding="utf-8", newline="") as file:
        text = file.read()
    require("\r" not in text, f"{name}.csv must use LF line endings")
    header, *body = csv.reader(io.StringIO(text))
    require(
        ",".join(header) == HEADERS[name], f"{name}.csv header must be {HEADERS[name]}"
    )
    rows = []
    for n, values in enumerate(body, 2):
        require(
            len(values) == len(header),
            f"{name}.csv line {n} needs {len(header)} fields",
        )
        row = dict(zip(header, values))
        rows.append((f"{name}.csv line {n} ({row['signal']})", row))
    return rows


def _field(where, row, field, pattern=r"-?\d+(\.\d+)?"):
    text = row[field]
    require(
        re.fullmatch(pattern, text),
        f"{where}: {field} {text!r} is not in the agreed form",
    )
    return Decimal(text)


def _whole(where, row, field, pattern=r"\d+"):
    return int(_field(where, row, field, pattern))


def _key(where, row, field):
    """Contracts are short local keys. A long number would be an external identifier."""
    return _whole(where, row, field, r"\d{1,6}")


def _price(where, row, field):
    price = _field(where, row, field)
    require(
        0 < price < 1 and price.as_tuple().exponent >= -4,
        f"{where}: {field} {price} must lie between 0 and 1 with at most four decimals",
    )
    return price


def _line(where, row, field, axis):
    line = _field(where, row, field)
    require(
        abs(line) % 1 == Decimal("0.5") or (axis == "margin" and line == 0),
        f"{where}: {field} {line} must be a half point, or zero on the margin axis",
    )
    return line


def _alerts(rows):
    """Parse signals.csv and check the selection rules. Final scores are held apart."""
    alerts, scores = {}, {}
    for where, row in rows:
        key, axis = row["signal"], row["axis"]
        require(
            re.fullmatch(r"S\d\d", key) and key not in alerts,
            f"{where}: each signal needs a new key of the form Sxx",
        )
        require(
            re.fullmatch(r"nba-[a-z]+-[a-z]+-\d{4}-\d\d-\d\d", row["game"]),
            f"{where}: game must be a public NBA fixture slug",
        )
        require(
            re.fullmatch(r"\d{4}-\d\d-\d\d", row["day"]), f"{where}: day is YYYY-MM-DD"
        )
        require(row["panel"] in ("east", "late"), f"{where}: panel is east or late")
        require(axis in ("margin", "total"), f"{where}: axis is margin or total")
        q, rate = _whole(where, row, "quantity"), _field(where, row, "rate")
        require(0 <= rate < 1, f"{where}: rate {rate} lies outside 0 to 1")
        legs = {
            _key(where, row, leg): (
                side,
                _line(where, row, f"{leg}_line", axis),
                _price(where, row, f"{leg}_limit"),
            )
            for leg, side in (("a", "above"), ("b", "below"))
        }
        require(len(legs) == 2, f"{where}: a and b must be different contracts")
        (_, a_line, a_limit), (_, b_line, b_limit) = legs.values()
        require(
            covers(axis, a_line, b_line),
            f"{where}: the alert pair leaves a score unpaid",
        )
        low = min(a_limit, b_limit)
        require(
            5 <= q <= 100 and q * low >= 1 and (q == 5 or (q - 1) * low < 1),
            f"{where}: quantity {q} is not the smallest from 5 to 100 with $1 on each side",
        )
        first = min((limit, k) for k, (*_, limit) in legs.items())[1]
        alert = Signal(
            key, row["game"], row["day"], row["panel"], axis, q, rate, legs, first
        )
        require(
            alert.margin > 0,
            f"{where}: the alert prices leave no margin after the reserve",
        )
        alerts[key] = alert
        scores[key] = (_whole(where, row, "home"), _whole(where, row, "away"))
    keys = list(alerts)
    require(
        keys == [f"S{i:02d}" for i in range(1, len(keys) + 1)],
        "signals.csv must number its rows S01, S02 and onward in order",
    )
    days = [a.day for a in alerts.values()]
    require(days == sorted(days), "signals.csv must be ordered by day")
    return alerts, scores


def _offers(rows, alerts):
    """Parse offers.csv. Every quote must be a valid cover worth at least $1."""
    offers, order = defaultdict(list), []
    for where, row in rows:
        alert = alerts.get(row["signal"])
        require(alert is not None, f"{where}: unknown signal")
        ms, contract = _whole(where, row, "decision_ms"), _key(where, row, "contract")
        line, price = _line(where, row, "line", alert.axis), _price(where, row, "price")
        side, own, _ = alert.legs[alert.first]
        require(
            contract != alert.first,
            f"{where}: the opening contract cannot cover itself",
        )
        require(
            covers(alert.axis, *_pair(side, own, line)),
            f"{where}: contract {contract} at {line} leaves a final {alert.axis} unpaid",
        )
        require(
            alert.quantity * price >= 1, f"{where}: contract {contract} is under $1"
        )
        offers[alert.key].append((ms, contract, line, price))
        order.append((alert.key, ms, contract))
    require(
        order == sorted(set(order)),
        "offers.csv must be sorted by signal, decision_ms and contract with no repeats",
    )
    return offers


def _attempts(rows, alerts):
    """Parse attempts.csv. Each fill is derived later from the venue state on arrival."""
    attempts, order = defaultdict(dict), []
    for where, row in rows:
        alert = alerts.get(row["signal"])
        require(alert is not None, f"{where}: unknown signal")
        slot = _whole(where, row, "slot", r"\d")
        decision, arrival = (
            _whole(where, row, "decision_ms"),
            _whole(where, row, "arrival_ms"),
        )
        require(slot <= TRIES, f"{where}: slot {slot} exceeds {TRIES} cover attempts")
        require(
            decision == arrival - LAG,
            f"{where}: arrival must follow decision by {LAG} ms",
        )
        book, ask, depth = row["book"], None, None
        require(book in BOOKS, f"{where}: unknown book state {book!r}")
        if book == "valid":
            ask, depth = _price(where, row, "ask"), _whole(where, row, "depth")
            require(
                depth <= alert.quantity,
                f"{where}: depth must be capped at the quantity",
            )
        else:
            require(
                row["ask"] == row["depth"] == "",
                f"{where}: ask and depth must be blank",
            )
        attempts[alert.key][slot] = {
            "contract": _key(where, row, "contract"),
            "decision": decision,
            "arrival": arrival,
            "limit": _price(where, row, "limit"),
            "book": book,
            "ask": ask,
            "depth": depth,
        }
        order.append((alert.key, slot))
    require(
        order == sorted(set(order)),
        "attempts.csv must be sorted by signal and slot with no repeats",
    )
    return attempts


def _same_contracts(alerts, offers):
    """A contract key keeps one axis, side and line within a game."""
    meaning = {}
    for alert in alerts:
        cover = OPPOSITE[alert.legs[alert.first][0]]
        uses = [
            (k, (alert.axis, side, line)) for k, (side, line, _) in alert.legs.items()
        ]
        uses += [(c, (alert.axis, cover, line)) for _, c, line, _ in offers[alert.key]]
        for contract, use in uses:
            require(
                meaning.setdefault((alert.game, contract), use) == use,
                f"{alert.key}: contract {contract} changes axis, side or line in {alert.game}",
            )


def _failures(order, quantity):
    """All or none at the limit. A valid book can still fail on price, depth or both."""
    if order["book"] != "valid":
        return (order["book"],)
    checks = (
        ("price", order["ask"] > order["limit"]),
        ("depth", order["depth"] < quantity),
    )
    return tuple(cause for cause, failed in checks if failed)


def _describe(contract, decision, arrival, limit):
    return f"contract {contract} decided at {decision} ms, arriving {arrival} ms, limit {limit}"


def _decide(alert, offers, recorded):
    """Run the shared simulator on one alert, answering its callbacks from the recorded files."""
    key, q = alert.key, alert.quantity
    quotes = {(ms, contract): (line, price) for ms, contract, line, price in offers}
    looks, sent = [], []

    def observe(contract, now):
        if not looks or looks[-1] != now:
            looks.append(now)
        quote = quotes.get((now, contract))
        return None if quote is None else float(quote[1])

    def obtain(contract, arrival, limit):
        slot = len(looks)  # the opening precedes every look and cover k follows look k
        order = recorded.get(slot)
        mine = (contract, arrival - LAG, arrival, Decimal(repr(limit)))
        require(
            order is not None,
            f"{key}: slot {slot}, the simulator sends {_describe(*mine)}, "
            "which attempts.csv does not record",
        )
        kept = (order["contract"], order["decision"], order["arrival"], order["limit"])
        require(
            mine == kept,
            f"{key}: slot {slot}, the simulator sends {_describe(*mine)}. "
            f"attempts.csv records {_describe(*kept)}",
        )
        sent.append(slot)
        return None if _failures(order, q) else float(order["ask"])

    limits = {k: float(limit) for k, (*_, limit) in alert.legs.items()}
    compatible = sorted({contract for _, contract, _, _ in offers} | {alert.other})
    fills = sequential(
        0, alert.first, limits, compatible, LAG, observe, obtain, wait=WAIT, tries=TRIES
    )
    unsent = sorted(set(recorded) - set(sent))
    require(
        not unsent,
        f"{key}: attempts.csv records slots {unsent} the simulator never sends",
    )
    unseen = sorted({ms for ms, _ in quotes} - set(looks))
    require(
        not unseen, f"{key}: offers.csv has quotes at {unseen} ms, when no look happens"
    )
    filled = {slot for slot, *_ in fills}
    attempts = []
    for slot in sent:
        order = recorded[slot]
        if slot:
            line = quotes[order["decision"], order["contract"]][0]
        else:
            line = alert.legs[alert.first][1]
        failures = () if slot in filled else _failures(order, q)
        charge = Decimal(0) if failures else cost(order["limit"], alert.rate, q)
        attempts.append(
            Attempt(slot, line=line, failures=failures, charge=charge, **order)
        )
    seen = tuple(
        (ms, tuple((c, *quotes[ms, c]) for c in compatible if (ms, c) in quotes))
        for ms in looks
    )
    return replace(alert, looks=seen, attempts=tuple(attempts))


def _compare(decided, rows):
    """Check the replay against the saved outcome of every signal."""
    fields = ("opened", "covered", "slot", "alternate", "spent", "net")
    patterns = (r"[01]", r"[01]", r"\d", r"[01]", r"-?\d+\.\d{10}", r"-?\d+\.\d{10}")
    expected = {}
    for where, row in rows:
        key = row["signal"]
        require(
            key in decided and key not in expected,
            f"{where}: unknown or repeated signal",
        )
        expected[key] = tuple(
            _field(where, row, f, p) for f, p in zip(fields, patterns)
        )
    require(expected.keys() == decided.keys(), "results.csv needs one row per signal")
    for key, s in decided.items():
        mine = (s.opened, s.covered, s.slot, s.alternate, s.spent, s.net)
        for field, got, want in zip(fields, mine, expected[key]):
            got = got.quantize(PLACES) if field in ("spent", "net") else int(got)
            require(
                got == want,
                f"{key}: the replay gives {field} {got}, results.csv has {want}",
            )


def _grade(alert, home, away):
    """Attach final-score payouts. Called only after every decision is fixed."""
    require(home != away, f"{alert.key}: an NBA game cannot end level")
    value = home - away if alert.axis == "margin" else home + away

    def pays(legs):
        won = (value > line if side == "above" else value < line for side, line in legs)
        return alert.quantity * sum(won)

    initial = pays((side, line) for side, line, _ in alert.legs.values())
    return replace(alert, score=(home, away), initial=initial, actual=pays(alert.held))


def replay(root=DEFAULT):
    """Rebuild every recorded decision under root, check each against results.csv, then grade.

    Returns one Signal per alert in file order. Raises ValueError naming the signal, slot and
    field of the first disagreement.
    """
    alerts, scores = _alerts(_table(root, "signals"))
    offers = _offers(_table(root, "offers"), alerts)
    recorded = _attempts(_table(root, "attempts"), alerts)
    _same_contracts(alerts.values(), offers)
    decided = {key: _decide(a, offers[key], recorded[key]) for key, a in alerts.items()}
    _compare(decided, _table(root, "results"))
    fixtures = {}
    for key, s in decided.items():
        require(s.game.endswith("-" + s.day), f"{key}: day differs from fixture date")
        home, away = scores[key]
        facts = {"panel": s.panel, "home": home, "away": away}
        first = fixtures.setdefault(s.game, facts)
        for name, value in facts.items():
            require(first[name] == value, f"{key}: {name} differs within {s.game}")
    return [_grade(s, *scores[key]) for key, s in decided.items()]


def _totals(part):
    opened = [s for s in part if s.opened]
    spent = sum((s.spent for s in part), Decimal(0))
    floor = sum(s.payout for s in part) - spent
    return {
        "opened": len(opened),
        "covered": sum(s.covered for s in part),
        "spent": spent,
        "floor": floor,
        "net": sum((s.net for s in part), Decimal(0)),
        "cent": floor - 2 * RESERVE * sum(s.quantity for s in opened),
    }


def _check(table, row, values):
    for column, value in values.items():
        require(
            Decimal(row[column]) == value,
            f"{table}.csv {column} is {row[column]}, the replay gives {value}",
        )


def _game_bounds(signals):
    """Use one legal final score per game, weighting every leg by its own share count."""
    by_game = defaultdict(list)
    for s in signals:
        for side, line in s.held:
            # An outright win is a half-point spread in a sport with no ties.
            cut = 0.5 if s.axis == "margin" and line == 0 else float(line)
            ticket = Ticket(s.axis, ">" if side == "above" else "<", cut)
            by_game[s.game].append((ticket, s.quantity))
    low = high = 0
    for legs in by_game.values():
        tickets = [ticket for ticket, _ in legs]
        payouts = [
            sum(q * pays(ticket, *score) for ticket, q in legs)
            for _, _, score in cells(tickets)
            if score is not None
        ]
        low += min(payouts)
        high += max(payouts)
    return low, high


def reconcile(signals):
    """Match replayed signals to the published 5 ms tables and return the pooled net."""
    require(
        len(signals) == SIGNALS,
        f"expected {SIGNALS} recorded triggers, got {len(signals)}",
    )
    held = [s for s in signals if s.opened]
    t = _totals(signals)
    pooled = {
        "n": len(signals),
        "games": len({s.game for s in signals}),
        "days": len({s.day for s in signals}),
        "opened": t["opened"],
        "covered": t["covered"],
        "open": t["opened"] - t["covered"],
        "alt": sum(s.alternate for s in signals),
        "paid": t["spent"],
        "floor": t["floor"],
        "stress": t["net"],
        "stress10": t["cent"],
    }
    (row,) = read(
        "basketball", sample="reserved", order="cheap", series="dense", lag=LAG
    )
    _check("basketball", row, pooled)

    rows = read("retries", lag=LAG)
    require(
        {s.slot for s in signals} <= {int(r["slot"]) for r in rows},
        "retries.csv lacks a slot",
    )
    for r in rows:
        part = [s for s in signals if s.slot == int(r["slot"])]
        p = _totals(part)
        by_slot = {
            "alerts": len(part),
            "opened": p["opened"],
            "covered": p["covered"],
            "spent": p["spent"],
            "floor": p["floor"],
            "half_cent": p["net"],
            "one_cent": p["cent"],
            "negative_before_reserve": sum(
                s.opened and s.payout < s.spent for s in part
            ),
            "negative_after_reserve": sum(s.net < 0 for s in part),
        }
        _check("retries", r, by_slot)

    joint_min, joint_max = _game_bounds(held)
    twice = sum(s.covered and s.actual == 2 * s.quantity for s in signals)
    graded = {
        "signals": len(signals),
        "openings": len(held),
        "active_games": len({s.game for s in held}),
        "possible_double": sum(s.double for s in held),
        "graded_double": twice,
        "payout": sum(s.payout for s in held),
        "joint_payout": joint_min,
        "max_payout": joint_max,
        "graded_payout": sum(s.actual for s in held),
        "stress": t["net"],
    }
    (row,) = read("nba_scores", lag=LAG)
    _check("nba_scores", row, graded)

    days = unique(read("nba_dates", style="cheap"), "day")
    require(
        {(s.day,) for s in signals} <= set(days),
        "a signal falls outside the planned dates",
    )
    for (day,), r in days.items():
        part = [s for s in signals if s.day == day]
        d = _totals(part)
        dated = {
            "known": len(part),
            "opened": d["opened"],
            "exposed": d["opened"] - d["covered"],
            "stress": d["net"],
        }
        _check("nba_dates", r, dated)
    return t["net"].quantize(PLACES)


def verify(root=DEFAULT):
    """Replay the recorded files, reconcile them with the ledger and return the pooled net."""
    return reconcile(replay(root))


def _and(words):
    words = list(words)
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def _outcome(s):
    if not s.opened:
        return "not opened, " + _and(s.attempts[0].failures)
    if not s.covered:
        return "never covered"
    return f"try {s.slot}" + (", substitute" if s.alternate else "")


def summary(signals):
    """Per-signal results followed by totals by cover attempt and panel."""
    out = [
        f"Reserved NBA sample. {len(signals)} recorded alerts replayed at {LAG} ms each way.",
        "Historical simulation on recorded quotes. Each order fills in full at its limit or fails.",
        "",
        (
            f"{'Signal':<6}  {'Day':<10}  {'Game':<7}  {'Axis':<6}  {'Qty':>3}  "
            f"{'At alert':>10}  {'Outcome':<18}  {'Covered':>7}  {'Spent':>11}  {'Net':>10}  "
            "Pays alert / held"
        ),
    ]
    for s in signals:
        done = f"{s.cover.arrival} ms" if s.covered else "-"
        out.append(
            f"{s.key:<6}  {s.day:<10}  {s.game[4:-11]:<7}  {s.axis:<6}  {s.quantity:>3}  "
            f"{s.margin:>+10.7f}  {_outcome(s):<18}  {done:>7}  {s.spent:>11.7f}  "
            f"{s.net:>+10.7f}  {s.initial:>4} / {s.actual}"
        )
    groups = [
        (f"Covered on try {k}", [s for s in signals if s.covered and s.slot == k])
        for k in sorted({s.slot for s in signals if s.covered})
    ]
    groups += [
        ("Covered after a retry", [s for s in signals if s.slot > 1]),
        ("Opened, never covered", [s for s in signals if s.opened and not s.covered]),
        ("Not opened", [s for s in signals if not s.opened]),
    ]
    for panel in sorted({s.panel for s in signals}):
        groups.append(
            (f"{panel.capitalize()} panel", [s for s in signals if s.panel == panel])
        )
    groups.append(("All signals", signals))
    out += [
        "",
        f"{'Group':<22}  {'Signals':>7}  {'Opened':>6}  {'Spent':>12}  {'Net':>11}",
    ]
    for label, part in groups:
        if part:
            t = _totals(part)
            out.append(
                f"{label:<22}  {len(part):>7}  {t['opened']:>6}  "
                f"{t['spent']:>12.7f}  {t['net']:>+11.7f}"
            )
    opened = [s for s in signals if s.opened]
    orders = [a for s in signals for a in s.attempts]
    causes = Counter(c for a in orders for c in a.failures)
    arrivals = [s.cover.arrival for s in signals if s.covered]
    out += [
        "",
        (
            f"At the alert prices the {len(signals)} pairs showed "
            f"{sum(s.margin for s in signals):+.7f} after the reserve, "
            f"{sum(s.margin for s in opened):+.7f} for the {len(opened)} that opened."
        ),
        (
            f"The simulator sent {len(orders)} orders and {sum(not a.failures for a in orders)} "
            "filled."
        ),
    ]
    if causes:
        failed = _and(f"{cause} ({n})" for cause, n in sorted(causes.items()))
        out.append(f"The others failed on {failed}.")
    if arrivals:
        out.append(
            f"Covers arrived from {min(arrivals)} to {max(arrivals)} ms after the alert."
        )
    out.append(
        f"Final scores, applied after every decision, give ${sum(s.initial for s in signals)} "
        f"to the alert pairs and ${sum(s.actual for s in opened)} to the held positions. "
        f"The net counts the guaranteed ${sum(s.payout for s in opened)}. "
        f"{sum(s.double for s in opened)} held positions could have paid twice and "
        f"{sum(s.covered and s.actual == 2 * s.quantity for s in opened)} did."
    )
    low, high = _game_bounds(signals)
    out.append(
        f"With one common score per game, the payout ranges from ${low} to ${high}."
    )
    return "\n".join(out)


def _arrival(a, quantity):
    if a.book != "valid":
        return f"{a.arrival:>6}  arrive  venue quote {a.book}, failed"
    if a.failures:
        result = "failed on " + _and(a.failures)
    else:
        fee = a.charge - quantity * a.limit
        result = f"filled, charged {a.charge:.10f} including fee {fee:.10f}"
    return (
        f"{a.arrival:>6}  arrive  ask {a.ask}, {a.depth} of {quantity} shares, {result}"
    )


def follow(s):
    """Every decision for one signal, including failures, changing limits and charges."""
    q = s.quantity
    side, line, limit = s.legs[s.first]
    alert_cover = s.legs[s.other][2]
    pair = " and ".join(f"k{k} {d} {ln} at {lm}" for k, (d, ln, lm) in s.legs.items())
    out = [
        (
            f"{s.key}  {s.game}  {s.day}  {s.panel} panel  {s.axis}  {q} shares  "
            f"fee rate {s.rate}"
        ),
        f"Alert pair {pair}. Minimum net after the reserve {s.margin:+.10f}.",
        "Looks read the recorder's quotes. Arrivals read the venue's own sequence.",
        "",
        f"{'ms':>6}  step",
        f"{0:>6}  decide  buy k{s.first} {side} {line} at limit {limit}, the cheaper price",
    ]
    attempts = {a.slot: a for a in s.attempts}
    out.append(_arrival(attempts[0], q))
    for slot, (ms, quotes) in enumerate(s.looks, 1):
        a = attempts.get(slot)
        if a is None:
            out.append(f"{ms:>6}  look    no eligible cover, wait {WAIT} ms")
            continue
        seen = ", ".join(f"k{c} {OPPOSITE[side]} {ln} at {p}" for c, ln, p in quotes)
        out += [
            f"{ms:>6}  look    {seen}",
            (
                f"{ms:>6}  decide  buy k{a.contract} at limit {a.limit}, "
                f"{a.limit - alert_cover:+} against the alert's cover price"
            ),
            _arrival(a, q),
        ]
    out.append("")
    if not s.opened:
        out.append("Not opened. Nothing was spent and no cover was sought.")
    elif s.covered:
        how = "a substitute contract" if s.alternate else "the alert's other contract"
        out.append(
            f"Covered on try {s.slot} with {how}. Spent {s.spent:.10f}, "
            f"net {s.net:+.10f} against {s.margin:+.10f} at the alert prices."
        )
    else:
        out.append(f"Never covered. The opening counts as lost. Net {s.net:+.10f}.")
    home, away = s.score
    out += [
        f"Reserve {RESERVE * q if s.opened else Decimal(0):f} for this position.",
        (
            f"Final score home {home}, away {away}, margin {home - away:+d}, "
            f"total {home + away}, graded only after the decisions above."
        ),
        f"The alert pair would pay ${s.initial}. The held position pays ${s.actual}.",
    ]
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="python3 -m investigation.nba",
        description="Replay the recorded NBA alerts of the reserved sample at 5 ms each way.",
    )
    parser.add_argument(
        "--signal", metavar="Sxx", help="follow one alert through every step"
    )
    parser.add_argument(
        "--root", type=Path, default=DEFAULT, help="folder with the order files"
    )
    args = parser.parse_args(argv)
    signals = replay(args.root)
    net = reconcile(signals)
    if args.signal is None:
        print(summary(signals))
    else:
        chosen = {s.key: s for s in signals}.get(args.signal.upper())
        if chosen is None:
            parser.error(
                f"unknown signal {args.signal}, choose S01 to {signals[-1].key}"
            )
        print(follow(chosen))
    print(
        "\nEvery row matches results.csv and the totals match the published ledger. "
        f"Pooled net {net:+.7f}.\nThe files cannot show quotes the source filtered out, "
        "unrecorded prices, or fills that other orders might have received."
    )


if __name__ == "__main__":
    main()
