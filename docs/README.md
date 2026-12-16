# How the MLB replay works

[Full investigation](../README.md) · [MLB study](baseball.md) · [12 games](../cases/README.md) · [Sensitivity tests](sensitivity.md) · [Reproduction](replication.md)

**Each alert starts two different comparisons.** First, track the original two prices even if a competing book later offers more. Second, assume the first purchase went through and look for any eligible way to cover it. The original pair can fail the first test and still have a replacement in the second.

| Stage | What remains |
| --- | ---: |
| [Source archive](../study/source.csv) | 565 game IDs |
| Keep one listed start per ID | 465 |
| Require pregame messages for the seven books | [427](../evidence/games.csv) |
| Require two qualifying prices at different books | [102](../evidence/five_seconds.csv) |
| Require an alternative at a third book | [12](../cases/README.md) |

The last two rows come from separate searches. Requiring a backup can change the time, line and books for the same game.

## Question and scope

After two opposing prices pass a fixed screen, how much evidence is there that both prices persist? The unit is the first qualifying alert for one archive game ID. A selection is a specific side, line, market, game and book. A board is the pair of prices a book reports for opposite outcomes. A cover is a simulated purchase of the opposite outcome for the same gross payout.

The prices were studied before building this package. The baseball results are retrospective, use a short period and include only 12 primary alerts on 10 UTC alert dates. Repeated horizons revisit the same alerts. Quote updates can cluster within a book or date. The study reports counts, exclusions and sensitivity tests. It does not treat millions of messages as independent observations, translate zero reports into a probability of refusal or estimate future returns.

## How an alert is selected

The archive has 67 provider labels. The seven below carry over the retail panel from the earlier multi-sport investigation. The goal was to compare named sportsbooks without mapping brands to each other or mixing them with exchange contracts. This is a convenience sample. A label in an archive does not establish that one person could use all seven, or that the sample represents other operators.

1. **Fix the sample.** The [source files](../study/source.csv) contain 149,734,016 rows across 565 IDs. Within each ID require one team pair, file and listed start. Verify no two IDs share the exact start and ordered pair. The 100 IDs with a start revision are excluded using the complete archive. Of the 465 remaining, 38 have no pregame rows after filtering. The 427 screened IDs include 415 date and team combinations. External schedule matching is a separate sensitivity.
2. **Match the proposition.** Use full-game winners, half-run handicaps and half-run totals. Negate the away handicap to match the home convention. Include alternative lines, but compare only identical thresholds. Winner rows require a null source line. Exclude exchange contract IDs. Keep bet365, BetMGM, BetRivers, Caesars, DraftKings, Fanatics and FanDuel. Treat each label as a different operator. Equivalent grading, listed pitchers and void rules are assumptions.
3. **Reconstruct the board.** Process all messages on a contract with the same millisecond together. A deletion, suspension, absent price, nonfinite number or decimal odds at most 1.02 withdraws the previous price. Multiple rows on one selection at that time disable it until a later update. A repeated identical price at a later time resets its age. Never carry a withdrawn price forward. No sequencing inside a timestamp is inferred.
4. **Apply the age check.** Both sides must be at most 60 seconds old, inclusive. For decimal odds `d`, a dollar of payout costs `1/d`. The two costs within a book must add to 1.00–1.20. This screens out internally crossed and unusually wide boards. The cutoffs are modeling choices. There is no normalization to fair probabilities because this exercise compares purchase costs.
5. **Find a pair.** At each recorded time at least 15 minutes before the listed start, select the cheapest price on each side. Different books must supply them. Let the costs be `p` and `q`. Require `1/1.05 ≤ p + q < 0.995`. This caps gross return at 5% as a crude protection against bad data and leaves a half-cent reserve per payout dollar. There is no search for a more convenient pair when the cheapest one fails. An eligible alert is neither a prediction nor a transaction.
6. **Look for a backup.** A total spend of $100 at entry buys a payout `U = 100 / (p + q)`. For each possible first side, find the cheapest opposing price at a third book. Keep the order with the larger backup margin `U × (0.995 − first cost − backup cost)`. It must be nonnegative. Both intended spends and the backup spend must be at least $1. Ties prefer a cheaper first side, then home or over. The backup is a screen at entry. Later prices are allowed to get worse.
7. **Stop after the first alert per ID.** Simultaneous contracts prefer spreads, totals, then winners, then ascending signed home line or total. Book ties are alphabetical. Numeric comparisons use a tolerance of `1e-9` and backup ranking rounds the margin to ten decimal places. Prices stay unrounded in the simulation.

Seven of the 12 primary alerts followed earlier two-book signals on the same game IDs. The Cubs and Dodgers pair qualified without a backup 26.448 seconds earlier. Only BetMGM, the backup, reported at the later alert. For Pittsburgh and the Yankees the new message was on the companion side of a selected book. The clock starts at the **first alert with a qualifying backup**. The selected prices can predate that alert. [All six underlying streams](../evidence/at_alert.csv)

A listed-start filter and an alert at a recorded timestamp cannot prove that a game was still in pregame trading. Only the quote replay uses information at or before each clock. Schedule exclusions use hindsight.

### Which side goes first without a backup?

Removing the backup requirement relaxes the entry condition. Both searches still rank the order of bets by the best available backup margin, even when that margin is negative. If no third book qualifies as a board, the cheaper side goes first. Of the 102 two-book alerts, 97 had no acceptable backup. The more expensive side went first in 17 of those 97. Order matters for the exposure after a missing second price.

## How to read the replay

The primary horizon is five seconds from the alert. Each delay is a scenario. Order latency is unknown. The selected prices are fixed as references. The initial first purchase is **assumed** successful. At each delay the replay selects the best opposing price from a current board outside the first book. This can include the original second book, the backup or any other eligible provider.

