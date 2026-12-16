"""Account for different units separately. Recompute publication results from released tables."""

from __future__ import annotations

from collections import Counter
from decimal import Decimal
from itertools import combinations
from statistics import median

from . import costs, earnings, nba
from .archive import MANIFEST, audit
from .scores import MONTREAL, payoff_floor
from .tables import close, read, require, total, unique


def recordings():
    data = read("recordings")
    unique(data, "hour_utc")
    unique(data, "sha256")
    hours = {r["hour"] for r in read("benchmark")}
    for r in data:
        require(r["hour_utc"] not in hours, "The recording and timing windows overlap")
        require(
            (r["sample"] == "soccer") == bool(r["pregame"]), "Pregame recording scope"
        )
        selected = int(r["selected"]) + int(r["pregame"] or "0")
        require(0 <= selected <= int(r["source_rows"]), "Extract outside source count")
    pregame = sum(int(r["pregame"] or "0") for r in data)
    return (
        len(data),
        int(total(data, "source_rows")),
        int(total(data, "selected")),
        pregame,
    )


def soccer():
    """Reconcile each soccer group with the payout its contracts allow.

    A set holds five shares on each of home, draw and away. Exactly one result
    happens, so a complete YES set pays one contract and a complete NO set pays two.
    """
    shares = Decimal(5)
    complete = {"yes": shares, "no": 2 * shares}
    summary = read("soccer")
    bins = unique(summary, "outcome")
    require(
        set(bins) == {("first",), ("retry",), ("exposed",), ("none",)}, "Soccer groups"
    )
    n = int(total(summary, "matches"))
    scope = read("soccer_scope")
    require(
        total(scope, "games_hit") == n + 1,
        "One first signal preceded scheduled kickoff",
    )
    require(
        total(scope, "dates") == len(read("recordings", sample="soccer")),
        "Recording days",
    )
    for item in summary:
        label = item["outcome"]
        matches, yes, no = (int(item[k]) for k in ("matches", "yes", "no"))
        require(
            min(yes, no) >= 0 and yes + no == matches,
            f"YES and NO sets must add up to the {label} matches",
        )
        cost, floor, grade, ceiling, payout = (
            Decimal(item[k]) for k in ("cost", "low", "gain", "high", "payout")
        )
        require(
            cost + grade == payout,
            f"Cost plus gain must equal payout for {label}",
        )
        require(floor <= grade <= ceiling, "Soccer settlement outside possible range")
        require(payout % shares == 0, f"Whole contracts of five shares for {label}")
        full = yes * complete["yes"] + no * complete["no"]
        if label in ("first", "retry"):
            require(floor == ceiling, "A covered position has one possible payout")
            require(
                payout == full,
                f"A complete set pays $5 for YES and $10 for NO in {label}",
            )
        elif label == "exposed":
            # Each partial set can land one contract either way, depending on the score.
            least, most = cost + floor, cost + ceiling
            require(
                ceiling - floor == shares * matches
                and 0 <= least <= payout <= most <= full
                and least <= full - shares * matches,
                "Exposed payout outside what the held legs allow",
            )
        else:
            require(
                all(
                    Decimal(item[k]) == 0
                    for k in ("cost", "gain", "improved", "low", "high", "payout")
                ),
                "Unfilled matches cost and pay nothing",
            )
        if label in ("first", "retry", "exposed"):
            require(
                Decimal(item["improved"]) >= grade,
                f"Price improvement cannot lower the gain for {label}",
            )
    return n, *(round(total(summary, k), 2) for k in ("ideal", "gain", "low", "high"))


def grades():
    marks = read("grades")
    n, conflict = (int(total(marks, k)) for k in ("compared", "conflict"))
    for r in read("grade_dates"):
        require(int(r["compared"]) + int(r["unmatched"]) == conflict, "Date offsets")
        require(
            0 <= int(r["matches"]) <= int(r["compared"]),
            "Grade matches exceed comparisons",
        )
    (following,) = read("grade_dates", days=1)
    dates = read("lineup_dates")
    unique(dates, "day")
    for s in read("lineups", group="combined"):
        part = [r for r in dates if r["phase"] == s["phase"]]
        for key in ("entries", "games", "wins", "losses", "net"):
            close(total(part, key), s[key], "Lineup totals for " + s["phase"])
    return (
        n,
        conflict,
        int(following["matches"]),
        int(total(dates, "entries")),
        total(dates, "net") * 100 / total(dates, "entries"),
    )


