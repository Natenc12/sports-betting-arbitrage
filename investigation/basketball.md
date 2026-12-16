# What a second attempt costs

[Labels & Fills](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

On Polymarket, one seller offers a contract paying $1 if a team wins. Another offers a contract paying $1 if the other team wins or loses by fewer than four points. With common overtime and settlement rules, **at least one pays**. Sometimes both do. The test gives credit for just one payout.

The opening price is only half the decision. After buying one side, would you pay a worse price to make sure you were covered? In a repeat test on **62 different NBA games**, only 13 produced a signal. Across those games, securing the second side cost more than the original opportunities were worth.

![Of 22 signals, three never opened, twelve were covered on the first try for a $1.11 gain and seven cost $3.15 after retries.](figures/retries.svg)

**In brief**

- A rule chosen on 115 games earned a simulated **+$6.97** there. On 62 different games at the same assumed 5 ms each way it returned **−$2.03**, a loss of 1.51% on $134.37 spent.
- Three of 22 signals never opened. All 19 positions that opened ended covered. The 12 covered on the first try gained $1.11 together. The seven that needed a retry lost $3.15.
- Every planned stress test at 5 ms stayed negative. The one profitable delay setting, 100 ms, rests on a single game.
- [Four decision files](orders/README.md) let a reader replay all 22 signals and recompute every dollar by hand.

## Price on the screen versus a purchase

Suppose both orders went through at the prices on the screen. The 19 positions that opened in the replay would have made **+$2.29**. This gives the comparison a common set of positions. We only know which 19 after running the replay.

Two tests show why the $4.33 shortfall, calculated before rounding, cannot be attributed to the wait between orders alone.

- **Remove network delay.** With zero extra travel time, [two of the 22 signals](ledger/retries.csv) never opened and four needed another attempt to cover. Even at the same timestamp, the recorder and venue can tell different stories about the available price or quantity.
- **Send both orders together.** At five milliseconds each way the [simultaneous rule](ledger/basketball.csv) opened positions on all 22 signals. After fees, reserve and retries it lost **$2.99**. This rule could buy one side even when the cheaper order failed.

In the replay, an order that met the size and price tests paid its submitted limit. Giving the buyer every recorded price improvement reduced the sequential loss from $2.03 to $1.41. The [22-signal extract](orders/README.md) lets you check the sequential orders at five milliseconds. The other settings are summaries.

## How the rule earned a second test

The original recordings cover **115 games**. I started with Wednesday evenings and then tested two more sets of dates. The groups were analyzed out of calendar order. The rule evolved as the results came in.

| Original recording group | Active games | Game-hours | Market lines |
| --- | ---: | ---: | ---: |
| Wednesday evenings | 62 | 53.48 | 3,801 |
| Second group | 29 | 22.94 | 1,904 |
| Third group | 24 | 20.47 | 1,577 |
| **Total** | **115** | **96.89** | **7,282** |

I counted each line once across its two sides and added only the time each game was active in a recording window. These counts come from the source catalogs, which are outside this repository.

Look for the first eligible pair per game, then the start of each new qualifying run at least two seconds from the previous selected start. This gave **87 decisions in 35 games**. Compare four ways to decide which side to buy first. Assume five milliseconds each way and keep the same number of shares on both sides.

| First purchase | Opened and covered | Minimum net | If one opening lost all cover |
| --- | ---: | ---: | ---: |
| Cheaper | 82 | +$6.97 | **+$4.42** |
| More expensive | 81 | +$3.58 | −$67.37 |
| Older quote | 80 | +$6.68 | −$17.32 |
| Less quantity visible | 80 | +$7.04 | −$16.91 |

The last column removes every way to cover the single most damaging opening and gives it zero payout. Buying the cheaper side first limited the amount at risk. That made it the choice for a repeat test, even though another rule earned slightly more.

Two October dates with zero recorded fees contributed **$5.15 of the $6.97**. The other 42 decisions earned $1.82. Removing the most damaging cover there left −$0.72. This was already a warning about selection.

[Order comparison](ledger/basketball.csv) · [Fee periods](ledger/periods.csv) · [Original designs and reserved sample](protocols/nba.md)

## Two clocks and one decision

First reconstruct what the recorder had **received**. Then ask what the venue's own event sequence showed when an order would arrive. The clocks can disagree even with zero extra travel time. They give two measurements of a price. Neither can confirm that a particular customer could buy it.

![At discovery the recorder showed all 35 pairs and the venue clock showed 32. At 25 ms the counts were 25 and 12.](figures/clocks.svg)

1. Require two-sided, unambiguous quotes no more than five seconds old. Choose the smallest whole quantity from 5 to 100 shares with at least $1 of displayed value on each side and enough size at both prices. The pair must guarantee more than half a cent per dollar of payout after fees at the two displayed prices.
2. Charge the submitted price limit `p` plus `rate × p × (1 − p)` per share. The recorded rate was zero on two dates and 0.05 elsewhere. Deduct a further half cent per dollar of intended payout once when any leg is bought. The minimums and reserve are assumptions.
3. Send the cheaper order in the simulation. After its acknowledgment, find the cheapest currently visible contract covering it on the recorder clock. This can be the exact opposite contract or a substitute. Buy even if it locks in a loss.
4. Allow eight cover attempts. After each failed response wait another 25 ms before deciding again. At 5 ms each way, the first purchase can arrive at 5 ms, its acknowledgment at 10 ms, the first cover at 15 ms and a second at 50 ms. If no eligible cover is visible at a decision, wait 25 ms and look again. That still uses one attempt. A still-exposed opening gets zero payout.

The simulated purchase requires the full quantity at or below the limit on the venue clock when it arrives. It is all or nothing at one price. It assumes no added venue hold in these games, based on the closed catalog. There is no personal order log, queue guarantee or observation of rejections.

[Both clocks](ledger/lifetimes.csv) · [Run a synthetic order sequence](sequence.py) · [Tests of the order logic](../tests/test_sequence.py)

## The repeat test

The design fixed the rule before examining the new exchange prices. Of 66 scheduled games, 62 were still active in the recording windows, for **44.87 game-hours and 4,082 lines**. Some dates, the recording system and exchange were shared with earlier work. Some schedules, scores and retail prices were already known. This was a historical test on different games.

Of 22 signals in 13 games, three never opened. **All 19 openings were covered** at 5 ms each way. [Five of the seven recoveries](orders/README.md#all-22-decisions) used a different contract. Six of the seven recoveries cost more than one payout before the reserve and all seven did after it.

| Cover attempt that worked | Positions | Spent | Minimum net | Net as share of spending |
| --- | ---: | ---: | ---: | ---: |
| First | 12 | $87.442387 | +$1.112613 | +1.27% |
| Second | 6 | $41.759366 | −$2.954366 | −7.07% |
| Third | 1 | $5.167175 | −$0.192175 | −3.72% |
| **Total** | **19** | **$134.368928** | **−$2.033928** | **−1.51%** |

The design called for the two recording windows to be reported separately and together. Most of the loss came from the later window.

| Window | Active games | Signals | Opened and covered | Spent | Minimum payout | Reserve | Net | Net as share of spending |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eastern, 9–10 p.m. | 42 | 13 | 11 | $71.727855 | $72 | $0.360 | −$0.087855 | −0.12% |
| Midnight–1 a.m. Eastern the next morning | 20 | 9 | 8 | $62.641073 | $61 | $0.305 | −$1.946073 | −3.11% |
| **Both** | **62** | **22** | **19** | **$134.368928** | **$133** | **$0.665** | **−$2.033928** | **−1.51%** |
| Original sample, for comparison | 115 | 87 | 82 | $589.033846 | $599 | $2.995 | +$6.971154 | +1.18% |

**Could two payouts have changed this?** A separate check replayed the actual choices of contract made by the simulation, including substitutes. Fifteen of the 19 covered positions could have paid twice at some score. **None did at the recorded scores.** Constraining all positions in each game to one common score also left the minimum unchanged. The lowest possible payout was $133, the highest $232 and the payout at the recorded scores was $133. This follow-up uses scores only after fixing the simulated purchases. [All six timing checks](ledger/nba_scores.csv)

Why does one score matter? Adding up every position’s best payout gives $243. In Utah at Golden State, [S18 and S19](orders/README.md#all-22-decisions) could each pay twice, but one needs exactly 218 points and the other needs 219 or 220. That rules out $6. In Memphis at Toronto, one position needs Memphis to win by one and another needs 230 total points. An even total requires an even margin, ruling out another $5. The [score check](nba.py) accounts for both conflicts.

The [reserved design](protocols/nba.md#45-a-reserved-sample-for-conditional-purchases) listed these stress tests before the new prices were examined. The no-reserve row is shown for reference. Every row stayed negative on the new games.

| Planned check at 5 ms each way | Original 87 decisions | Repeat 22 signals |
| --- | ---: | ---: |
| No reserve | +$9.97 | −$1.37 |
| **Half-cent reserve, the primary result** | **+$6.97** | **−$2.03** |
| Full-cent reserve | +$3.98 | −$2.70 |
| Credit every price improvement, keep the reserve | +$7.93 | −$1.41 |
| Remove the best game | +$4.45 | −$2.37 |
| Remove the best date | +$2.92 | −$2.37 |
| Refuse the worst single purchase and block its contract for 50 ms | +$5.60 | −$3.12 |
| One opening loses all cover | +$4.42 | −$4.47 |
| First signal per game only | +$2.63 | −$0.63 |

Excluding all four games flagged in the source checks removed no decisions.

| Extra time each way | Cheaper first, openings | Cheaper first, net | Both orders together, net |
| --- | ---: | ---: | ---: |
| 0 ms | 20 | −$0.20 | −$1.99 |
| **5 ms** | **19** | **−$2.03** | **−$2.99** |
| 10 ms | 18 | −$5.27 | −$3.35 |
| 15 ms | 15 | −$3.63 | −$4.04 |
| 25 ms | 11 | −$4.32 | −$6.98 |
| 100 ms | 5 | **+$5.41** | −$7.34 |

Every setting from 0 to 25 ms lost money. [The 100 ms exception](#why-the-slowest-setting-won) comes from one game.

**Could this just be a bad stretch?** Yes. Of 25 planned dates, six gained, four lost and 15 had no signal. Eight of those 15 had no eligible game. Resampling entire dates with replacement 10,000 times gave a central 95% range of **−$6.26 to +$1.08**. Of those resamples, 1,383 were positive. Restricting to the 17 dates with games gave −$6.14 to +$1.09. These ranges describe sensitivity to the recorded dates. They cannot establish the probability of future profit.

The largest single-date loss was November 27 at −$1.64. Removing that date leaves **−$0.40**. This check was chosen after seeing the results, so it shows concentration and carries no weight as a test. The two samples share no games and no recorded hours. Eleven of the 17 active repeat dates also appear in the first study, so only six dates are entirely new.

[Recording windows](ledger/windows.csv) · [Attempts](ledger/retries.csv) · [Orders and delays](ledger/basketball.csv) · [All dates](ledger/nba_dates.csv) · [Resampling](resample.py) · [Results](ledger/resampling.csv)

## One game, two failures

*This example was selected after the results were known because it holds most of the loss. It illustrates a mechanism and says nothing about how often that mechanism occurs.*

Lakers at Spurs on November 27 produced two signals, **S16 and S17**, in game `nba-lal-sas-2026-11-27`. One paired contracts on total points and the other on the winning margin. Both openings filled and both ended covered. One ran short of shares and the other ran into a higher price.

| What the simulation saw | Total points | Winning margin |
| --- | ---: | ---: |
| Net if both starting prices had held, after reserve | +$0.1316 | +$0.2126 |
| Opening purchase arriving at 5 ms | 7 shares at 15.3¢ | 5 shares at 31¢ |
| First cover chosen at 10 ms on the recorder clock | 80.9¢ | 62¢ |
| Venue book when that cover arrived at 15 ms | Price held, only 4 shares available | 5 shares available, price had risen to 88.9¢ |
| Why it failed | Too few shares | Price above the limit |
| Substitute line chosen at 45 ms, bought at 50 ms | 92.9¢ a share | 86¢ a share |
| Net after reserve | −$0.6774 | −$0.9586 |

The apparent gain of **$0.34 became a loss of $1.64**, or 12.05% of the $13.58 spent. A chart of prices alone would have missed the total-points failure, because its price held when the order failed.

**Recorded purchases point the other way for the same signals.** In the [price substitution test](receipts.md#could-the-replay-have-received-their-prices), the first qualifying buyers' prices replaced the simulated ones. These two signals then moved from −$1.64 to **+$0.34**. Someone did buy both sides at prices that kept the gain. Those records show only completed purchases, so they cannot reveal how many attempts failed, and taking a buyer's place in line assumes knowledge of which orders succeeded.

The final score of this game played no part in the simulated choices. Grading came afterward, and neither position paid twice.

## Check a decision by hand

Each signal can be traced through [four small files](orders/README.md). Run `python3 -m investigation.nba` from the repository root to replay all 22, or add `--signal S16` to trace one.

1. Find the signal in [signals.csv](orders/signals.csv). The opening side is the one with the lower limit.
2. Find its rows in [attempts.csv](orders/attempts.csv). An order fills when `book` is `valid`, `ask` is at or below `limit` and `depth` equals the full quantity.
3. For each cover attempt, list the [offers.csv](orders/offers.csv) rows at the same `decision_ms`. The submitted contract should be the cheapest, with ties going to the lower key.
4. Price each filled order at its submitted limit `p` as `p + rate × p × (1 − p)` per share.
5. Subtract both costs and the reserve of half a cent per share from the guaranteed $1 per share. Compare with [results.csv](orders/results.csv).

The total-points signal on November 27 works out as follows at a fee rate of 0.05.

| Line item | Per share | 7 shares |
| --- | ---: | ---: |
| Opening at 15.3¢ plus fee 0.05 × 0.153 × 0.847 | $0.15947955 | $1.11635685 |
| Cover at 92.9¢ plus fee 0.05 × 0.929 × 0.071 | $0.93229795 | $6.52608565 |
| Spent | | $7.64244250 |
| Guaranteed payout | | $7.00000000 |
| Reserve of 0.005 × 7 | | $0.03500000 |
| **Net** | | **−$0.67744250** |

Had the first cover filled at 80.9¢, it would have cost 7 × (0.809 + 0.05 × 0.809 × 0.191) = $5.71708165, leaving +$0.13156150.

The margin signal follows the same steps. The opening costs 5 × (0.31 + 0.05 × 0.31 × 0.69) = $1.603475 and the cover 5 × (0.86 + 0.05 × 0.86 × 0.14) = $4.3301. The net is 5 − 5.933575 − 0.025 = **−$0.958575**. The two signals together give −$1.6360175, the November 27 value in [nba_dates.csv](ledger/nba_dates.csv).

## Why the slowest setting won

*This case was also examined after the results were known.*

Utah–Golden State on December 1 contributed **+$7.19** at 100 ms each way. The rest lost $1.78. The original pair was worth only 8.6 cents across all 15 shares.

| Arrival after discovery | Simulated outcome |
| --- | --- |
| 100 ms | The opening order for over 218½ fills at 7 cents. |
| 300 ms | The under 220½ offer chosen at 200 ms no longer covers 15 shares at 90.9 cents. |
| 525 ms | The substitute under 218½, chosen at 425 ms, fills at the 43-cent limit. |

At those limits the position cost 15 × (0.07 + 0.05 × 0.07 × 0.93) plus 15 × (0.43 + 0.05 × 0.43 × 0.57), or $7.73265. It is guaranteed $15, so the net after the $0.075 reserve is +$7.19235.

The gain depended on a favorable price move **while exposed** for 425 ms. The cover became cheaper by switching lines. The public play log records the total moving from 217 to 219 points near the time of discovery. The study did not align that log with the exchange clocks to the millisecond, so it cannot place the basket before or after either simulated purchase. The simulation chose contracts from prices alone. In the following 1,005 ms, the only verified initiating buy in the replacement contract was 5.25 shares at 72 cents. The record gives no direct confirmation of the simulated price and size.

The 100 ms result is fragile for four reasons.

- Only 5 of 22 signals opened at that delay.
- Removing this one game, or its date, leaves −$1.78.
- Refusing the worst single purchase for 50 ms also gives −$1.78. Losing all cover on one opening gives −$2.96.
- Every faster setting from 0 to 25 ms lost money. The profit appears only where the fewest orders open.

[Attempts at each delay](ledger/retries.csv) · [Orders and delays](ledger/basketball.csv)

## Other ways to buy

- **Send both requests at once.** On the original 35 first signals this earned +$4.47 at 5 ms each way, −$1.00 at 15 ms and −$15.22 at 25 ms. Refuse one otherwise successful request and block its contract for 50 ms. In the worst case +$4.47 became **−$18.47**. [Timing and refusal results](ledger/simultaneous.csv)
- **Use all visible size.** At discovery, matched depth suggested +$82.88. Only one pair kept both prices and enough shares through 255 ms. Selecting that quantity requires hindsight. Committing to the size visible at discovery instead gave −$106.62 at 5 ms. A 100-share cap gave +$19.97 at 5 ms and −$132.32 at 15 ms. [Depth bounds](ledger/capacity.csv) · [Size at entry](ledger/nba_size.csv)
- **Allow partial purchases or use several price levels.** The best of 42 combinations earned +$53.10 at 5 ms. One adverse refusal took that to −$91.68. All 42 lost with that stress and all lost at 25 ms. [All depth variations](ledger/depth.csv)
- **Post a bid and wait.** At 100 ms, 15,124 simulated five-share bids gave three possible direct matches worth +$0.28 after cover. Allowing trades on the opposite contract as evidence of matching added one exposure and took the total to −$0.25. Queue priority is unknown. [Standing orders](ledger/standing_orders.csv)

The best evidence for buying both sides comes from [people who actually did it](receipts.md). In the repeat games, 10 of the 22 signals had a buyer of both sides within the timing window, and 8 of those 10 had a positive minimum after fees. That evidence has a different limitation. We can see their purchases, but we cannot count the requests that failed.

## What the replay can and cannot establish

- **Simulation only.** Every order here was simulated offline on archived recordings. No order was placed, and no order or brokerage log exists for these games.
- **What a reader can check.** The [decision files](orders/README.md) support every cost, fee, reserve, timing step, fill outcome and cover choice, plus grading at the final scores.
- **What a reader cannot check.** Quote filtering happened upstream, so the files cannot show that an absent offer was truly absent. The venue books come from recordings that are not included.
- **Fill assumptions.** Each order is all or nothing at one price, with no queue position, competing buyers or venue hold. Real fills could be better or worse.
- **Choices made after earlier results.** The 5 ms delay and eight attempts were set after the original timing curve was seen. The reserved games were fixed before their prices were examined.
- **Small sample.** The repeat test has 22 signals in 13 games on 10 dates.
- **Commercial use.** The decision extracts derive from recordings licensed for non-commercial use under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The study assumes no commercial rights. A live system would need its own data rights and market access, which this study did not examine. [Attribution and changes](orders/README.md#source-license-and-changes) · [All sources](sources.md#exchange-books-and-prices)

---

[Next · Completed purchases](receipts.md) · [Back to the investigation](README.md)
