[Study](../README.md) · [All games](README.md) · [← Previous](pirates-guardians.md) · [Next →](orioles-astros.md)

# Chicago White Sox at Toronto Blue Jays

Run line · 2026-07-18 16:22:31.747 UTC · `m~0a323381`

**A gap shorter than a second.** The replay switched to bet365 at 6.338 seconds when FanDuel’s opposite quote aged out. Two records for the same FanDuel selection arrived together at 11.907 seconds. At 14.878 seconds the backup expired. The 15-second check falls inside the resulting 860 ms gap.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · White Sox −1.5 at BetRivers | 2.90 | $35.29 |
| **Second** · Blue Jays +1.5 at FanDuel | 1.58139535 | $64.71 |
| **Backup** · Blue Jays +1.5 at bet365 | 1.5556 | $65.79 |

The first two stakes split a hypothetical **$100** for a gross payout of **$102.34** either way. Subtracting **$0.51** for assumed costs leaves **+$1.82**. Using the backup *in place of* the second price at that instant would leave **+$0.75**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| BetRivers | 59.956 s | 2.65 · Worse |
| FanDuel | 11.907 s | Same-time records |

The two-book and backup rules first qualified at the same time. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported White Sox −1.5 at BetRivers at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| BetRivers | White Sox −1.5 | 2.90 | 0.000 | 0.000 | 0 |
| BetRivers | Blue Jays +1.5 | 1.46 | 59.881 | 59.881 | 0 |
| FanDuel | Blue Jays +1.5 | 1.58139535 | 53.661 | 53.661 | Missing |
| FanDuel | White Sox −1.5 | 2.42 | 53.663 | 53.663 | Missing |
| bet365 | Blue Jays +1.5 | 1.5556 | 45.123 | 297.469 | Missing |
| bet365 | White Sox −1.5 | 2.50 | 45.123 | 155.438 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Chicago White Sox at Toronto Blue Jays. The first gap began at 14.878 s. Time without a qualifying cover totaled 0.860 s.](../docs/figures/white-sox-blue-jays.svg)

The first gap began at 14.878 s. Time without a qualifying cover totaled 0.860 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | FanDuel | +$1.82 |
| 0.05 s | Current | FanDuel | +$1.82 |
| 0.5 s | Current | FanDuel | +$1.82 |
| 1 s | Current | FanDuel | +$1.82 |
| 5 s | Current | FanDuel | +$1.82 |
| 15 s | Failed | None | — |
| 30 s | Failed | DraftKings | +$0.11 |
| 60 s | Failed | DraftKings | +$0.11 |
| 120 s | Failed | FanDuel | +$1.82 |
| 300 s | Failed | FanDuel | +$1.82 |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$35.29** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 17 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | FanDuel | +$1.82 |
| 6.338 | Yes | Yes | No | No | bet365 | +$0.75 |
| 11.907 | No | No | No | No | bet365 | +$0.75 |
| 14.878 | No | No | No | No | None | — |
| 15.738 | No | No | No | No | DraftKings | +$0.11 |
| 59.956 | No | No | No | No | DraftKings | +$0.11 |
| 68.279 | No | No | No | No | FanDuel | +$0.75 |
| 68.454 | No | No | No | No | FanDuel | +$1.82 |
| 126.519 | No | No | No | No | FanDuel | +$0.75 |
| 129.527 | No | No | No | No | FanDuel | +$1.82 |
| 181.683 | No | No | No | No | FanDuel | +$1.82 |
| 187.587 | No | No | No | No | bet365 | +$0.75 |
| 216.884 | No | No | No | No | FanDuel | +$0.75 |
| 244.647 | No | No | No | No | FanDuel | +$1.82 |
| 246.250 | No | No | No | No | FanDuel | +$0.75 |
| 247.002 | No | No | No | No | FanDuel | +$1.82 |
| 299.828 | No | No | No | No | FanDuel | +$1.82 |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](pirates-guardians.md) · [Next →](orioles-astros.md)
