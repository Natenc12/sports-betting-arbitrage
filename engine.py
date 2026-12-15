"""Event-time replay of a single full-game contract. No file or network access."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from itertools import groupby
from math import inf, isfinite
from typing import NamedTuple

BOOKS = ("bet365", "betmgm", "betrivers", "caesars", "draftkings", "fanatics", "fanduel")
MARKETS = ("spread", "total", "ml")
AGES = (5, 60, 120, 900)
DELAYS = (0, 50, 500, 1000, 5000, 15000, 30000, 60000, 120000, 300000)
EPS = 1e-9
BUDGET = 100
NET = 0.995  # one dollar of payout, less a hypothetical reserve
CUTOFF = 15 * 60 * 1000


class Contract(NamedTuple):
    game: str
    start: int
    market: int
    twice_line: int  # signed for the home team, zero for winner


class Event(NamedTuple):
    ms: int
    key: int  # 2 * book + 0 for home/over, + 1 for away/under
    decimal: float  # 0 withdraws a price
    size: float | None


class Rule(NamedTuple):
    age: int = 60
    backup: bool = True
    omit: str = ""
    since_change: bool = False


PRIMARY = Rule()


@dataclass(frozen=True)
class Entry:
    contract: Contract
    ms: int
    first: int
    second: int
    spare: int | None
    p: float
    q: float
    r: float | None
    first_ms: int
    second_ms: int

    @property
    def payout(self) -> float:
        return BUDGET / (self.p + self.q)

    @property
    def priority(self):
        return (self.ms, self.contract.market, self.contract.twice_line)


class Board:
    """Mutable as-of state. Entries store scalars, never a reference to this board."""

    def __init__(self):
        self.cost = [inf] * (2 * len(BOOKS))
        self.stamp = [-1] * (2 * len(BOOKS))
        self.changed = [-1] * (2 * len(BOOKS))
        self.now = -1

    def apply(self, ms: int, batch: Iterable[Event]) -> None:
        if ms <= self.now:
            raise ValueError("Each timestamp must be processed once, in order")
        self.now = ms
        for row in batch:
            k = row.key
            if row.ms != ms or not 0 <= k < len(self.stamp):
                raise ValueError("Invalid channel or timestamp")
            # No sequence is known inside a millisecond. Invalidate a repeated key.
            usable = self.stamp[k] != ms and isfinite(row.decimal) and row.decimal > 1.02
            value = 1.0 / row.decimal if usable else inf
            if self.cost[k] != value:
                self.changed[k] = ms
            self.cost[k] = value
            self.stamp[k] = ms

    def books(self, at: int, age: int, *, since_change=False) -> list[int]:
        if at < self.now:
            raise ValueError("Cannot query a future state at an earlier clock")
        oldest = at - 1000 * age
        clock = self.changed if since_change else self.stamp
        return [
            b
            for b in range(len(BOOKS))
            if clock[2 * b] >= oldest
            and clock[2 * b + 1] >= oldest
            and 1 - EPS <= self.cost[2 * b] + self.cost[2 * b + 1] <= 1.2 + EPS
        ]

    def cheapest(self, side: int, books: list[int]) -> int:
        # Books are in alphabetical order, also the price tie-break.
        return min((2 * b + side for b in books), key=self.cost.__getitem__)

    def entry(self, line: Contract, books: list[int]) -> Entry | None:
        if len(books) < 2:
            return None
        a, b = self.cheapest(0, books), self.cheapest(1, books)
        price = self.cost
        paid = price[a] + price[b]
        if a // 2 == b // 2 or not 1 / 1.05 - EPS <= paid < NET - EPS:
            return None
        payout = BUDGET / paid
        if payout * min(price[a], price[b]) < 1 - EPS:
            return None
        others = [v for v in books if v not in (a // 2, b // 2)]

        def rank(first: int):
            hedge = self.cheapest(1 - first % 2, others) if others else None
            margin = (NET - price[first] - price[hedge]) * payout if others else -inf
            return (round(margin, 10), -price[first], -(first % 2)), hedge

        left, right = rank(a), rank(b)
        i, j, (score, spare) = (a, b, left) if left[0] > right[0] else (b, a, right)
        if spare is not None and (score[0] < -EPS or payout * price[spare] < 1 - EPS):
            spare = None
        return Entry(
            line,
            self.now,
            i,
            j,
            spare,
            price[i],
            price[j],
            price[spare] if spare is not None else None,
            self.stamp[i],
            self.stamp[j],
        )


def clocks(events: Iterable[Event]):
    """Consume each batch before exposing a board. The same board is reused."""
    board = Board()
    for ms, batch in groupby(events, key=lambda event: event.ms):
        board.apply(ms, batch)
        yield board


def discover(line: Contract, events: Iterable[Event], *, comparisons=False) -> dict[Rule, Entry]:
    """First observations per rule on this contract, using only the current prefix."""
    found = {}
    for board in clocks(events):
        if board.now > line.start - CUTOFF:
            break
        ages = AGES if comparisons else (60,)
        for age in ages:
            books = board.books(board.now, age)
            if len(books) < 2:
                continue
            candidate = board.entry(line, books)
            if candidate:
                if comparisons:
                    found.setdefault(Rule(age, False), candidate)
                if candidate.spare is not None:
                    found.setdefault(Rule(age), candidate)
                    if not comparisons:
                        return found
            if comparisons and age == 60 and len(books) >= 3:
                # Removing old runs or a book can never make the cheapest pair cheaper.
                a = board.cheapest(0, books)
                b = board.cheapest(1, books)
                if board.cost[a] + board.cost[b] >= NET - EPS:
                    continue
                by_change = Rule(since_change=True)
                if by_change not in found:
                    newer = board.books(board.now, age, since_change=True)
                    alt = board.entry(line, newer)
                    if alt and alt.spare is not None:
                        found[by_change] = alt
                reporters = {k // 2 for k, ts in enumerate(board.stamp) if ts == board.now}
                for idx, omit in enumerate(BOOKS):
                    if reporters == {idx}:
                        continue
                    policy = Rule(omit=omit)
                    if policy not in found:
                        alt = board.entry(line, [v for v in books if v != idx])
                        if alt and alt.spare is not None:
                            found[policy] = alt
    return found


def keep_first(selected: dict, entries: dict[Rule, Entry]) -> None:
    """Collapse contracts to one alert per game and policy, independent of file order."""
    for policy, entry in entries.items():
        key = policy, entry.contract.game
        if key not in selected or entry.priority < selected[key].priority:
            selected[key] = entry


def trace(
    entry: Entry, events: Iterable[Event], delays=DELAYS, age=60, *, since_change=False
) -> list[dict]:
    """Buy the first side hypothetically. Reprice the other for the same payout."""
    board = Board()
    batches = groupby(events, key=lambda e: e.ms)
    following = next(batches, None)
    i, j = entry.first, entry.second
    first_break = second_break = None
    rows = []
    for delay in delays:
        at = entry.ms + delay
        if delay < 0 or (rows and delay <= rows[-1]["delay_ms"]):
            raise ValueError("Checkpoints must be nonnegative and strictly increasing")
        while following is not None and following[0] <= at:
            ms, changes = following
            board.apply(ms, changes)
            if ms > entry.ms:
                if board.cost[i] > entry.p + EPS and first_break is None:
                    first_break = ms - entry.ms
                if board.cost[j] > entry.q + EPS and second_break is None:
                    second_break = ms - entry.ms
            following = next(batches, None)

        valid = board.books(at, age, since_change=since_change)
        held = board.cost[i] <= entry.p + EPS and board.cost[j] <= entry.q + EPS
        current = held and i // 2 in valid and j // 2 in valid
        updated = board.stamp[i] > entry.ms and board.stamp[j] > entry.ms
        options = [v for v in valid if v != i // 2]
        cover = board.cheapest(j % 2, options) if options else None
        units = entry.payout
        stake = units * entry.p
        cost = units * board.cost[cover] if cover is not None else None
        rows.append(
            dict(
                game=entry.contract.game,
                delay_ms=delay,
                held=held,
                uninterrupted=first_break is None and second_break is None,
                first_break_ms=first_break,
                second_break_ms=second_break,
                current=current,
                refreshed=current and updated,
                first_age_ms=at - board.stamp[i],
                second_age_ms=at - board.stamp[j],
                first_cost=board.cost[i] if isfinite(board.cost[i]) else None,
                second_cost=board.cost[j] if isfinite(board.cost[j]) else None,
                cover=BOOKS[cover // 2] if cover is not None else None,
                cover_age_ms=at - board.stamp[cover] if cover is not None else None,
                cover_updated=cover is not None and board.stamp[cover] > entry.ms,
                first_stake=stake,
                second_stake=cost,
                net=NET * units - stake - cost if cost is not None else None,
                net_full=0.99 * units - stake - cost if cost is not None else None,
                exposed=stake if cost is None else 0.0,
            )
        )
    return rows
