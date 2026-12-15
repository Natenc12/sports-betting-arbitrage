[Study](../README.md) · [All games](README.md) · [← Previous](pirates-yankees.md) · [Next →](royals-tigers.md)

# San Diego Padres at Atlanta Braves

Run line · 2026-07-23 14:01:26.095 UTC · `m~7d21e2ff`

**The missing second price.** Atlanta’s first stake was $51.94. At 59.902 seconds the last qualifying cover expired. DraftKings restored a cover at 72.922 seconds. The gap lasted 13.020 seconds and included the one-minute checkpoint. Treating it as a zero-dollar outcome would hide the entire open stake.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Braves −1.5 at FanDuel | 1.94339623 | $51.94 |
| **Second** · Padres +1.5 at bet365 | 2.10 | $48.06 |
| **Backup** · Padres +1.5 at BetMGM | 2.10 | $48.06 |

The first two stakes split a hypothetical **$100** for a gross payout of **$100.93** either way. Subtracting **$0.50** for assumed costs leaves **+$0.43**. Using the backup *in place of* the second price at that instant would leave **+$0.43**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| FanDuel | 59.727 s | 1.90909091 · Worse |
| bet365 | 118.001 s | 2.15 · Better |

The first two-book alert for this game came **0.927 seconds earlier**. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Braves −1.5 at FanDuel at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| FanDuel | Braves −1.5 | 1.94339623 | 0.000 | 0.000 | Missing |
| FanDuel | Padres +1.5 | 1.88495575 | 0.011 | 0.011 | Missing |
| bet365 | Padres +1.5 | 2.10 | 10.433 | 10.433 | Missing |
| bet365 | Braves −1.5 | 1.7692 | 10.433 | 10.456 | Missing |
| BetMGM | Padres +1.5 | 2.10 | 0.099 | 0.099 | Missing |
| BetMGM | Braves −1.5 | 1.74074 | 0.099 | 0.099 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for San Diego Padres at Atlanta Braves. The first gap began at 59.902 s. Time without a qualifying cover totaled 13.020 s.](../docs/figures/padres-braves.svg)

The first gap began at 59.902 s. Time without a qualifying cover totaled 13.020 s.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | bet365 | +$0.43 |
| 0.05 s | Current | bet365 | +$0.43 |
| 0.5 s | Current | bet365 | +$0.43 |
| 1 s | Current | bet365 | +$0.43 |
| 5 s | Current | bet365 | +$0.43 |
| 15 s | Current | bet365 | +$0.43 |
| 30 s | Current | bet365 | +$0.43 |
| 60 s | Failed | None | — |
| 120 s | Failed | bet365 | +$1.55 |
| 300 s | Failed | bet365 | +$0.43 |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$51.94** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 20 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | bet365 | +$0.43 |
| 49.568 | Yes | Yes | No | No | BetMGM | +$0.43 |
| 59.727 | No | No | No | No | BetMGM | +$0.43 |
| 59.902 | No | No | No | No | None | — |
| 60.128 | No | No | No | No | None | — |
| 60.129 | No | No | No | No | None | — |
| 72.922 | No | No | No | No | DraftKings | +$0.20 |
| 117.716 | No | No | No | No | DraftKings | +$0.20 |
| 118.001 | No | No | No | No | bet365 | +$1.55 |
| 177.982 | No | No | No | No | Caesars | +$1.55 |
| 182.856 | No | No | No | No | Caesars | +$1.55 |
| 194.917 | No | No | No | No | Caesars | +$1.55 |
| 195.268 | No | No | No | No | Caesars | +$1.55 |
| 198.093 | No | No | No | No | bet365 | +$0.43 |
| 238.323 | No | No | No | No | bet365 | +$0.43 |
| 242.857 | No | No | No | No | Caesars | +$0.43 |
| 260.531 | No | No | No | No | Fanatics | −$0.74 |
| 272.858 | No | No | No | No | Fanatics | −$0.74 |
| 281.499 | No | No | No | No | Fanatics | −$0.74 |
| 281.506 | No | No | No | No | bet365 | +$0.43 |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](pirates-yankees.md) · [Next →](royals-tigers.md)
