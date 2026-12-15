[Study](../README.md) · [All games](README.md) · [← Previous](white-sox-blue-jays.md) · [Next →](reds-mariners.md)

# Baltimore Orioles at Houston Astros

Run line · 2026-07-19 10:27:32.732 UTC · `m~abfcf07a`

**A 620 ms window.** Both prices had later reports and both boards met the limits from 119.565 seconds until just before 120.185. Houston was the only case to meet this test at the two-minute checkpoint. The original pair had already broken its limits.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Orioles −1.5 at BetRivers | 3.05 | $33.19 |
| **Second** · Astros +1.5 at FanDuel | 1.51546392 | $66.81 |
| **Backup** · Astros +1.5 at bet365 | 1.50 | $67.49 |

The first two stakes split a hypothetical **$100** for a gross payout of **$101.24** either way. Subtracting **$0.51** for assumed costs leaves **+$0.74**. Using the backup *in place of* the second price at that instant would leave **+$0.05**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| BetRivers | 60.184 s | 3.10 · Better |
| FanDuel | 10.187 s | 1.48780488 · Worse |

The first two-book alert for this game came **180.579 seconds earlier**. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Orioles −1.5 at BetRivers and Astros +1.5 at BetRivers at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| BetRivers | Orioles −1.5 | 3.05 | 0.000 | 0.000 | 0 |
| BetRivers | Astros +1.5 | 1.34 | 0.000 | 0.000 | 0 |
| FanDuel | Astros +1.5 | 1.51546392 | 54.257 | 54.257 | Missing |
| FanDuel | Orioles −1.5 | 2.60 | 54.235 | 54.235 | Missing |
| bet365 | Astros +1.5 | 1.50 | 12.108 | 6790.675 | Missing |
| bet365 | Orioles −1.5 | 2.50 | 12.108 | 677.258 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Baltimore Orioles at Houston Astros. The first gap began at 125.349 s. Time without a qualifying cover totaled 2.963 s.](../docs/figures/orioles-astros.svg)

The first gap began at 125.349 s. Time without a qualifying cover totaled 2.963 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | FanDuel | +$0.74 |
| 0.05 s | Current | FanDuel | +$0.74 |
| 0.5 s | Current | FanDuel | +$0.74 |
| 1 s | Current | FanDuel | +$0.74 |
| 5 s | Current | FanDuel | +$0.74 |
| 15 s | Current | FanDuel | +$0.74 |
| 30 s | Current | FanDuel | +$0.74 |
| 60 s | Current | FanDuel | +$0.74 |
| 120 s | Refreshed | FanDuel | +$0.74 |
| 300 s | Failed | FanDuel | +$0.74 |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$33.19** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 20 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | FanDuel | +$0.74 |
| 5.744 | Yes | Yes | No | No | bet365 | +$0.05 |
| 10.187 | No | No | No | No | bet365 | +$0.05 |
| 10.688 | Yes | No | Yes | No | FanDuel | +$0.74 |
| 60.001 | Yes | No | No | No | FanDuel | +$0.74 |
| 60.184 | Yes | No | No | No | FanDuel | +$0.74 |
| 64.821 | No | No | No | No | DraftKings | +$0.05 |
| 65.000 | No | No | No | No | FanDuel | −$0.51 |
| 65.348 | Yes | No | No | No | FanDuel | +$0.74 |
| 119.565 | Yes | No | Yes | Yes | FanDuel | +$0.74 |
| 120.185 | Yes | No | No | No | FanDuel | +$0.74 |
| 125.349 | Yes | No | No | No | None | — |
| 128.312 | No | No | No | No | FanDuel | −$0.51 |
| 129.916 | Yes | No | No | No | FanDuel | +$0.74 |
| 183.823 | No | No | No | No | bet365 | +$0.05 |
| 185.377 | Yes | No | No | No | FanDuel | +$0.74 |
| 239.421 | No | No | No | No | FanDuel | +$0.74 |
| 239.426 | No | No | No | No | FanDuel | +$0.74 |
| 245.034 | No | No | No | No | FanDuel | −$0.51 |
| 246.017 | No | No | No | No | FanDuel | +$0.74 |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](white-sox-blue-jays.md) · [Next →](reds-mariners.md)
