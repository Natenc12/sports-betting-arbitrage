[Study](../README.md) · [All games](README.md) · [← Previous](braves-mets.md) · [Next →](dodgers-cubs.md)

# Milwaukee Brewers at Los Angeles Angels

Run line · 2026-08-01 19:42:12.230 UTC · `m~53ff20db`

**A replacement can improve the margin.** At 93.573 seconds BetMGM offered a better cover than the original DraftKings quote. The simulated margin rose to $1.41. Later it fell below zero. An available cover can lock in a loss as well as a gain.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Brewers −1.5 at Caesars | 2.35 | $43.20 |
| **Second** · Angels +1.5 at DraftKings | 1.78740158 | $56.80 |
| **Backup** · Angels +1.5 at FanDuel | 1.76923077 | $57.38 |

The first two stakes split a hypothetical **$100** for a gross payout of **$101.52** either way. Subtracting **$0.51** for assumed costs leaves **+$1.01**. Using the backup *in place of* the second price at that instant would leave **+$0.43**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| Caesars | 18.468 s | 2.05 · Worse |
| DraftKings | 14.634 s | 1.78740158 · Unchanged |

The first two-book alert for this game came **49.422 seconds earlier**. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Angels +1.5 at DraftKings and Brewers −1.5 at DraftKings at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| Caesars | Brewers −1.5 | 2.35 | 49.422 | 49.422 | Missing |
| Caesars | Angels +1.5 | 1.625 | 49.422 | 83517.530 | Missing |
| DraftKings | Angels +1.5 | 1.78740158 | 0.000 | 0.000 | Missing |
| DraftKings | Brewers −1.5 | 2.06 | 0.000 | 0.004 | Missing |
| FanDuel | Angels +1.5 | 1.76923077 | 7.669 | 7.669 | Missing |
| FanDuel | Brewers −1.5 | 2.08 | 7.671 | 7.671 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Milwaukee Brewers at Los Angeles Angels. The first gap began at 234.734 s. Time without a qualifying cover totaled 1.590 s.](../docs/figures/brewers-angels.svg)

The first gap began at 234.734 s. Time without a qualifying cover totaled 1.590 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | DraftKings | +$1.01 |
| 0.05 s | Current | DraftKings | +$1.01 |
| 0.5 s | Current | DraftKings | +$1.01 |
| 1 s | Current | DraftKings | +$1.01 |
| 5 s | Current | DraftKings | +$1.01 |
| 15 s | Held | DraftKings | +$1.01 |
| 30 s | Failed | DraftKings | +$1.01 |
| 60 s | Failed | DraftKings | +$1.01 |
| 120 s | Failed | BetMGM | +$1.41 |
| 300 s | Failed | Fanatics | +$1.41 |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$43.20** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 17 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | DraftKings | +$1.01 |
| 10.579 | Yes | Yes | No | No | DraftKings | +$1.01 |
| 14.634 | Yes | Yes | No | No | DraftKings | +$1.01 |
| 18.468 | No | No | No | No | DraftKings | +$1.01 |
| 74.635 | No | No | No | No | FanDuel | +$0.43 |
| 93.573 | No | No | No | No | BetMGM | +$1.41 |
| 126.273 | No | No | No | No | BetMGM | +$1.41 |
| 153.570 | No | No | No | No | BetRivers | +$0.13 |
| 210.482 | No | No | No | No | BetRivers | +$0.46 |
| 211.413 | No | No | No | No | FanDuel | +$0.05 |
| 234.734 | No | No | No | No | None | — |
| 236.324 | No | No | No | No | FanDuel | −$0.32 |
| 250.031 | No | No | No | No | FanDuel | −$1.41 |
| 251.033 | No | No | No | No | FanDuel | −$0.32 |
| 253.117 | No | No | No | No | Fanatics | +$1.41 |
| 264.073 | No | No | No | No | Fanatics | +$1.41 |
| 299.625 | No | No | No | No | Fanatics | +$1.41 |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](braves-mets.md) · [Next →](dodgers-cubs.md)
