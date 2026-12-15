[Study](../README.md) · [All games](README.md) · [Next →](pirates-guardians.md)

# Washington Nationals at Oakland Athletics

Winner · 2026-07-17 15:18:48.697 UTC · `m~39852b0b`

**Five minutes of silence.** The feed showed no further Caesars message for the Athletics during these five minutes. Its last price stopped qualifying under the age rule. At one minute Fanatics could still cover the position for a simulated margin of eight cents.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Nationals win at BetRivers | 1.89 | $53.56 |
| **Second** · Athletics win at Caesars | 2.18 | $46.44 |
| **Backup** · Athletics win at BetMGM | 2.15 | $47.09 |

The first two stakes split a hypothetical **$100** for a gross payout of **$101.23** either way. Subtracting **$0.51** for assumed costs leaves **+$0.73**. Using the backup *in place of* the second price at that instant would leave **+$0.08**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| BetRivers | 164.038 s | 1.81 · Worse |
| Caesars | No message | No report in 5 min |

The first two-book alert for this game came **16.526 seconds earlier**. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Athletics win at Caesars at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| BetRivers | Nationals win | 1.89 | 16.526 | 16.526 | 0 |
| BetRivers | Athletics win | 1.96 | 16.526 | 16.526 | 0 |
| Caesars | Athletics win | 2.18 | 0.000 | 0.000 | Missing |
| Caesars | Nationals win | 1.71429 | 0.007 | 0.007 | Missing |
| BetMGM | Athletics win | 2.15 | 17.680 | 17.680 | Missing |
| BetMGM | Nationals win | 1.71429 | 17.678 | 17.678 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Washington Nationals at Oakland Athletics. The first gap began at 105.799 s. Time without a qualifying cover totaled 74.211 s.](../docs/figures/nationals-athletics.svg)

The first gap began at 105.799 s. Time without a qualifying cover totaled 74.211 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | Caesars | +$0.73 |
| 0.05 s | Current | Caesars | +$0.73 |
| 0.5 s | Current | Caesars | +$0.73 |
| 1 s | Current | Caesars | +$0.73 |
| 5 s | Current | Caesars | +$0.73 |
| 15 s | Current | Caesars | +$0.73 |
| 30 s | Current | Caesars | +$0.73 |
| 60 s | Held | Fanatics | +$0.08 |
| 120 s | Held | None | — |
| 300 s | Failed | None | — |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$53.56** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 10 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | Caesars | +$0.73 |
| 43.475 | Yes | Yes | No | No | Caesars | +$0.73 |
| 59.994 | Yes | Yes | No | No | Fanatics | +$0.08 |
| 105.799 | Yes | Yes | No | No | None | — |
| 164.038 | No | No | No | No | None | — |
| 169.055 | No | No | No | No | FanDuel | +$0.30 |
| 229.044 | No | No | No | No | None | — |
| 234.316 | No | No | No | No | DraftKings | −$0.59 |
| 283.683 | No | No | No | No | DraftKings | −$0.59 |
| 294.317 | No | No | No | No | None | — |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [Next →](pirates-guardians.md)