| Measure | What has to hold |
| --- | --- |
| Held | The latest recorded cost on each original side is no higher than its entry cost, ignoring age. A price can recover. |
| Uninterrupted | Neither named limit had a worse or invalid update anywhere in the recorded path. Ignores age and companion prices. |
| Current | Both original limits hold and both complete boards still qualify at the checkpoint. |
| Refreshed | Current, with later reports on both named selections strictly after the alert. The reports need not arrive together. |
| Cover updated | The selected opposing price, potentially from another book, has a later report. |

Intervals include changes at every event and the first millisecond after an age limit expires. A fresh, still-qualifying pair can be interrupted earlier. A new report can also contain exactly the old price. A recording gap has no unique explanation. Requiring two reports can favor active markets, while carrying a silent price forward can overstate availability.

For a cover at cost `h`, the conditional margin is `U × (1 − allowance − p − h)`, where `p` is the first-side cost. The two allowances are $0.005 and $0.01 per dollar paid out. They are assumptions. The cost switch holds entry times, selections and order fixed. At one cent, 10 of the 12 original pairs covered costs at entry and just three original backups broke even or better. This is a stress test of the original alerts. A fresh search with a one-cent allowance could select different games and times. If there is no cover, record the margin as unknown and count the first stake `U × p` as exposed. The downside column subtracts those stakes from the priced subtotal. It assumes every exposed purchase loses its stake, without charging the allowance on an absent pair. No subscription, tax, refusal, balance constraint or settlement discrepancy is included.

## Seattle by hand

At 00:35:37.203 UTC on July 22, 2026, game ID `m~6476d5be` matched Cincinnati +1.5 at 1.73529412 to Seattle −1.5 at 2.50. To give each outcome the same gross payout, divide the budget by the sum of the two costs per dollar returned. Keep full precision until the last step.

| Quantity | Calculation | Rounded result |
| --- | --- | ---: |
| Gross payout `U` | `100 / (1 / 1.73529412 + 1 / 2.50)` | $102.43 |
| Cincinnati stake `A` | `U / 1.73529412` | $59.03 |
| Seattle stake `B` | `U / 2.50` | $40.97 |
| Allowance `C` | `0.005 × U` | $0.51 |
| Initial margin | `U − A − B − C` | +$1.92 |
| Backup stake at bet365 | `U / 2.40` | $42.68 |
| Margin with the backup | `U − A − U / 2.40 − C` | +$0.21 |

The backup needs more cash for the same payout. After the first purchase the replay fixes the payout, so the combined stake can exceed $100. The [entry ledger](../evidence/at_alert.csv) shows why FanDuel initially drops out. Its Cincinnati price was already 59,915 ms old. The last valid age is 60,000 ms, so the switch occurs after `60,001 − 59,915 = 86` ms.

| Milliseconds after detection | What changed | Best simulated cover | Margin |
| ---: | --- | --- | ---: |
| 0 | All required boards qualified | FanDuel | +$1.92 |
| 86 | FanDuel’s companion exceeded 60 seconds | bet365 | +$0.21 |
| 273 | FanDuel’s Seattle price dropped to 2.46. Its companion was still stale. | bet365 | +$0.21 |
| 276 | The companion updated | FanDuel | +$1.25 |
| 674 | Seattle returned to 2.50 | FanDuel | +$1.92 |

[Follow the rest of Seattle’s five minutes](../cases/reds-mariners.md) · [All state intervals](../evidence/intervals.csv)

## Between checkpoints

A one-second snapshot misses both the switch to the backup at 86 ms and the worse price at 273 ms. To check the other games, the [interval calculation](../study/diagnostics.py) reevaluates the board after each recorded batch and at the first millisecond when a quote becomes too old. The replay combines adjacent intervals only when all recorded state fields agree.

The [five-minute comparison](../cases/README.md#when-the-second-price-was-missing) counts a gap if **no** eligible opposing price exists outside the first book. A worse price still counts as a price. Multiple consecutive states without a cover form a single gap. The last checkpoint uses the state at exactly 300,000 ms. Elapsed durations stop there, so they never include an extra millisecond.

Requiring both original boards to be current is stricter. The first side has already been assumed purchased in the replacement calculation, so that book can age out without creating a gap. These intervals describe the archive under the chosen rule. Unrecorded changes remain invisible.

## Related work and scope of the contribution

[SmartStake’s own baseball study](https://www.smartstake.app/learn/sharpest-sportsbooks-mlb-mainlines) examines market leadership and repricing on this archive. It flags the difficulty of distinguishing a slow response from a slow update. [Simon (2024)](https://pubsonline.informs.org/doi/10.1287/mnsc.2022.00456) investigates forecast behavior as MLB lines change. [Franck, Verbeek and Nüesch (2013)](https://www.wiwi.uni-muenster.de/uf/sites/uf/files/PublikationenNuuesch/2013franck_verbeek_nueesch_2013.pdf) examine sports arbitrage and constraints on taking prices.

This study keeps the same opposing selections fixed and compares endpoint prices, intervening reversals and fresh reports. It offers a reproducible measurement exercise. Establishing live fill rates requires different evidence, including rejected orders, accepted stakes and settlement records.

The separation of exploratory checks from the original rules follows concerns raised by [Arnott, Harvey and Markowitz on backtesting](https://people.duke.edu/~charvey/Research/Published_Papers/P138_A_backtesting_protocol.pdf). The replication instructions draw on the [Social Science Data Editors' README guidance](https://social-science-data-editors.github.io/template_README/template-README.html). The implementation has had no formal peer review.

[How sensitive are the results?](sensitivity.md) · [What was decided after seeing the data?](design.md) · [Read the code](../study/README.md)
