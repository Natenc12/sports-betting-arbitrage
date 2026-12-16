# Did the second price survive five seconds?

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

**Nineteen of 21 pairs still looked profitable after five seconds. None had two new qualifying price reports.** Both statements can be true because an archive carries a price forward until it records a new one. The zero has to be read against how often these prices were reported at all. For the MLB selections, a new message within five seconds was rare, so this test cannot separate a price that stayed on offer from one that was withdrawn.

This replay uses 112,407,210 pregame records across Major League Baseball, college football and the NFL. The [input audit](archive.md) follows the 371.8 million raw rows through eligibility. It is a separate experiment from the [periodic scan study](retail.md).

The 21 alerts come from three leagues. Twelve are MLB games, which the [MLB study](../docs/baseball.md) and the [case histories](../cases/README.md) follow one by one. Nine are college football games. The NFL screen produced none. Figures quoted for the 12 MLB alerts describe that subset only.

## One decision per game

A book qualifies when it has a price on each side, both reports are at most a minute old and the sum of the two implied costs lies between 1.00 and 1.20. The replay processes all messages with the same millisecond together. A second update for the same selection at that time invalidates it until another report resolves the ambiguity.

Compare opposing half-point spreads and totals, plus baseball winners. Take the best eligible price per side from distinct books. Require a margin after a half-cent reserve per dollar of payout, cap gross return at 5% and stop opening positions 15 minutes before the listed start. With $100 combined, each stake must be at least $1.

The backup rule asks which side to buy first. Look for a third book that can cover the other side at break-even or better, including the same allowance. Choose the ordering with the better backup and take the first qualifying alert in the game.

| Sport | IDs with messages | Books observed | Pair alone | With backup | At limits after 5 s | Both reported again and eligible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MLB | 427 | 7 | 102 | 12 | 12 | 0 |
| College football | 1,031 | 4 | 88 | 9 | 7 | 0 |
| NFL | 119 | 4 | 23 | 0 | 0 | 0 |
| **Total** | **1,577** | | **213** | **21** | **19** | **0** |

Both searches start from scratch. A later opportunity can qualify with a backup even if the first pair did not have one. An NFL zero means no backup-qualified decision in this screen. Football supplied prices for Caesars, DraftKings, Fanatics and FanDuel. Baseball also had bet365, BetMGM and BetRivers. That difference limits sport-to-sport comparisons.

[Actual decisions](ledger/alerts.csv) · [Size by sportsbook](ledger/sizes.csv) · [Search code](native/screen.hpp) · [Original design](protocols/retail.md#64-can-the-slow-retail-finding-be-explained-by-the-sampling-interval)

## One pair, five tests

![Checkpoint matrix. Nineteen were at limits and 18 uninterrupted at five seconds, with no new qualifying pair. At one minute two boards remained eligible and 16 alternative or original covers were available.](figures/cover.svg)

- **Both at limits** checks the last known prices against the original limits. A price may have recovered.
- **Never worse** also checks for any intervening deterioration or invalidation.
- **Both current** requires both complete boards to pass the age and price tests at that moment.
- **Both reported** adds a later report for each selected side. A repeated price counts.
- **Any cover** assumes the first purchase succeeded, then looks for the best eligible opposing price at any other book, including a price that locks in a loss.

At 120 seconds, one pair passed the new-report test. Its presence there says nothing about continuous availability. See the [individual checkpoints](ledger/checkpoints.csv) and [all rule summaries](ledger/clocks.csv).

### How often did the selected MLB prices report?

A count of zero fresh pairs is informative only if fresh reports were expected. I measured this for the 12 MLB alerts, whose 24 selected prices are the two sides chosen at each alert.

| Selected MLB prices | Count |
| --- | ---: |
| Any later message within 5 seconds | 2 of 24 |
| Any later message within 5 minutes | 22 of 24 |
| No message within 5 minutes | 2 of 24 |
| Median wait among the 22 observed | 60.07 s |

The first new messages for those two prices arrived at 273 ms and 282 ms in different games. No MLB alert had a later message on both selected sides within five seconds. The strict matching rule found a comparison for just two of the 12 alerts. A [broader check](../docs/cadence.md) found 75 earlier five-second windows in six games, with no pair reporting on both sides. That makes silence weak evidence that a price disappeared. I have no equivalent measurement for the nine college football alerts. [First later message on each selected price](../evidence/next.csv)

## What was at risk?

Keep the first stake fixed. Recalculate the second stake to obtain the same gross payout on either outcome. The priced margin includes the half-cent allowance. In the last column every unresolved first stake loses. Each row restarts from the original alerts.

| Wait | Priced covers | Margin on those covers | First stakes without cover | Adverse total |
| --- | ---: | ---: | ---: | ---: |
| 5 s | 21 | +$30.96 | $0.00 | +$30.96 |
| 15 s | 19 | +$27.95 | $65.48 | −$37.53 |
| 30 s | 18 | +$23.43 | $104.17 | −$80.74 |
| 60 s | 16 | +$6.27 | $181.40 | **−$175.12** |
| 120 s | 17 | +$19.83 | $196.19 | −$176.36 |
| 300 s | 11 | +$5.55 | $445.27 | −$439.72 |

Totals use unrounded stakes. A missing record is an unknown purchase outcome. The adverse column measures exposure under an assumption. At five seconds only **one** of the 21 simulated covers used an opposing quote with a newer report. Keeping the others available is generous.

## What changed with the clock?

| Maximum age at selection | Two books, three leagues | Third-book backup, three leagues | Two books, MLB | Third-book backup, MLB |
| --- | ---: | ---: | ---: | ---: |
| 5 seconds | 52 | 1 | 28 | 1 |
| 60 seconds | 213 | 21 | 102 | 12 |
| 2 minutes | 245 | 35 | 121 | 20 |
| 15 minutes | 331 | 74 | 152 | 43 |

The MLB columns are a subset of the three-league columns. Moving the age limit from five seconds to 15 minutes takes the backup-qualified count from 1 to 74 across the three leagues and from 1 to 43 in MLB. The number of opportunities therefore depends mostly on how long a silent price is assumed to remain usable. [MLB age sensitivity](../docs/sensitivity.md#how-old-is-too-old)

The eight three-league rules produce 972 first selections across 331 distinct IDs. The main calculation timestamps football price runs at their start. A separate sensitivity also credits their final resends as they arrive. Under that clock, the primary NFL count rises from zero to one. See the `ends` rows in [the clock comparison](ledger/clocks.csv).

Of the 84,044,794 records with usable prices, the amount field was blank on 83,807,826 and zero on 236,968. **None recorded positive size.** A book can be quiet while willing to accept a purchase. A disconnected feed can be equally quiet. Neither condition establishes how fast a program would have to be.

[Rebuild all 972 decisions](replication.md#three-league-replay) · [Follow all 12 baseball games](../cases/README.md) · [Watch Seattle drop and recover](../cases/reds-mariners.md)

---

[Next · The cost of data](costs.md) · [Back to the investigation](README.md)
