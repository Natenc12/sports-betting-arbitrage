"""Descriptive sensitivity checks. None of these choose or change a primary alert."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from math import fsum, isfinite

from study.engine import EPS, Entry, Event, clocks


def new_reports(entry: Entry, events: list[Event], start: int) -> int:
    """How many of the two named sides have a usable report in (start, start+5s]?"""
    window = (e for e in events if start < e.ms <= start + 5000)
    seen = set()
    for board in clocks(window):
        for key in (entry.first, entry.second):
            if board.stamp[key] == board.now and isfinite(board.cost[key]):
                seen.add(key)
    return len(seen)


def match(entry: Entry, events: list[Event]) -> dict:
    """Select the closest earlier ordinary clock without inspecting its follow-up."""
    i, j = entry.first, entry.second
    age1 = entry.ms - entry.first_ms
    age2 = entry.ms - entry.second_ms
    best = None
    for state in clocks(events):
        t = state.now
        if t > entry.ms - 60000:
            break
        if t < entry.ms - 7200000:
            continue
        a, b = t - state.stamp[i], t - state.stamp[j]
        if (a == 0, b == 0) != (age1 == 0, age2 == 0):
            continue
        if max(abs(a - age1), abs(b - age2)) > 15000:
            continue
        valid = state.books(t, 60)
        if i // 2 not in valid or j // 2 not in valid or state.cost[i] + state.cost[j] < 1 - EPS:
            continue
        choice = (abs(a - age1) + abs(b - age2), -t, a, b)
        if best is None or choice < best:
            best = choice

    control = -best[1] if best else None
    return dict(
        game=entry.contract.game,
        alert_ms=entry.ms,
        alert_first_age=age1,
        alert_second_age=age2,
        control_ms=control,
        control_first_age=best[2] if best else None,
        control_second_age=best[3] if best else None,
        alert_new=new_reports(entry, events, entry.ms),
        control_new=new_reports(entry, events, control) if best else None,
    )


def aggregate(rows: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for row in rows:
        groups[row["delay_ms"]].append(row)
    summaries = []
    for delay, group in sorted(groups.items()):
        known = [r for r in group if r["net"] is not None]
        counts = {
            key: sum(r[key] for r in group)
            for key in ("held", "uninterrupted", "current", "refreshed", "cover_updated")
        }
        exposed = fsum(r["exposed"] for r in group)
        gains = fsum(r["net"] for r in known)
        summaries.append(
            dict(
                delay_ms=delay,
                games=len(group),
                **counts,
                known=len(known),
                priced=gains if known else None,
                full=fsum(r["net_full"] for r in known) if known else None,
                exposed=exposed,
                downside=gains - exposed,
            )
        )
    return summaries


def influence(entries, rows):
    days = {
        e.contract.game: datetime.fromtimestamp(e.ms / 1000, timezone.utc).date() for e in entries
    }
    values = {r["game"]: r["net"] for r in rows if r["delay_ms"] == 5000}
    if any(v is None for v in values.values()) or set(days) != set(values):
        raise ValueError("Influence diagnostic needs complete five-second simulated covers")
    by_day = defaultdict(float)
    for key, value in values.items():
        by_day[days[key]] += value
    total = fsum(values.values())
    return dict(
        days=len(by_day), ex_game=total - max(values.values()), ex_day=total - max(by_day.values())
    )


def next_messages(entry: Entry, events: list[Event]) -> list[dict]:
    """Record first post-alert batches, preserving collisions instead of picking a row."""
    from itertools import groupby

    from study.engine import BOOKS

    result = []
    for role, key, cost in (("first", entry.first, entry.p), ("second", entry.second, entry.q)):
        changes = (e for e in events if e.key == key and entry.ms < e.ms <= entry.ms + 300000)
        batch = next(groupby(changes, key=lambda e: e.ms), None)
        delay, status, price, count = None, "silent", None, 0
        if batch is not None:
            delay = batch[0] - entry.ms
            messages = list(batch[1])
            count = len(messages)
            if count > 1:
                status = "ambiguous"
            elif messages[0].decimal <= 1.02:
                status = "withdrawn"
            else:
                price = 1.0 / messages[0].decimal
                status = (
                    "same" if abs(price - cost) <= EPS else ("worse" if price > cost else "better")
                )
        result.append(
            dict(
                game=entry.contract.game,
                role=role,
                book=BOOKS[key // 2],
                delay_ms=delay,
                messages=count,
                status=status,
                entry_cost=cost,
                next_cost=price,
            )
        )
    return result


def intervals(entry: Entry, events: list[Event], horizon=300000) -> list[dict]:
    """Exact as-of states on the integer millisecond grid, including age expirations.

    Each named price is valid through update+60000 inclusive. Between a message
    and an expiry nothing used by trace can change except the age itself.
    """
    from study.engine import trace

    boundaries = {0}
    for e in events:
        for ms in (e.ms, e.ms + 60001):
            lag = ms - entry.ms
            if 0 < lag <= horizon:
                boundaries.add(lag)
    result = []
    for r in trace(entry, events, sorted(boundaries)):
        start = r["delay_ms"]
        state = {
            k: r[k]
            for k in (
                "held",
                "uninterrupted",
                "current",
                "refreshed",
                "first_cost",
                "second_cost",
                "cover",
                "net",
                "net_full",
                "exposed",
            )
        }
        for key in ("first", "second", "cover"):
            age = r[key + "_age_ms"]
            state[key + "_offset"] = start - age if age is not None else None
        if result and all(result[-1][k] == v for k, v in state.items()):
            continue
        if result:
            result[-1]["stop_ms"] = start
        result.append(dict(game=entry.contract.game, start_ms=start, stop_ms=horizon + 1, **state))
    return result


def at_alert(entry: Entry, events: list[Event]) -> list[dict]:
    """Show the source of every selected side and its required companion as of the alert."""
    from study.engine import BOOKS

    latest = {e.key: e for e in events if e.ms <= entry.ms}
    board = next((b for b in clocks(events) if b.now == entry.ms), None)
    if board is None:
        raise ValueError("The recorded alert is absent from this tape")
    out = []
    for role, named in (("first", entry.first), ("second", entry.second), ("backup", entry.spare)):
        if named is None or named // 2 not in board.books(entry.ms, 60):
            raise ValueError("Incomplete three-book alert")
        for k in (named, named ^ 1):
            row = latest[k]
            out.append(
                dict(
                    game=entry.contract.game,
                    alert_ms=entry.ms,
                    role=role if k == named else role + "_companion",
                    book=BOOKS[k // 2],
                    side=k % 2,
                    odds=row.decimal,
                    size=row.size,
                    report_age_ms=entry.ms - row.ms,
                    run_age_ms=entry.ms - board.changed[k],
                )
            )
    return out
