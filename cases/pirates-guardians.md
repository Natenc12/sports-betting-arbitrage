[Study](../README.md) · [All games](README.md) · [← Previous](nationals-athletics.md) · [Next →](white-sox-blue-jays.md)

# Pittsburgh Pirates at Cleveland Guardians

Run line · 2026-07-18 01:44:51.805 UTC · `m~f7aecf96`

**A recovery hides five interruptions.** The recorded Pirates price first got worse at 44.024 seconds and recovered at 46.881. The same pattern occurred four more times. Both prices met the original limits at five minutes, even though neither an uninterrupted path nor two current boards survived.

## The prices at the alert

| Selection | Decimal odds | Stake |
| --- | --- | --- |
| **First** · Guardians +1.5 at Caesars | 1.60606 | $63.55 |
| **Second** · Pirates −1.5 at FanDuel | 2.80 | $36.45 |
| **Backup** · Pirates −1.5 at bet365 | 2.70 | $37.80 |

The first two stakes split a hypothetical **$100** for a gross payout of **$102.06** either way. Subtracting **$0.51** for assumed costs leaves **+$1.55**. Using the backup *in place of* the second price at that instant would leave **+$0.20**.

The replay assumes the first stake went through. It then looks for the best eligible price on the opposite outcome at a different book. The records contain no accepted orders.

## What the feed reported next

| Book | Next report | New decimal odds |
| --- | --- | --- |
| Caesars | No message | No report in 5 min |
| FanDuel | 44.024 s | 2.76 · Worse |

The two-book and backup rules first qualified at the same time. The clock here starts with the first qualifying backup. Among the six required prices, the feed reported Guardians +1.5 at Caesars and Pirates −1.5 at Caesars at that instant.

<details>
<summary>Inspect both sides of all three books at entry</summary>

Each book needs both sides of the line. For each book the selected side comes first. Age starts at the last report. Run starts when the price last changed or reappeared after an invalidation. A repeated price resets only the first clock. The meaning of a recorded zero size is unknown.

| Book | Outcome | Odds | Age (s) | Run (s) | Size |
| --- | --- | --- | --- | --- | --- |
| Caesars | Guardians +1.5 | 1.60606 | 0.000 | 0.000 | Missing |
| Caesars | Pirates −1.5 | 2.40 | 0.000 | 0.013 | Missing |
| FanDuel | Pirates −1.5 | 2.80 | 12.720 | 12.720 | Missing |
| FanDuel | Guardians +1.5 | 1.45454545 | 12.724 | 12.724 | Missing |
| bet365 | Pirates −1.5 | 2.70 | 49.627 | 389.214 | Missing |
| bet365 | Guardians +1.5 | 1.4348 | 49.627 | 644.649 | Missing |

</details>

## Five minutes after the alert

![Simulated margin over time for Pittsburgh Pirates at Cleveland Guardians. A cover qualified throughout this five-minute window.](../docs/figures/pirates-guardians.svg)

A cover qualified throughout this five-minute window.

## Ten snapshots

| Delay | Pair | Cover | Margin |
| --- | --- | --- | --- |
| 0 s | Current | FanDuel | +$1.55 |
| 0.05 s | Current | FanDuel | +$1.55 |
| 0.5 s | Current | FanDuel | +$1.55 |
| 1 s | Current | FanDuel | +$1.55 |
| 5 s | Current | FanDuel | +$1.55 |
| 15 s | Current | FanDuel | +$1.55 |
| 30 s | Current | FanDuel | +$1.55 |
| 60 s | Current | FanDuel | +$1.55 |
| 120 s | Held | FanDuel | +$1.55 |
| 300 s | Held | FanDuel | +$1.55 |

The pair column shows the strongest test passed. **Held** means both original prices were at least as good, ignoring age. **Current** also requires eligible boards. **Refreshed** adds a later report on each selected side. **Failed** means a price was worse or invalid at that instant.

Each delay is a separate scenario. A missing cover would leave the **$63.55** first stake exposed. The margin is unknown in that case.

<details>
<summary>Trace all 12 recorded states through five minutes</summary>

Each state starts at the time shown and ends just before the next row. The last row includes 300 seconds. Unbroken means neither named price has had a worse or invalid recorded update since the alert. Age expiry can change the simulation without a message. A repeated price can change the last report time without changing the displayed amounts.

| From (s) | Held | Unbroken | Current | Refreshed | Cover | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| 0.000 | Yes | Yes | Yes | No | FanDuel | +$1.55 |
| 44.024 | No | No | No | No | FanDuel | +$1.02 |
| 46.881 | Yes | No | Yes | No | FanDuel | +$1.55 |
| 60.001 | Yes | No | No | No | FanDuel | +$1.55 |
| 104.613 | No | No | No | No | FanDuel | +$1.02 |
| 107.746 | Yes | No | No | No | FanDuel | +$1.55 |
| 164.065 | No | No | No | No | FanDuel | +$1.02 |
| 166.019 | Yes | No | No | No | FanDuel | +$1.55 |
| 224.014 | No | No | No | No | FanDuel | +$1.02 |
| 226.546 | Yes | No | No | No | FanDuel | +$1.55 |
| 283.362 | No | No | No | No | FanDuel | +$1.02 |
| 283.663 | Yes | No | No | No | FanDuel | +$1.55 |

</details>

[Entry prices](../evidence/at_alert.csv) · [Next messages](../evidence/next.csv) · [Checkpoints](../evidence/paths.csv) · [Intervals](../evidence/intervals.csv) · [Source and definitions](../evidence/README.md)

[Study](../README.md) · [All games](README.md) · [← Previous](nationals-athletics.md) · [Next →](white-sox-blue-jays.md)
