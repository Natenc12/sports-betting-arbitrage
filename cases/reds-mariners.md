[Study](../README.md) · [All games](README.md) · [← Previous](orioles-astros.md) · [Next →](pirates-yankees.md)

# Cincinnati Reds at Seattle Mariners

Run line · 2026-07-22 00:35:37.203 UTC · `m~6476d5be`

**What one second hides.** At 86 ms FanDuel’s price on the other side of the line became too old. The simulation switched to bet365. The recorded Seattle quote first got worse at 273 ms and recovered at 674 ms. Comparing the start and end of this second misses both events.

![The margin falls at 86 milliseconds and recovers before one second.](../docs/figures/seattle.svg)

[Check the first second by hand](../docs/README.md#seattle-by-hand)

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Reds +1.5 at DraftKings | 1.73529412 | $59.03 |
| **Second** · Mariners −1.5 at FanDuel | 2.50 | $40.97 |
| **Backup** · Mariners −1.5 at bet365 | 2.40 | $42.68 |

The first two stakes split a hypothetical **$100** for a gross payout of **$102.43** either way. Subtracting **$0.51** for assumed costs leaves **+$1.92**. Using the backup *in place of* the second price at that instant would leave **+$0.21**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| DraftKings | 61.446 s | 1.5952381 · Worse |
| FanDuel | 0.273 s | 2.46 · Worse |

The two-book and backup rules first qualified at the same time. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Reds +1.5 at DraftKings at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| DraftKings | Reds +1.5 | 1.73529412 | 0.000 | 0.000 | Missing |
| DraftKings | Mariners −1.5 | 2.13 | 0.002 | 0.002 | Missing |
| FanDuel | Mariners −1.5 | 2.50 | 59.908 | 59.908 | Missing |
| FanDuel | Reds +1.5 | 1.54945055 | 59.915 | 59.915 | Missing |
| bet365 | Mariners −1.5 | 2.40 | 17.745 | 1414.815 | Missing |
| bet365 | Reds +1.5 | 1.6061 | 17.745 | 1414.800 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Cincinnati Reds at Seattle Mariners. The first gap began at 298.828 s. Time without a qualifying cover totaled 0.636 s.](../docs/figures/reds-mariners.svg)

The first gap began at 298.828 s. Time without a qualifying cover totaled 0.636 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | FanDuel | +$1.92 |
| 0.05 s | Current | FanDuel | +$1.92 |
| 0.5 s | Failed | FanDuel | +$1.25 |
| 1 s | Current | FanDuel | +$1.92 |
| 5 s | Current | FanDuel | +$1.92 |
| 15 s | Current | FanDuel | +$1.92 |
| 30 s | Current | FanDuel | +$1.92 |
| 60 s | Failed | FanDuel | +$1.25 |
| 120 s | Failed | FanDuel | +$1.92 |
| 300 s | Failed | FanDuel | +$1.25 |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$59.03** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 18 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | FanDuel | +$1.92 |
| 0.086 | Yes | Yes | No | No | bet365 | +$0.21 |
| 0.273 | No | No | No | No | bet365 | +$0.21 |
| 0.276 | No | No | No | No | FanDuel | +$1.25 |
| 0.674 | Yes | No | Yes | No | FanDuel | +$1.92 |
| 59.398 | No | No | No | No | FanDuel | +$1.25 |
| 60.452 | Yes | No | No | No | FanDuel | +$1.92 |
| 61.446 | No | No | No | No | FanDuel | +$1.92 |
| 120.452 | No | No | No | No | bet365 | −$0.70 |
| 121.071 | No | No | No | No | FanDuel | +$1.25 |
| 121.813 | No | No | No | No | FanDuel | +$1.92 |
| 179.627 | No | No | No | No | FanDuel | +$1.25 |
| 180.078 | No | No | No | No | FanDuel | +$1.92 |
| 238.226 | No | No | No | No | FanDuel | +$1.25 |
| 238.827 | No | No | No | No | FanDuel | +$1.92 |
| 298.828 | No | No | No | No | None | — |
| 299.450 | No | No | No | No | None | — |
| 299.464 | No | No | No | No | FanDuel | +$1.25 |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](orioles-astros.md) · [Next →](pirates-yankees.md)