def retail_margins(cells):
    """Sum all windows before rounding to cents, holding selection fixed."""
    return total(cells, "half_cent"), total(cells, "one_cent")


def retail():
    cells = read("competitions")
    unique(cells, "period", "league")
    for r in cells:
        counts = [
            int(r[k]) for k in ("boards", "games", "buffered", "decisions", "checked")
        ]
        require(counts == sorted(counts, reverse=True) and counts[-1] >= 0, str(r))
        for field, rate in (("half_cent", "0.005"), ("one_cent", "0.01")):
            # Three amounts per decision, each rounded to ten decimal places.
            rounding = Decimal("0.00000000015") * counts[-1]
            net = Decimal(r["payout"]) * (1 - Decimal(rate)) - Decimal(r["outlay"])
            close(net, r[field], f"{r['period']} {r['league']} {field}", rounding)
    for label in ("first", "twice"):
        require(
            total(read("pools", strategy=label, period="total"), "n_sets")
            == 2**10 - 11,
            "Book combinations",
        )
    return tuple(
        int(total(cells, k))
        for k in ("boards", "games", "buffered", "decisions", "checked")
    )


def checkpoints():
    paths = read("checkpoints")
    primary = unique(read("alerts", age=60, screen="zero"), "sport", "game")
    observed = unique(paths, "sport", "game", "ms")
    summary = unique(read("clocks", mode="start", age=60, screen="zero"), "sport", "ms")
    delays = (0, 50, 500, 1000, 5000, 15000, 30000, 60000, 120000, 300000)
    require(
        set(observed) == {(*key, str(t)) for key in primary for t in delays},
        "Missing checkpoint",
    )
    for row in paths:
        known = row["known"] == "True"
        require(
            known == bool(row["net"]) == bool(row["cover"]), "Priced amounts disagree"
        )
        require(
            (row["fresh_pair"] == "True")
            == (row["both_fresh"] == row["both_report"] == "True"),
            "New qualifying pair requires two updates on qualifying boards",
        )
        require(
            row["held"] == "True"
            or row["uninterrupted"] == row["both_fresh"] == "False",
            "A worse endpoint cannot be uninterrupted or current",
        )
        close(row["lost"], 0 if known else row["first_stake"], "Uncovered amount")
        close(
            row["floor"],
            row["net"] if known else -Decimal(row["lost"]),
            "Endpoint downside",
        )
    for (sport, ms), r in summary.items():
        part = [t for t in paths if t["sport"] == sport and t["ms"] == ms]
        require(len(part) == int(r["n"]), "Different decision count")
        for field, col in (
            ("held", "held"),
            ("valid", "both_fresh"),
            ("renewed", "fresh_pair"),
            ("unbroken", "uninterrupted"),
            ("reported", "both_report"),
            ("known", "known"),
        ):
            require(
                sum(t[col] == "True" for t in part) == int(r[field]),
                f"{sport} {ms} {field}",
            )
        close(total([t for t in part if t["net"]], "net"), r["priced"], "Priced covers")
        close(total(part, "lost"), r["exposed"], "Missing covers")
        close(total(part, "floor"), r["floor"], "Combined downside")
    return paths


def mainlines(counts):
    fixtures = unique(read("fixtures"), "sport", "game")
    alerts = unique(read("alerts"), "sport", "game", "age", "screen")
    grouped = Counter()
    for (sport, game, age, screen), r in alerts.items():
        require(fixtures[sport, game]["ok"] == "True", "Ineligible game")
        require(
            int(fixtures[sport, game]["start_ms"]) - int(r["ts"]) >= 900_000,
            "Late signal",
        )
        require(
            r["left"] != r["right"]
            and (screen != "zero" or r["spare"] not in ("", r["left"], r["right"])),
            "Backups must be distinct",
        )
        grouped[sport, age, screen] += 1
    published = {
        (r["sport"], r["age"], r["screen"]): int(r["n"])
        for r in read("clocks", mode="start", ms=0)
    }
    require(grouped == published, "Different starts")
    for sport in ("mlb", "cfb", "nfl"):
        require(
            total(read("fixtures", sport=sport), "records")
            == counts[sport + "-mainlines"]["rows"],
            "Fixture count disagrees with file records",
        )
    for row in read("sizes"):
        require(
            sum(int(row[k]) for k in ("missing", "zero", "positive"))
            == int(row["priced"])
            <= int(row["rows"]),
            "Price-size coverage",
        )
    paths = checkpoints()
    five = [p for p in paths if p["ms"] == "5000"]
    return (
        len(alerts),
        len(paths),
        len(five),
        sum(p["held"] == "True" for p in five),
        sum(p["fresh_pair"] == "True" for p in five),
    )


