[Study](../README.md) · [All games](README.md) · [← Previous](padres-braves.md) · [Next →](braves-mets.md)

# Kansas City Royals at Detroit Tigers

Run line · 2026-07-25 00:33:57.412 UTC · `m~9da8e750`

**One millisecond past the cutoff.** At exactly 60 seconds, bet365 still qualified for a simulated margin of about a cent. One millisecond later no cover qualified. The Royals price had just been reported again at the alert, more than 12 minutes into an unchanged run.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Tigers −1.5 at BetRivers | 2.43 | $41.37 |
| **Second** · Royals +1.5 at bet365 | 1.7143 | $58.63 |
| **Backup** · Royals +1.5 at Caesars | 1.71429 | $58.64 |

The first two stakes split a hypothetical **$100** for a gross payout of **$100.52** either way. Subtracting **$0.50** for assumed costs leaves **+$0.01**. Using the backup *in place of* the second price at that instant would leave **+$0.01**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| BetRivers | 116.568 s | 2.23 · Worse |
| bet365 | 89.996 s | 1.7143 · Unchanged |

The first two-book alert for this game came **36.083 seconds earlier**. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Royals +1.5 at bet365 and Tigers −1.5 at bet365 at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| BetRivers | Tigers −1.5 | 2.43 | 3.468 | 3.468 | 0 |
| BetRivers | Royals +1.5 | 1.56 | 3.475 | 3.475 | 0 |
| bet365 | Royals +1.5 | 1.7143 | 0.000 | 721.455 | Missing |
| bet365 | Tigers −1.5 | 2.20 | 0.000 | 721.459 | Missing |
| Caesars | Royals +1.5 | 1.71429 | 36.083 | 754.390 | Missing |
| Caesars | Tigers −1.5 | 2.18 | 36.083 | 754.411 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Kansas City Royals at Detroit Tigers. The first gap began at 60.001 s. Time without a qualifying cover totaled 93.177 s.](../docs/figures/royals-tigers.svg)

The first gap began at 60.001 s. Time without a qualifying cover totaled 93.177 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | bet365 | +$0.01 |
| 0.05 s | Current | bet365 | +$0.01 |
| 0.5 s | Current | bet365 | +$0.01 |
| 1 s | Current | bet365 | +$0.01 |
| 5 s | Current | bet365 | +$0.01 |
| 15 s | Current | bet365 | +$0.01 |
| 30 s | Current | bet365 | +$0.01 |
| 60 s | Held | bet365 | +$0.01 |
| 120 s | Failed | bet365 | +$0.01 |
| 300 s | Failed | bet365 | +$0.01 |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$41.37** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 11 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | bet365 | +$0.01 |
| 56.526 | Yes | Yes | No | No | bet365 | +$0.01 |
| 60.001 | Yes | Yes | No | No | None | — |
| 89.996 | Yes | Yes | No | No | None | — |
| 116.568 | No | No | No | No | None | — |
| 117.546 | No | No | No | No | None | — |
| 117.547 | No | No | No | No | bet365 | +$0.01 |
| 177.548 | No | No | No | No | None | — |
| 189.758 | No | No | No | No | Caesars | +$0.01 |
| 249.759 | No | No | No | No | None | — |
| 273.180 | No | No | No | No | bet365 | +$0.01 |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](padres-braves.md) · [Next →](braves-mets.md)
