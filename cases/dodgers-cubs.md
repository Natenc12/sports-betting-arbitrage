[Study](../README.md) · [All games](README.md) · [← Previous](brewers-angels.md) · [Next →](white-sox-red-sox.md)

# Los Angeles Dodgers at Chicago Cubs

Winner · 2026-08-05 16:23:50.660 UTC · `m~194f0e5b`

**The backup starts the clock.** The first two-book opportunity appeared 26.448 seconds earlier. Of the three required books, only BetMGM, the backup, had a new report at the alert. By one minute a replacement was still priced, but it implied a 26-cent loss.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Cubs win at DraftKings | 2.03 | $50.37 |
| **Second** · Dodgers win at BetRivers | 2.06 | $49.63 |
| **Backup** · Dodgers win at BetMGM | 2.00 | $51.12 |

The first two stakes split a hypothetical **$100** for a gross payout of **$102.24** either way. Subtracting **$0.51** for assumed costs leaves **+$1.73**. Using the backup *in place of* the second price at that instant would leave **+$0.24**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| DraftKings | 26.327 s | 1.92592593 · Worse |
| BetRivers | 93.256 s | 2.07 · Better |

The first two-book alert for this game came **26.448 seconds earlier**. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Dodgers win at BetMGM and Cubs win at BetMGM at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| DraftKings | Cubs win | 2.03 | 34.974 | 34.974 | Missing |
| DraftKings | Dodgers win | 1.9174312 | 34.973 | 34.973 | Missing |
| BetRivers | Dodgers win | 2.06 | 26.455 | 26.455 | 0 |
| BetRivers | Cubs win | 1.83 | 26.448 | 26.448 | 0 |
| BetMGM | Dodgers win | 2.00 | 0.000 | 0.000 | Missing |
| BetMGM | Cubs win | 1.83333 | 0.000 | 0.000 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Los Angeles Dodgers at Chicago Cubs. The first gap began at 80.973 s. Time without a qualifying cover totaled 159.049 s.](../docs/figures/dodgers-cubs.svg)

The first gap began at 80.973 s. Time without a qualifying cover totaled 159.049 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | BetRivers | +$1.73 |
| 0.05 s | Current | BetRivers | +$1.73 |
| 0.5 s | Current | BetRivers | +$1.73 |
| 1 s | Current | BetRivers | +$1.73 |
| 5 s | Current | BetRivers | +$1.73 |
| 15 s | Current | BetRivers | +$1.73 |
| 30 s | Failed | BetRivers | +$1.73 |
| 60 s | Failed | BetMGM | −$0.26 |
| 120 s | Failed | BetRivers | +$1.97 |
| 300 s | Failed | None | — |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$50.37** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 8 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | BetRivers | +$1.73 |
| 25.027 | Yes | Yes | No | No | BetRivers | +$1.73 |
| 26.327 | No | No | No | No | BetRivers | +$1.73 |
| 33.546 | No | No | No | No | BetMGM | −$0.26 |
| 80.973 | No | No | No | No | None | — |
| 93.256 | No | No | No | No | None | — |
| 93.279 | No | No | No | No | BetRivers | +$1.97 |
| 153.257 | No | No | No | No | None | — |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](brewers-angels.md) · [Next →](white-sox-red-sox.md)