def exchange():
    for item in read("basketball", sample="reserved", series="dense", order="cheap"):
        lag = item["lag"]
        part = read("retries", lag=lag)
        for r in part:
            require(
                0
                <= int(r["negative_before_reserve"])
                <= int(r["negative_after_reserve"])
                <= int(r["opened"]),
                "Bad retry counts",
            )
        (score,) = read("nba_scores", lag=lag)
        for key, col in (
            ("signals", "n"),
            ("openings", "opened"),
            ("stress", "stress"),
        ):
            close(score[key], item[col], "Replay grades " + lag)
        bounds = [
            int(score[k])
            for k in ("payout", "joint_payout", "graded_payout", "max_payout")
        ]
        require(bounds == sorted(bounds), "Impossible payout bounds")
        close(
            Decimal(item["paid"]) + Decimal(item["floor"]),
            bounds[0],
            "One payout per pair",
        )
        require(
            0
            <= int(score["graded_double"])
            <= int(score["possible_double"])
            <= int(item["opened"]),
            "Extra payouts",
        )
        for k, col in (
            ("n", "alerts"),
            ("opened", "opened"),
            ("covered", "covered"),
            ("stress", "half_cent"),
            ("stress10", "one_cent"),
            ("floor", "floor"),
            ("paid", "spent"),
        ):
            close(total(part, col), item[k], "Retry summary for " + lag + " ms")
    for style in ("cheap", "together"):
        (trial,) = read(
            "basketball", sample="reserved", series="dense", order=style, lag=5
        )
        days = read("nba_dates", style=style)
        require(len(unique(days, "day")) == 25, "Scheduled dates")
        for key, col in (
            ("stress", "stress"),
            ("known", "known"),
            ("opened", "opened"),
            ("open", "exposed"),
        ):
            close(total(days, col), trial[key], style + " dates")
    for r in read("purchases"):
        require(
            sum(Decimal(r[k]) for k in ("pos", "zero", "neg")) == Decimal(r["matched"]),
            "Pairs",
        )
        require(
            int(r["signals_with_match"]) <= int(r["checked"]) <= int(r["total"]),
            "Matched signals",
        )
    require(
        payoff_floor(MONTREAL)[0] == 1,
        "Basket must have a payout in every no-tie score",
    )
    require(
        all(payoff_floor(s)[0] == 0 for s in combinations(MONTREAL, 3)),
        "Any three can lose",
    )
    return int(total(read("states"), "states")), total(
        read("nba_dates", style="cheap"), "stress"
    )


def receipts():
    pooled = read("common_scores")
    unique(pooled, "sample")
    require({p["sample"] for p in pooled} == {"original", "reserved"}, "Pair samples")
    for r in pooled:
        group = r["sample"]
        (p,) = read("purchases", sample=group, clock="ts", series="dense")
        (b,) = read("balanced", sample=group, series="dense", scope="all")
        lots = read("quantities", sample=group)
        require(len(unique(lots, "size")) == 2, "Equal and unequal sizes")
        for key, field in (
            ("pairs", "matched"),
            ("signals", "signals_with_match"),
            ("games", "games_with_match"),
            ("separate", "floor"),
            ("at_score", "realized"),
        ):
            close(r[key], p[field], f"Receipts {group} {key}")
        for key, field in (
            ("pairs", "groups"),
            ("positive", "positive"),
            ("floor", "floor"),
            ("balanced", "balanced"),
            ("optimum", "optimum"),
        ):
            close(total(lots, key), b[field], f"Amounts {group} {key}")
        close(b["floor"], r["separate"], "Different pair minima")
        for middle in ("per_signal", "per_address_game"):
            amounts = [
                Decimal(r[k]) for k in ("separate", middle, "per_game", "at_score")
            ]
            require(amounts == sorted(amounts), "Pooling cannot lower the minimum")
    return tuple(total(pooled, k) for k in ("separate", "per_game", "at_score"))


