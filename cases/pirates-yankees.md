[Study](../README.md) · [All games](README.md) · [← Previous](reds-mariners.md) · [Next →](padres-braves.md)

# Pittsburgh Pirates at New York Yankees

Total runs · 2026-07-22 08:15:02.925 UTC · `m~d036cc01`

**Neither selected price triggered the alert.** The new bet365 message was on the under, opposite the over selected there. The over had been reported nine milliseconds earlier. The selected under at BetRivers was already 31.595 seconds old. Starting the clock at the alert gives a different answer from starting it at a price change.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Under 10.5 at BetRivers | 1.85 | $55.64 |
| **Second** · Over 10.5 at bet365 | 2.32 | $44.36 |
| **Backup** · Over 10.5 at Fanatics | 2.30 | $44.75 |

The first two stakes split a hypothetical **$100** for a gross payout of **$102.93** either way. Subtracting **$0.51** for assumed costs leaves **+$2.41**. Using the backup *in place of* the second price at that instant would leave **+$2.03**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| BetRivers | 118.551 s | 1.85 · Unchanged |
| bet365 | 105.567 s | 2.32 · Unchanged |

The first two-book alert for this game came **31.599 seconds earlier**. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Under 10.5 at bet365 at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| BetRivers | Under 10.5 | 1.85 | 31.595 | 31.599 | 0 |
| BetRivers | Over 10.5 | 1.98 | 31.595 | 31.599 | 0 |
| bet365 | Over 10.5 | 2.32 | 0.009 | 122.709 | Missing |
| bet365 | Under 10.5 | 1.5714 | 0.000 | 3714.951 | Missing |
| Fanatics | Over 10.5 | 2.30 | 26.030 | 26.030 | Missing |
| Fanatics | Under 10.5 | 1.64516129 | 26.030 | 26.030 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Pittsburgh Pirates at New York Yankees. The first gap began at 93.980 s. Time without a qualifying cover totaled 97.648 s.](../docs/figures/pirates-yankees.svg)

The first gap began at 93.980 s. Time without a qualifying cover totaled 97.648 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | bet365 | +$2.41 |
| 0.05 s | Current | bet365 | +$2.41 |
| 0.5 s | Current | bet365 | +$2.41 |
| 1 s | Current | bet365 | +$2.41 |
| 5 s | Current | bet365 | +$2.41 |
| 15 s | Current | bet365 | +$2.41 |
| 30 s | Held | bet365 | +$2.41 |
| 60 s | Held | Fanatics | +$1.03 |
| 120 s | Held | bet365 | +$2.41 |
| 300 s | Failed | None | — |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$55.64** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 11 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | bet365 | +$2.41 |
| 28.406 | Yes | Yes | No | No | bet365 | +$2.41 |
| 59.992 | Yes | Yes | No | No | Fanatics | +$1.03 |
| 93.980 | Yes | Yes | No | No | None | — |
| 105.567 | Yes | Yes | No | No | bet365 | +$2.41 |
| 118.551 | Yes | Yes | No | No | bet365 | +$2.41 |
| 165.565 | Yes | Yes | No | No | Fanatics | +$2.03 |
| 213.939 | Yes | Yes | No | No | None | — |
| 268.182 | No | No | No | No | None | — |
| 268.204 | No | No | No | No | None | — |
| 268.319 | No | No | No | No | None | — |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](reds-mariners.md) · [Next →](padres-braves.md)
