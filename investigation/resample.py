"""Repeat the NBA and baseball lineup date bootstraps with NumPy and the published daily results."""

from .tables import close, read, require


def bootstrap(values, seed=112023, draws=10000):
    import numpy as np

    if not values or draws <= 0 or not np.isfinite(values).all():
        raise ValueError("Use a nonempty finite series and positive draw count")
    rng = np.random.default_rng(seed)
    days = len(values)
    indices = rng.integers(0, days, size=(draws, days))
    totals = np.asarray(values)[indices].sum(axis=1)
    return int((totals > 1e-9).sum()), np.quantile(totals, [0.025, 0.5, 0.975]).tolist()


def repeat():
    dates = sorted(read("nba_dates", style="cheap"), key=lambda r: r["day"])
    for expected in read("resampling"):
        group = expected["group"]
        sample = [r for r in dates if group == "planned" or int(r["games"]) > 0]
        values = [float(r["stress"]) for r in sample]
        up, qs = bootstrap(values)
        require(
            (len(sample), up) == (int(expected["scheduled_days"]), int(expected["up"])),
            group,
        )
        for col, value in zip(("q025", "q50", "q975"), qs):
            close(value, expected[col], group + " " + col)
        yield group, up, qs


def baseball():
    """Draw dates and divide summed unit profit by summed entries in each sample."""
    import numpy as np

    days = sorted(read("lineup_dates"), key=lambda d: d["day"])
    for period in ("early", "later", "july", "all"):
        sample = [r for r in days if period == "all" or r["phase"] == period]
        net = np.array([float(r["net"]) for r in sample])
        n = np.array([int(r["entries"]) for r in sample])
        idx = np.random.default_rng(726).integers(len(n), size=(5000, len(n)))
        rates = 100 * net[idx].sum(axis=1) / n[idx].sum(axis=1)
        lo, hi = np.quantile(rates, [0.025, 0.975]).tolist()
        mean = 100 * net.sum() / n.sum()
        if period != "all":
            (row,) = read("lineups", phase=period, group="combined")
            for k, v in (("pnl_mean", mean), ("pnl_lo", lo), ("pnl_hi", hi)):
                close(v, row[k], period + " " + k)
        yield period, mean, lo, hi


if __name__ == "__main__":
    for period, mean, lo, hi in baseball():
        print(f"MLB {period}   {mean:+.4f}%   middle 95% [{lo:+.4f}, {hi:+.4f}]")
    for group, up, (lo, median, hi) in repeat():
        print(
            f"{group}   {up:,} of 10,000 positive   middle 95% [{lo:+.4f}, {hi:+.4f}]   median {median:+.4f}"
        )