def completion():
    batches = [r for r in read("completion") if int(r["iteration"]) > 0]
    times = [int(r["completion_ns"]) for r in batches]
    require(
        all(int(r["completion_ns"]) >= int(r["service_ns"]) >= 0 for r in batches),
        "Backlog",
    )
    hours = [r for r in read("benchmark") if int(r["iteration"]) > 0]
    return (
        len(batches),
        median(times),
        max(times),
        max(int(r["queue_p99_ns"]) for r in hours),
        sum(int(r["queue_max_ns"]) > 5_000_000 for r in hours),
        max(int(r["queue_max_ns"]) for r in hours),
    )


def compute():
    runs = read("benchmark")
    reference = {}
    elapsed = []
    for iteration in range(6):
        hours = [r for r in runs if int(r["iteration"]) == iteration]
        workload = {
            k: tuple(
                int(r[col]) for col in ("rows", "games", "alerts", "batches", "checks")
            )
            for k, r in unique(hours, "hour").items()
        }
        require(len(workload) == 22, "Incomplete benchmark")
        if iteration == 0:
            reference = workload
        else:
            require(reference == workload, "Workload changed between passes")
            elapsed.append(total(hours, "work_ns") / 1_000_000_000)
        signals = read("completion", iteration=iteration)
        require(len(unique(signals, "alert")) == total(hours, "alerts"), "Signal count")
    one = read("benchmark", iteration=1)
    return int(total(one, "rows")), int(total(one, "checks")), median(elapsed)


def report():
    counts, errors = audit(MANIFEST)
    require(not errors, "\n".join(errors))
    size = sum(counts.values(), Counter())
    print(
        f"SmartStake   {size['rows']:,} rows in {size['files']} files (manifest only)"
    )
    hours, raw, kept, pre = recordings()
    print(
        f"Exchange     {raw:,} rows in {hours} full hours, {kept:,} selected, {pre:,} in a separate pregame extract"
    )
    compared, disputed, next_day, entries, rate = grades()
    print(
        f"MLB scores   {compared:,} independent comparisons, {disputed:,} disputes, {next_day:,} match next day"
    )
    print(f"Lineups      {entries} entries, {rate:+.2f}%")
    n, ideal, result, low, high = soccer()
    print(
        f"Soccer       {n} matches, {ideal:+.2f} at discovery, {result:+.2f} at scores, range [{low:+.2f}, {high:+.2f}]"
    )
    boards, games, gaps, decisions, checked = retail()
    print(
        f"Retail       {boards:,} comparisons, {games:,} IDs, {gaps} with a gap, {decisions} first decisions, {checked} checked"
    )
    half, full = retail_margins(read("competitions"))
    print(
        f"Before data  {half:+.2f} after a half-cent reserve, {full:+.2f} after a full cent"
    )
    alerts, paths, n, held, renewed = mainlines(counts)
    print(
        f"Mainlines    {alerts} decisions across eight rules, {paths} primary checkpoints"
    )
    print(
        f"Five seconds {held}/{n} at limits, {renewed}/{n} with two new qualifying reports"
    )
    m = costs.check()
    print(
        f"Best month   {m.games} games, ${m.net(50):+.2f} at 50 bp, ${m.net(100):+.2f} at 100 bp"
    )
    states, net = exchange()
    print(f"Score test   {states:,} states including empty intervals")
    original = earnings.original()
    replayed = nba.verify()
    require(replayed == net, f"NBA replay {replayed} differs from ledger {net}")
    print(f"NBA at 5 ms each way   original ${original:+.2f}   repeat ${replayed:+.2f}")
    separate, joint, actual = receipts()
    print(
        f"Completed pairs   sum of minima {separate:+.6f}, shared score {joint:+.6f}, on final scores {actual:+.6f}"
    )
    count, typical, longest, p99, delayed, worst = completion()
    print(
        f"{count} alert timings   median {typical} ns, max {longest} ns. All batches: worst hourly p99 {p99} ns, {delayed} of 110 hour runs with delays over 5 ms, max {worst} ns"
    )
    records, checks, seconds = compute()
    print(
        f"One CPU pass   {records:,} rows, {checks:,} pair checks, {seconds:.2f} s median"
    )
    print("Publication arithmetic checked. No external inputs read or orders sent.")
