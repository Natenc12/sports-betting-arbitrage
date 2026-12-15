# All 12 MLB alerts

[Main study](../README.md) · [When the second price was missing](#when-the-second-price-was-missing) · [Methods](../docs/README.md) · [Evidence](../evidence/README.md)

Each game opens a five-minute history with the prices, stakes, later messages and every change in the simulation. The games are ordered by alert time.

## The first five seconds

Only **2 of 24 prices** received a later message by five seconds. These are all **3 messages** on the selected sides, ordered by time since each game’s alert. Seattle fell from 2.50 and recovered. The Mets price repeated unchanged.

| Delay | Book and selection | Odds |
| --- | --- | --- |
| 273 ms | FanDuel · [Mariners −1.5](reds-mariners.md) | 2.46 |
| 282 ms | DraftKings · [Mets +1.5](braves-mets.md) | 1.6993007 |
| 674 ms | FanDuel · [Mariners −1.5](reds-mariners.md) | 2.50 |

## How long until the next report?

Each time below is the **first later message** on that exact selection. It can repeat the price, change it or give an ambiguous result. “No message” means none in the next five minutes.

| Game | First side | Second side |
| --- | --- | --- |
| [Nationals at Athletics](nationals-athletics.md) · Five minutes of silence | 164.038 s | No message |
| [Pirates at Guardians](pirates-guardians.md) · A recovery hides five interruptions | No message | 44.024 s |
| [White Sox at Blue Jays](white-sox-blue-jays.md) · A gap shorter than a second | 59.956 s | 11.907 s |
| [Orioles at Astros](orioles-astros.md) · A 620 ms window | 60.184 s | 10.187 s |
| [Reds at Mariners](reds-mariners.md) · What one second hides | 61.446 s | 0.273 s |
| [Pirates at Yankees](pirates-yankees.md) · Neither selected price triggered the alert | 118.551 s | 105.567 s |
| [Padres at Braves](padres-braves.md) · The missing second price | 59.727 s | 118.001 s |
| [Royals at Tigers](royals-tigers.md) · One millisecond past the cutoff | 116.568 s | 89.996 s |
| [Braves at Mets](braves-mets.md) · A repeat is a report | 0.282 s | 111.594 s |
| [Brewers at Angels](brewers-angels.md) · A replacement can improve the margin | 18.468 s | 14.634 s |
| [Dodgers at Cubs](dodgers-cubs.md) · The backup starts the clock | 26.327 s | 93.256 s |
| [White Sox at Red Sox](white-sox-red-sox.md) · Two ways to lose a price | 179.715 s | 31.199 s |

[View the first later batch for each selected price](../evidence/next.csv)

## When the second price was missing

The first purchase is assumed. A gap starts when no other book qualifies at **any** price. Even a cover that locks in a loss ends the gap. Of 12 games, **10** had a gap at some point and **4** were still missing a cover at the five-minute checkpoint.

![When covers were missing for each game. Exact elapsed times appear below.](../docs/figures/coverage.svg)

| Game | Gaps | Missing (s) | Priced at 5 min |
| --- | --- | --- | --- |
| [Nationals at Athletics](nationals-athletics.md) | 3 | 74.211 | No |
| [Pirates at Guardians](pirates-guardians.md) | 0 | 0.000 | Yes |
| [White Sox at Blue Jays](white-sox-blue-jays.md) | 1 | 0.860 | Yes |
| [Orioles at Astros](orioles-astros.md) | 1 | 2.963 | Yes |
| [Reds at Mariners](reds-mariners.md) | 1 | 0.636 | Yes |
| [Pirates at Yankees](pirates-yankees.md) | 2 | 97.648 | No |
| [Padres at Braves](padres-braves.md) | 1 | 13.020 | Yes |
| [Royals at Tigers](royals-tigers.md) | 3 | 93.177 | Yes |
| [Braves at Mets](braves-mets.md) | 0 | 0.000 | Yes |
| [Brewers at Angels](brewers-angels.md) | 1 | 1.590 | Yes |
| [Dodgers at Cubs](dodgers-cubs.md) | 2 | 159.049 | No |
| [White Sox at Red Sox](white-sox-red-sox.md) | 3 | 85.089 | No |

<details>
<summary>Inspect all 18 gaps, including recoveries</summary>

| Game | Start (s) | End (s) | Gap (s) |
| --- | --- | --- | --- |
| [Nationals at Athletics](nationals-athletics.md) | 105.799 | 169.055 | 63.256 |
| [Nationals at Athletics](nationals-athletics.md) | 229.044 | 234.316 | 5.272 |
| [Nationals at Athletics](nationals-athletics.md) | 294.317 | Still open | 5.683 |
| [White Sox at Blue Jays](white-sox-blue-jays.md) | 14.878 | 15.738 | 0.860 |
| [Orioles at Astros](orioles-astros.md) | 125.349 | 128.312 | 2.963 |
| [Reds at Mariners](reds-mariners.md) | 298.828 | 299.464 | 0.636 |
| [Pirates at Yankees](pirates-yankees.md) | 93.980 | 105.567 | 11.587 |
| [Pirates at Yankees](pirates-yankees.md) | 213.939 | Still open | 86.061 |
| [Padres at Braves](padres-braves.md) | 59.902 | 72.922 | 13.020 |
| [Royals at Tigers](royals-tigers.md) | 60.001 | 117.547 | 57.546 |
| [Royals at Tigers](royals-tigers.md) | 177.548 | 189.758 | 12.210 |
| [Royals at Tigers](royals-tigers.md) | 249.759 | 273.180 | 23.421 |
| [Brewers at Angels](brewers-angels.md) | 234.734 | 236.324 | 1.590 |
| [Dodgers at Cubs](dodgers-cubs.md) | 80.973 | 93.279 | 12.306 |
| [Dodgers at Cubs](dodgers-cubs.md) | 153.257 | Still open | 146.743 |
| [White Sox at Red Sox](white-sox-red-sox.md) | 91.200 | 98.588 | 7.388 |
| [White Sox at Red Sox](white-sox-red-sox.md) | 158.589 | 204.221 | 45.632 |
| [White Sox at Red Sox](white-sox-red-sox.md) | 267.931 | Still open | 32.069 |

</details>

Durations stop at five minutes even if the last gap is still open. These are intervals under the replay’s age and board rules. A gap does not establish that a sportsbook refused an order. [How intervals are built](../docs/README.md#between-checkpoints) · [Every interval](../evidence/intervals.csv)

[Return to the study](../README.md) · [What changes under other rules?](../docs/sensitivity.md)
