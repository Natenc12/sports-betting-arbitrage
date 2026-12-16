"""Offline two-leg simulation with acknowledgment preceding every cover decision.

Limits on the second purchase normally follow the best current observed price.
The retain setting preserves the original willingness to pay when prices fall.
An unobservable lock can lead to repeated denials. No network or order access.
"""

import math


def _int(name, value, low=None):
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or (low is not None and value < low)
    ):
        raise ValueError(
            f"{name}: expected int{'' if low is None else f' >= {low}'}, got {value!r}"
        )
    return value


def _price(name, value):
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not 0 <= value < math.inf
    ):
        raise ValueError(
            f"{name}: expected a finite non-negative number, got {value!r}"
        )
    return float(value)


def sequential(
    start,
    first,
    limits,
    compatible,
    lag,
    observe,
    obtain,
    *,
    blocked=None,
    lock=0,
    wait=25,
    tries=8,
    retain=False,
):
    """Return the immutable tuple of fills (slot, id, arrival, limit, price); slot 0 is the opening."""
    _int("start", start)
    _int("first", first)
    _int("lag", lag, 0)
    _int("lock", lock, 0)
    _int("wait", wait, 1)
    _int("tries", tries, 1)
    if blocked is not None and _int("blocked", blocked, 0) > tries:
        raise ValueError(
            f"blocked: expected None or a slot in 0..{tries}, got {blocked!r}"
        )
    if not isinstance(limits, dict) or len(limits) != 2 or first not in limits:
        raise ValueError(
            "limits: expected a dict of exactly two distinct ids, one of them first"
        )
    caps = {
        _int("limits id", k): _price(f"limits[{k!r}]", v) for k, v in limits.items()
    }
    other = next(k for k in caps if k != first)
    ids = tuple(_int("compatible id", i) for i in compatible)
    if len(set(ids)) != len(ids) or other not in ids or first in ids:
        raise ValueError(
            "compatible: expected unique ids, including the original other, excluding first"
        )
    if not (callable(observe) and callable(obtain)):
        raise ValueError("observe and obtain must be callable")
    fills, locked = (
        [],
        None,
    )  # locked = (group, begin, end); group refused while begin <= arrival < end

    def request(slot, rid, arrival, limit):
        nonlocal locked
        dead = (
            locked is not None
            and locked[0] == rid // 2
            and locked[1] <= arrival < locked[2]
        )
        if dead or (price := obtain(rid, arrival, limit)) is None:
            return False
        if _price("obtained price", price) > limit:
            raise ValueError(
                f"obtain filled id {rid} at {price!r}, above its limit {limit!r}"
            )
        if (
            slot == blocked
        ):  # the one scripted denial of an otherwise successful purchase
            locked = (rid // 2, arrival, arrival + lock)
            return False
        fills.append((slot, rid, arrival, limit, float(price)))
        return True

    if not request(0, first, start + lag, caps[first]):
        return ()
    now = (
        start + 2 * lag
    )  # the first fill is confirmed back here; no look at the second leg before
    for slot in range(1, tries + 1):
        quotes = [
            (_price("observed price", q), rid)
            for rid in ids
            if (q := observe(rid, now)) is not None
        ]
        if not quotes:
            now += wait
            continue
        quote, rid = min(quotes)
        limit = max(caps[other], quote) if retain else quote
        if request(slot, rid, now + lag, limit):
            break
        now += 2 * lag + wait  # request out, refusal back, then the pause
    return tuple(fills)


def synthetic_market(book, log):
    """book[id] = [(begin, end, price)], live on [begin, end); obtain fills iff the live price <= limit."""

    def live(rid, t):
        return next((p for a, b, p in book.get(rid, ()) if a <= t < b), None)

    def observe(rid, now):
        log.append(("observe", rid, now))
        return live(rid, now)

    def obtain(rid, t, limit):
        log.append(("obtain", rid, t))
        return p if (p := live(rid, t)) is not None and p <= limit else None

    return observe, obtain


def example():
    """The displayed bargain disappears before the reply. The next attempt crosses the limit."""
    log = []
    book = {
        0: [(0, 400, 0.42)],
        2: [(0, 14, 0.54), (14, 400, 0.61)],
    }
    return sequential(
        0, 0, {0: 0.42, 2: 0.54}, [2], 5, *synthetic_market(book, log)
    ), log


if __name__ == "__main__":
    purchases, events = example()
    for action, contract, ms in events:
        print(f"{ms:2d} ms   {action} {contract}")
    for slot, contract, ms, cap, price in purchases:
        print(f"Attempt {slot} bought {contract} at {price:.2f} (synthetic)")
