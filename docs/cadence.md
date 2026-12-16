# How often do the selected MLB prices report within five seconds?

[Full investigation](../README.md) · [Sensitivity tests](sensitivity.md) · [MLB study](baseball.md) · [Design history](design.md) · [Data](../evidence/README.md)

Five seconds after the 12 primary MLB alerts, **2 of the 24 selected prices** had a new report and **no pair** had new reports on both sides. This chapter asks whether that silence is unusual for the same prices. It follows the same books, sides and lines through ordinary five-second windows in the two hours before each alert.

**Six of the 12 games had an eligible earlier window, 75 windows in total. In those six games no alert pair had two new reports, and neither did any earlier window.** The baseline is thin. Padres at Braves and Orioles at Astros supply 62 of the 75 windows, and in five of the six games at least one selected price never reported in any window. Counting each price in each window gives 150 price-windows. A single price reported in 32 of them, and never in the same window as its partner. On this evidence a silent five seconds looks ordinary for these streams and says little about whether the alert prices were still available.

The two prices that did report at the alerts belong to [Reds at Mariners](../cases/reds-mariners.md) and [Braves at Mets](../cases/braves-mets.md). Neither game has an eligible earlier window, so both drop out of the paired comparison. In the six games with a baseline, **0 of 12** alert prices reported against **1.504** expected from each game's own rates.

## What is counted

Each window starts at a clock *t* and contains the records after *t* up to and including *t* + 5 s.

| Outcome | What has to hold |
| --- | --- |
| New report | At least one usable record on that book and side in the window. A repeat at the same odds counts. A withdrawal, odds of 1.02 or less, or two records on one side in the same millisecond do not. |
| Two new reports | Both selected prices have a new report in the same window. |
| Still good | At *t* + 5 s each price costs no more than at *t*, and both boards pass the 60-second age check and the 1.00–1.20 consistency check. A silent price stays good until it ages out. |
| Independently confirmed | Two new reports, and the pair is still good. |

