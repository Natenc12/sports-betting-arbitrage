[Study](../README.md) · [All games](README.md) · [← Previous](dodgers-cubs.md)

# Chicago White Sox at Boston Red Sox

Run line · 2026-08-06 19:14:21.445 UTC · `m~7bb3b8e8`

**Two ways to lose a price.** The original boards stopped qualifying at 23.338 seconds, before the first worse DraftKings report at 31.199. The simulation could switch to FanDuel and later back to DraftKings. The first interval without any qualifying cover began at 91.200 seconds.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Red Sox −1.5 at BetRivers | 2.33 | $43.76 |
| **Second** · White Sox +1.5 at DraftKings | 1.81300814 | $56.24 |
| **Backup** · White Sox +1.5 at FanDuel | 1.78125 | $57.24 |

The first two stakes split a hypothetical **$100** for a gross payout of **$101.96** either way. Subtracting **$0.51** for assumed costs leaves **+$1.45**. Using the backup *in place of* the second price at that instant would leave **+$0.45**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| BetRivers | 179.715 s | 2.23 · Worse |
| DraftKings | 31.199 s | 1.7936508 · Worse |

The two-book and backup rules first qualified at the same time. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Red Sox −1.5 at BetRivers at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| BetRivers | Red Sox −1.5 | 2.33 | 0.000 | 0.000 | 0 |
| BetRivers | White Sox +1.5 | 1.62 | 0.001 | 0.001 | 0 |
| DraftKings | White Sox +1.5 | 1.81300814 | 36.663 | 36.663 | Missing |
| DraftKings | Red Sox −1.5 | 2.02 | 36.662 | 36.662 | Missing |
| FanDuel | White Sox +1.5 | 1.78125 | 27.499 | 27.499 | Missing |
| FanDuel | Red Sox −1.5 | 2.06 | 27.508 | 27.508 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Chicago White Sox at Boston Red Sox. The first gap began at 91.200 s. Time without a qualifying cover totaled 85.089 s.](../docs/figures/white-sox-red-sox.svg)

The first gap began at 91.200 s. Time without a qualifying cover totaled 85.089 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | DraftKings | +$1.45 |
| 0.05 s | Current | DraftKings | +$1.45 |
| 0.5 s | Current | DraftKings | +$1.45 |
| 1 s | Current | DraftKings | +$1.45 |
| 5 s | Current | DraftKings | +$1.45 |
| 15 s | Current | DraftKings | +$1.45 |
| 30 s | Held | FanDuel | +$0.45 |
| 60 s | Failed | DraftKings | +$0.85 |
| 120 s | Failed | BetMGM | +$0.06 |
| 300 s | Failed | None | — |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$43.76** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 13 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | DraftKings | +$1.45 |
| 23.338 | Yes | Yes | No | No | FanDuel | +$0.45 |
| 31.199 | No | No | No | No | FanDuel | +$0.45 |
| 31.207 | No | No | No | No | DraftKings | +$0.85 |
| 91.200 | No | No | No | No | None | — |
| 98.588 | No | No | No | No | BetMGM | +$0.06 |
| 158.589 | No | No | No | No | None | — |
| 179.715 | No | No | No | No | None | — |
| 204.221 | No | No | No | No | bet365 | +$1.05 |
| 207.945 | No | No | No | No | DraftKings | +$1.25 |
| 240.130 | No | No | No | No | DraftKings | +$1.25 |
| 267.931 | No | No | No | No | None | — |
| 299.708 | No | No | No | No | None | — |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](dodgers-cubs.md)
