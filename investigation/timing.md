# Did the second price survive five seconds?

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

**Nineteen pairs still looked profitable. None had two new qualifying price reports.** Those statements can both be true. An archive can carry forward a price it has not seen again.

This replay uses 112,407,210 pregame records across Major League Baseball, college football and the NFL. The [input audit](archive.md) follows the 371.8 million raw rows through eligibility. It is a separate experiment from the [periodic scan study](retail.md).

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

| Maximum age at selection | Two books | Third-book backup |
| --- | ---: | ---: |
| 5 seconds | 52 | 1 |
| 60 seconds | 213 | 21 |
| 2 minutes | 245 | 35 |
| 15 minutes | 331 | 74 |

Those eight rules produce 972 first selections across 331 distinct IDs. The main calculation timestamps football price runs at their start. A separate sensitivity also credits their final resends as they arrive. Under that clock, the primary NFL count rises from zero to one. See the `ends` rows in [the clock comparison](ledger/clocks.csv).

Of the 84,044,794 records with usable prices, the amount field was blank on 83,807,826 and zero on 236,968. **None recorded positive size.** A book can be quiet while willing to accept a purchase. A disconnected feed can be equally quiet. Neither condition establishes how fast a program would have to be.

[Rebuild all 972 decisions](replication.md#three-league-replay) · [Follow all 12 baseball games](../cases/README.md) · [Watch Seattle drop and recover](../cases/reds-mariners.md)

---

[Next · The cost of data](costs.md) · [Back to the investigation](README.md)
