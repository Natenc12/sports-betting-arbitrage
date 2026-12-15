[Study](../README.md) · [All games](README.md) · [← Previous](royals-tigers.md) · [Next →](brewers-angels.md)

# Atlanta Braves at New York Mets

Run line · 2026-07-29 03:43:33.986 UTC · `m~9485478d`

**A repeat is a report.** DraftKings repeated its Mets price at 282 ms. The other selected book did not report that selection again until 111.594 seconds. Both original boards first qualified with newer reports at 120.304 seconds, just after the two-minute checkpoint.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Mets +1.5 at DraftKings | 1.6993007 | $60.01 |
| **Second** · Braves −1.5 at bet365 | 2.55 | $39.99 |
| **Backup** · Braves −1.5 at FanDuel | 2.52 | $40.47 |

The first two stakes split a hypothetical **$100** for a gross payout of **$101.97** either way. Subtracting **$0.51** for assumed costs leaves **+$1.46**. Using the backup *in place of* the second price at that instant would leave **+$0.99**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| DraftKings | 0.282 s | 1.6993007 · Unchanged |
| bet365 | 111.594 s | 2.55 · Unchanged |

The two-book and backup rules first qualified at the same time. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Mets +1.5 at DraftKings and Braves −1.5 at DraftKings at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| DraftKings | Mets +1.5 | 1.6993007 | 0.000 | 0.000 | Missing |
| DraftKings | Braves −1.5 | 2.19 | 0.000 | 0.012 | Missing |
| bet365 | Braves −1.5 | 2.55 | 17.688 | 140.662 | Missing |
| bet365 | Mets +1.5 | 1.5405 | 17.688 | 140.684 | Missing |
| FanDuel | Braves −1.5 | 2.52 | 1.820 | 1.820 | Missing |
| FanDuel | Mets +1.5 | 1.51020408 | 1.823 | 1.823 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Atlanta Braves at New York Mets. A cover qualified throughout this five-minute window.](../docs/figures/braves-mets.svg)

A cover qualified throughout this five-minute window.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | bet365 | +$1.46 |
| 0.05 s | Current | bet365 | +$1.46 |
| 0.5 s | Current | bet365 | +$1.46 |
| 1 s | Current | bet365 | +$1.46 |
| 5 s | Current | bet365 | +$1.46 |
| 15 s | Current | bet365 | +$1.46 |
| 30 s | Current | bet365 | +$1.46 |
| 60 s | Failed | FanDuel | +$0.99 |
| 120 s | Failed | bet365 | +$1.46 |
| 300 s | Held | FanDuel | +$1.46 |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$60.01** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 22 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | bet365 | +$1.46 |
| 0.282 | Yes | Yes | Yes | No | bet365 | +$1.46 |
| 42.313 | Yes | Yes | No | No | FanDuel | +$1.46 |
| 58.719 | No | No | No | No | FanDuel | +$1.46 |
| 59.338 | No | No | No | No | FanDuel | +$0.99 |
| 61.242 | No | No | No | No | FanDuel | +$1.46 |
| 111.594 | No | No | No | No | bet365 | +$1.46 |
| 111.611 | No | No | No | No | bet365 | +$1.46 |
| 120.286 | Yes | No | No | No | bet365 | +$1.46 |
| 120.304 | Yes | No | Yes | Yes | bet365 | +$1.46 |
| 120.954 | Yes | No | Yes | Yes | bet365 | +$1.46 |
| 171.612 | Yes | No | No | No | FanDuel | +$1.46 |
| 173.619 | Yes | No | No | No | FanDuel | +$0.99 |
| 176.626 | Yes | No | No | No | FanDuel | +$1.46 |
| 179.272 | No | No | No | No | FanDuel | +$1.46 |
| 227.449 | No | No | No | No | bet365 | +$1.46 |
| 235.824 | Yes | No | No | No | bet365 | +$1.46 |
| 235.825 | Yes | No | Yes | Yes | bet365 | +$1.46 |
| 237.149 | Yes | No | Yes | Yes | bet365 | +$1.46 |
| 287.450 | Yes | No | No | No | FanDuel | +$1.46 |
| 295.258 | Yes | No | No | No | FanDuel | +$0.99 |
| 297.838 | Yes | No | No | No | FanDuel | +$1.46 |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](royals-tigers.md) · [Next →](brewers-angels.md)