At an alert these are the published measures. New reports match `alert_new` in [matches.csv](../evidence/matches.csv), and still good and confirmed match **Current** and **Refreshed** in [paths.csv](../evidence/paths.csv). The command stops if any alert differs. [Definitions of Current and Refreshed](README.md#how-to-read-the-replay)

## Which earlier windows count

- **Broad rule.** A window may start at any recorded time on the contract from two hours to one minute before the alert, provided both selected books show complete boards that pass the alert's age and consistency checks. The two prices need not form an arbitrage. Only records at or before *t* decide eligibility. Windows never overlap.
- **Pattern rule.** The selected prices must also have reported at *t* in the same combination as at the alert. Alerts often fire as one price updates, and that price may be less likely to report again within seconds.

The [strict matched control](sensitivity.md#is-five-seconds-unusually-quiet) used the same reporting pattern with two further requirements. Each price's age had to be within 15 seconds of its age at the alert, and the two prices together had to cost at least $1 per $1 returned. The pattern rule drops both, because the strict control found a comparison for only two alerts.

Both rules were chosen after the alert outcomes and the strict match were known. They are exploratory additions, and the primary alerts and original controls are unchanged.

## Results

| Game | ID | Broad windows | Pattern windows | Alert prices reporting |
| --- | --- | ---: | ---: | ---: |
| [Nationals at Athletics](../cases/nationals-athletics.md) | m~39852b0b | 1 | 1 | 0 |
| [Pirates at Guardians](../cases/pirates-guardians.md) | m~f7aecf96 | 0 | 0 | 0 |
| [White Sox at Blue Jays](../cases/white-sox-blue-jays.md) | m~0a323381 | 5 | 0 | 0 |
| [Orioles at Astros](../cases/orioles-astros.md) | m~abfcf07a | 23 | 9 | 0 |
| [Reds at Mariners](../cases/reds-mariners.md) | m~6476d5be | 0 | 0 | 1 |
| [Pirates at Yankees](../cases/pirates-yankees.md) | m~d036cc01 | 0 | 0 | 0 |
| [Padres at Braves](../cases/padres-braves.md) | m~7d21e2ff | 39 | 17 | 0 |
| [Royals at Tigers](../cases/royals-tigers.md) | m~9da8e750 | 0 | 0 | 0 |
| [Braves at Mets](../cases/braves-mets.md) | m~9485478d | 0 | 0 | 1 |
| [Brewers at Angels](../cases/brewers-angels.md) | m~53ff20db | 5 | 1 | 0 |
| [Dodgers at Cubs](../cases/dodgers-cubs.md) | m~194f0e5b | 2 | 0 | 0 |
| [White Sox at Red Sox](../cases/white-sox-red-sox.md) | m~7bb3b8e8 | 0 | 0 | 0 |
| **Total** | | **75** | **28** | **2** |

Under the broad rule the six games with windows behaved as follows.

| Game | Windows | First price reported | Second price reported | Both reported | Pair still good |
| --- | ---: | ---: | ---: | ---: | ---: |
| Padres at Braves | 39 | 18 | 2 | 0 | 34 |
| Orioles at Astros | 23 | 0 | 9 | 0 | 21 |
| White Sox at Blue Jays | 5 | 0 | 3 | 0 | 5 |
| Brewers at Angels | 5 | 0 | 0 | 0 | 5 |
| Dodgers at Cubs | 2 | 0 | 0 | 0 | 1 |
| Nationals at Athletics | 1 | 0 | 0 | 0 | 1 |
| **Total** | **75** | **18** | **14** | **0** | **67** |

Expected counts add each game's own rates, so every game counts once however many windows it has.

| Outcome | Broad rule, observed / expected | Pattern rule, observed / expected |
| --- | --- | --- |
| Prices with a new report | 0 of 12 / 1.504 | 0 of 8 / 1.216 |
| Pairs with two new reports | 0 of 6 / 0.000 | 0 of 4 / 0.000 |
| Pairs still good | 6 of 6 / 5.285 | 4 of 4 / 3.660 |
| Independently confirmed pairs | 0 of 6 / 0.000 | 0 of 4 / 0.000 |

Averaged over games, a selected price reported in 12.5% of broad windows (median 9.8%, range 0% to 30%). The pooled rate over all windows is 21.3% and gives most weight to Padres at Braves, with 39 of the 75. Under the pattern rule, Padres at Braves' first price reported in 15 of its 17 windows and its second in none. No pair had two reports in any of the 28 pattern windows.

## How to read the comparison

No earlier window had two new reports, so the baseline point estimate for two reports, and for a confirmed pair, is zero under both rules. That zero shows such windows were uncommon in this archive. With 75 windows drawn mostly from two games, it is too little data to say how uncommon. Zero confirmed pairs at the alerts is consistent with ordinary reporting. For single prices the alerts show 0 reports against 1.504 and 1.216 expected. With six games and no statistical test, that gap is descriptive.

## Matching, clustering and limits

- **Matching.** Windows hold the game, contract, books and sides fixed. They do not match how favorable the prices were or, under the broad rule, how recently each price reported. Earlier windows contain no qualifying alert by construction, and pregame activity changes over two hours.
- **Clustering.** Windows within a game share one feed rhythm and are not independent draws. The 12 alerts fall on 10 UTC dates and several share books. No interval, standard error or significance test is computed.
- **Missing histories.** Six games have no eligible window and are left out of both observed and expected totals. Boards older than 60 seconds are ineligible, and the [source notes](../evidence/README.md#price-records) describe an outage and incomplete early histories. A recording gap inside a window looks like silence.
- **Scope.** Reporting frequency describes the archive. It cannot show whether a sportsbook would have accepted a bet. The [21 alerts across MLB, college football and the NFL](../investigation/timing.md) come from a separate replay, and this baseline does not carry over to them.

## Reproduce

From the project root, Python 3.9 or newer reads the included extract offline and writes no files.

```sh
python3 -m study.cadence
python3 -m study.cadence --game 'm~6476d5be'
python3 -m unittest discover -s tests -p 'test_cadence.py'
```

The command first verifies 810,060 messages in 22 games, the 12 alerts and the two strict controls against the published tables. It then measures each alert and both baselines with the same code, and `--game` lists every window for one game. The [tests](../tests/test_cadence.py) cover window boundaries, age limits, withdrawals, same-millisecond records, spacing, the two-hour and one-minute bounds and lookahead. They also recompute every count and total in the tables above from the included extract.

[Read the code](../study/cadence.py) · [Back to the sensitivity tests](sensitivity.md) · [Full investigation](../README.md)

---

Prices from [SmartStake MLB Mainline Odds (2026)](https://huggingface.co/datasets/SmartStake/mlb-mainlines), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Selection, transformations and attribution](../evidence/README.md). All results are simulations on historical records.
