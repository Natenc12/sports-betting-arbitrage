# Evidence by question

[The second price](../../README.md) · [Research guide](../README.md) · [Sources](../sources.md) · [NBA decisions](../orders/README.md) · [Reproduction guide](../replication.md)

These **75 CSV tables** contain 8,077 rows of file information, selected public cases and numerical results. Each link opens a table directly on GitHub. The following extracts sit outside this count. The [MLB extract](../../evidence/README.md) contains the message-level history for the detailed baseball replay. The [NBA decision extract](../orders/README.md) records every simulated attempt for the 22 repeat-test triggers at 5 ms. Its total equals the `stress` value of −2.0339283 in the reserved, cheaper-first, 5 ms row of `basketball`. The [hockey example](../scores.md#the-four-ticket-hockey-case) includes selected prices and sizes for one four-claim portfolio.

**Units.** Monetary values are dollars unless listed as cents, unit stakes or percentages. An empty value means unavailable or inapplicable. A zero is a recorded or calculated zero. In the order replays `floor` generally subtracts purchase costs and recorded fees. `stress` also deducts the chosen reserve. Time conventions vary by source. Check the linked chapter before joining tables.

**Scope.** Variant rows often use the same prices. Comparing rules is appropriate. Adding their dollar results or sample sizes is usually meaningless. The original source recordings, address histories and restricted player quotes stay outside this repository. [Sources](../sources.md) gives the attribution and terms for each table's inputs.


## [Source coverage](../archive.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [files](files.csv) | 127 | Six SmartStake datasets. One row per Parquet file, with file digest, compressed bytes and footer rows. |
| [versions](versions.csv) | 194 | NFL publication history. Each week and Git commit is one version. Repeated hashes identify unchanged files. |
| [recordings](recordings.csv) | 22 | One full exchange file per UTC hour. `selected` covers the main extract. `pregame` is a separate extract of other matches from the same file. |
| [inventory](inventory.csv) | 12 | File counts, hashes counted distinctly, bytes and deduplicated bytes by manifest and extension in the final analysis. |

## [Player markets](../players.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [player_markets](player_markets.csv) | 24 | First crossings per player-game versus repeated comparisons. `added` counts new player-games from milestone listings. |
| [stale](stale.csv) | 16 | Mix older quotes with current ones. `new` and `lost` compare the same matched subset after a deliberate time shift. |
| [player_pairs](player_pairs.csv) | 11 | Same player, game and threshold in two windows. `both` was positive in each. |
| [player_history](player_history.csv) | 44 | Two periods and 22 rules. `rank` uses weeks 1–9. `later` uses weeks 10–18. Both quoted and net results are in cents. |
| [player_stress](player_stress.csv) | 12 | Change the second quote, use the third book or leave a side uncovered. Signed monetary values here are in cents. |
| [player_clocks](player_clocks.csv) | 18 | Restricted NFL days, grouped by market and timing test. `hits` counts player-games and `hit_games` counts games. |
| [player_samples](player_samples.csv) | 8 | Small NBA and NHL comparison sets. Look at the number of games alongside the number of quotes. |
| [strikeouts](strikeouts.csv) | 5 | MLB closing offers paired at progressively wider timing tolerances. `max_gap_sec` of zero requires matching timestamps. |

## [Retail and price timing](../retail.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [competitions](competitions.csv) | 22 | League and period totals. `boards` counts game, market, threshold and scan combinations. `checked` requires an independent schedule match. |
| [pools](pools.csv) | 54 | Overlapping subsets of sportsbooks. The same price can enter many subsets. |
| [retail_stress](retail_stress.csv) | 8 | Alternatives to the preferred sportsbook cover and a check on reports for the first price. |
| [fixtures](fixtures.csv) | 1,752 | Game, earliest and latest scheduled times, team combinations, file counts and inclusion decision for three leagues. |
| [sizes](sizes.csv) | 21 | Message counts and reported size fields by sport and book. A missing value cannot establish available capacity. |
| [alerts](alerts.csv) | 972 | First decision per sport, game, age limit in seconds and rule. `plain` uses two books. `zero` requires the spare to break even. |
| [checkpoints](checkpoints.csv) | 210 | The 21 primary decisions at ten later times in milliseconds. `net` is blank when the cover cannot be priced. `lost` is the downside on the first stake. |
| [clocks](clocks.csv) | 350 | Three-league variants. `start` uses initial reports. `ends` also credits terminal football resends. `renewed` requires a qualifying pair with two new reports. |

## [Data costs and capacity](../costs.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [usage](usage.csv) | 1,033 | Calls and modeled chargeable scans per day and league for one market. |
| [candidates](candidates.csv) | 179 | Grouped outcomes per date and subscription market. A market in `skip_if` takes priority if included in the same menu. |
| [subscriptions](subscriptions.csv) | 1,140 | Selected menu per period, start, rule and scenario. `end` is exclusive. `floor` and `double` price the same selection rule at 0.5¢ and 1¢ per dollar of payout. |
| [month](month.csv) | 22 | Payout, first and second outlay, league counts and margins by date in the selected month, before the fixed fee. |
| [failures](failures.csv) | 52 | Recompute after one adverse response, replacement, unpaired purchase or refund at the indicated size. |
| [scaling](scaling.csv) | 36 | Reselect at doubled stakes and the higher reserve. `kept` counts qualifying games, `later_price` counts first-side checks. |

## [Exchange and soccer studies](../exchanges.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [routes](routes.csv) | 6 | Original 5–60 second comparison of mixed venues. For retail, `left_first` starts at DraftKings and `right_first` at FanDuel. |
| [exchange_pairs](exchange_pairs.csv) | 26 | Exchange fee and freshness assumptions. `dec5` and `dec_both5` use replacement fees on four and two recent quotes respectively. |
| [exchange_waits](exchange_waits.csv) | 132 | Later observations in milliseconds, split into carried prices, risk when one side remains and new supporting reports. |
| [mma](mma.csv) | 144 | Fight scenarios by venue set, rule and horizon. `stress` is a cost per dollar. The table distinguishes missing scans from missing legs. |
| [two_clocks](two_clocks.csv) | 24 | Pregame and in-play soccer by alignment rule. `first` counts first positive matches. |
| [binary_scope](binary_scope.csv) | 15 | Records and same-bin matches across 15 categories. `exact` uses the 250 ms bin. |
| [binary](binary.csv) | 24 | Buy and sell screens by quantity and fee coefficient. `flagged` tracks timing and quality warnings. |
| [snapshots](snapshots.csv) | 14 | Compact market comparisons by sport and contract relationship. `episodes` counts positive runs. |
| [recheck](recheck.csv) | 12 | Earlier starts compared with full books on the venue or collector clock. `lag` is milliseconds. |
| [soccer_scope](soccer_scope.csv) | 3 | One row per feed family for the 15 soccer hours. `games_hit` counts matches with at least one signal before the kickoff filter. |
| [soccer](soccer.csv) | 4 | 167 matches after scheduled kickoff. `gain` grades the remaining risk at recorded scores. `low` and `high` bound it. `yes` and `no` count sets by contract type. At five shares a YES set pays $5 and a NO set pays $10. `payout` totals the simulated payout, using final scores for exposed positions. |
| [pregame](pregame.csv) | 7 | Independent matches in the same hours. `triggers` counts matches and `positives` counts qualifying times. |
| [passive](passive.csv) | 4 | Pregame soccer bids with the specified activation delay and matching proxy. |

## [NBA order simulations](../basketball.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [windows](windows.csv) | 2 | Scheduled and active games, time observed in game-milliseconds and listed lines in the two reserved windows. |
| [basketball](basketball.csv) | 72 | Order, delay, sample and repetition rule. `dense` allows eligible new runs at least two seconds apart. `bare` stresses the worst complete loss of cover. |
| [periods](periods.csv) | 72 | Subgroups of the original repeated signals. `charged` and `earlier` separate the fee regimes. `other` overlaps them. |
| [lifetimes](lifetimes.csv) | 24 | Availability of the original 35 pairs at each delay. `market` uses venue events and `recv` uses the collector clock. |
| [simultaneous](simultaneous.csv) | 84 | Both requests at once. `L` is the modeled delay each way. `single50` denies one successful request and blocks the line for 50 ms. |
| [capacity](capacity.csv) | 12 | Matched size with hindsight. `ms` of −1 uses size visible at discovery. `cap` of zero is uncapped. |
| [nba_size](nba_size.csv) | 14 | Commit to the displayed quantity at discovery with or without a cap, then simulate actual arrival delays. |
| [depth](depth.csv) | 294 | First-signal tests of size, age, full versus partial fills and additional price levels. |
| [standing_orders](standing_orders.csv) | 32 | Resting bids. `comp` also allows evidence from the opposite contract. Queue priority is unknown. |
| [retries](retries.csv) | 24 | Cheaper first, reserved games. `slot` zero is no opening. Positive numbers give the attempt on which cover succeeded. The two negative counts compare net before and after the reserve. |
| [nba_scores](nba_scores.csv) | 6 | Replay of reserved cheaper-first orders. `payout` counts one per covered pair. `joint_payout` allows a single score per game. `graded_payout` uses recorded scores. |
| [nba_dates](nba_dates.csv) | 50 | Both order styles on all planned dates. `known` counts evaluated signals. `stress` includes the half-cent reserve. |
| [resampling](resampling.csv) | 2 | 10,000 date draws. `up` counts positive simulated totals. `up_days` counts positive observed dates. |

## [Completed purchases and exposure](../receipts.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [purchases](purchases.csv) | 8 | Match the two named initiating purchases. `ts` uses publication and `rec` uses receipt. `matched` counts address–signal pairs. |
| [balanced](balanced.csv) | 8 | Compare the full amount to the equalized portion and the optimum over fractions, for all buyers and the first qualifying buyer. |
| [quantities](quantities.csv) | 4 | Separate equal from unequal pairs. `floor` includes the cost of every excess share and the recorded fees. |
| [common_scores](common_scores.csv) | 2 | Sum pair minima, then enforce one final score within a signal, address and game, or whole game. `at_score` uses the recorded final result. |
| [substitutions](substitutions.csv) | 5 | Replace simulated prices with those of selected successful purchasers. `favorable` also credits improvements on remaining cases. |
| [selection](selection.csv) | 3 | Earlier address selection, returns to the later original sample and results after excluding the best game or day. |
| [participants](participants.csv) | 9 | Original candidates evaluated on other games. `robust_sum` sums the selected survivors. `stress` describes the whole group. |
| [concentration](concentration.csv) | 13 | Performance of the later selections across game sets. `without_first` omits the address with the largest contribution. |
| [exposure](exposure.csv) | 8 | Hindsight optimization over fractional trades on a block clock. `seconds` of −1 allows the whole game. |
| [timing_risk](timing_risk.csv) | 6 | Temporary exposure using recorded scoring progress. `lead` gives the score log a head start in seconds. `none` ignores the play record. |

## [Portfolios across scores](../scores.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [ticket_search](ticket_search.csv) | 14 | Sportsbook searches by panel and competition. Repeated comparisons and distinct games have separate columns. |
| [score_tests](score_tests.csv) | 12 | Extra coverage from related lines under different settlement, reserve and cap assumptions. |
| [ticket_prices](ticket_prices.csv) | 30 | Prices observed again at later scans. `lag` counts scans and `median_s` measures elapsed seconds. |
| [states](states.csv) | 3 | Exchange price intervals by sample. Subtract `observed_states` to count empty intervals. `extra_games` tracks opportunities beyond pairs. |
| [hockey](hockey.csv) | 32 | Ticket quantities, delay settings, filled orders and minimum net in the two hockey cases. `repair_floor` allows a further attempt. |

## [Independent baseball grades and lineups](../lineups.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [grades](grades.csv) | 4 | One comparison per game, player and statistic. `conflict` counts disagreements with independent grades. |
| [grade_dates](grade_dates.csv) | 5 | Same disputed statistics at nearby local dates. `matches` counts agreements among `compared` unique comparisons. |
| [posting](posting.csv) | 12 | Coverage and directional moves around lineup posts, including the earlier control windows. |
| [movements](movements.csv) | 12 | Percentage-point changes. Weight the `up` and sign-reversed `down` means by `ref_change_n` for signed movement. The `large` mean retains the original signs. |
| [lineups](lineups.csv) | 15 | Simulated one-unit entries and return percentages by period and direction. `combined` is the main comparison. |
| [lineup_dates](lineup_dates.csv) | 83 | Total net units, entries, games and outcomes by local baseball date for resampling. |

## [Computation](../compute.md)

| Table | Rows | What one comparison means |
| --- | ---: | --- |
| [benchmark](benchmark.csv) | 132 | Work per recording hour and pass. `work_ns` sums measured batch service time. `checks` counts candidate pairs evaluated. |
| [completion](completion.csv) | 210 | Service time and completion with modeled backlog at each first alert. Both timing files use nanoseconds and iteration zero is the warmup. |

[Back to the research guide](../README.md)
