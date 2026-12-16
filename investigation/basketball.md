# What a second attempt costs

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

A seller offers a contract paying $1 if a team wins. Another offers a contract paying $1 if the other team wins or loses by fewer than four points. With common overtime and settlement rules, **at least one pays**. Sometimes both do. The test gives credit for just one payout.

The opening price is only half the decision. After buying one side, would you pay a worse price to make sure you were covered? In **62 separate NBA games**, that decision cost more than the original opportunities were worth.

![Of 22 signals, three never opened, twelve were covered on the first try for a $1.11 gain and seven cost $3.15 after retries.](figures/retries.svg)

## How the rule earned a second test

The original recordings cover **115 games**, 96.89 game-hours and 7,282 lines in three groups of 62, 29 and 24 active games. The first group used Wednesday evenings. Two further groups changed dates. The groups were analyzed out of calendar order. The rule evolved as the results came in.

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

1. Require two-sided, unambiguous quotes no more than five seconds old. Choose the smallest whole quantity from 5 to 100 shares with at least $1 of displayed value on each side and enough size at both prices.
2. Charge the submitted price limit `p` plus `rate × p × (1 − p)` per share. The recorded rate was zero on two dates and 0.05 elsewhere. Deduct a further half cent per dollar of intended payout once when any leg is bought. The minimums and reserve are assumptions.
3. Send the cheaper order in the simulation. After its acknowledgment, find the cheapest currently visible contract covering it. This can be the exact opposite contract or a substitute. Buy even if it locks in a loss.
4. Allow eight cover attempts. After each failed response wait another 25 ms before deciding again. At 5 ms each way, the first purchase can arrive at 5 ms, its acknowledgment at 10 ms, the first cover at 15 ms and a second at 50 ms. A still-exposed opening gets zero payout.

The simulated purchase requires sufficient size at or below the limit when it arrives. It assumes no added venue hold in these games. There is no personal order log, queue guarantee or observation of rejections.

[Both clocks](ledger/lifetimes.csv) · [Run a synthetic order sequence](sequence.py) · [Tests of the order logic](../tests/test_sequence.py)

## The repeat test

The design fixed the rule before examining the new exchange prices. Of 66 scheduled games, 62 were still active in the recording windows, for **44.87 game-hours and 4,082 lines**. Some dates, the recording system and exchange were shared with earlier work. Some schedules, scores and retail prices were already known. This was a historical test on different games.

Of 22 signals in 13 games, three never opened. **All 19 openings were covered** at 5 ms each way. Five of the seven recoveries used a different contract. Six of the seven recoveries cost more than one payout before the reserve and all seven did after it.

| Cover attempt that worked | Positions | Minimum net |
| --- | ---: | ---: |
| First | 12 | +$1.112613 |
| Second | 6 | −$2.954366 |
| Third | 1 | −$0.192175 |
| **Total** | **19** | **−$2.033928** |

**Could two payouts have changed this?** A separate check replayed the actual choices of contract made by the simulation, including substitutes. Fifteen of the 19 covered positions could have paid twice at some score. **None did at the recorded scores.** Constraining all positions in each game to one common score also left the minimum unchanged. The lowest possible payout was $133, the highest $232 and the payout at the recorded scores was $133. This follow-up uses scores only after fixing the simulated purchases. [All six timing checks](ledger/nba_scores.csv)

The model spent $134.37. Removing the reserve entirely left **−$1.37**. Crediting every price improvement while keeping the reserve left **−$1.41**. Taking only the first signal per game left **−$0.63**. Excluding all four games flagged in the source checks removed no decisions.

| Extra time each way | Cheaper first, openings | Cheaper first, net | Both orders together, net |
| --- | ---: | ---: | ---: |
| 0 ms | 20 | −$0.20 | −$1.99 |
| **5 ms** | **19** | **−$2.03** | **−$2.99** |
| 10 ms | 18 | −$5.27 | −$3.35 |
| 15 ms | 15 | −$3.63 | −$4.04 |
| 25 ms | 11 | −$4.32 | −$6.98 |
| 100 ms | 5 | **+$5.41** | −$7.34 |

**Could this just be a bad stretch?** Yes. Of 25 planned dates, six gained, four lost and 15 had no signal. Eight of those 15 had no eligible game. Resampling entire dates with replacement 10,000 times gave a central 95% range of **−$6.26 to +$1.08**. Of those resamples, 1,383 were positive. Restricting to the 17 dates with games gave −$6.14 to +$1.09. These ranges describe sensitivity to the recorded dates. They cannot establish the probability of future profit.

[Recording windows](ledger/windows.csv) · [Attempts](ledger/retries.csv) · [Orders and delays](ledger/basketball.csv) · [All dates](ledger/nba_dates.csv) · [Resampling](resample.py) · [Results](ledger/resampling.csv)

## Why the slowest setting won

Utah–Golden State on December 1 contributed **+$7.19** at 100 ms each way. The rest lost $1.78. The original pair was worth only 8.6 cents across all 15 shares.

| After discovery | Simulated action |
| --- | --- |
| 100 ms | Buy over 218½ at 7 cents. |
| 300 ms | The under 220½ offer at 90.9 cents no longer covers 15 shares. |
| 525 ms | Switch to under 218½ at a 43-cent limit. |

The play record jumps from 217 total points to 219 near discovery. The gain depended on a favorable move **while exposed**. In the following 1,005 ms, the only verified initiating buy in the replacement contract was 5.25 shares at 72 cents. The record gives no direct confirmation of the simulated price and size.

## Other ways to buy

- **Send both requests at once.** On the original 35 first signals this earned +$4.47 at 5 ms each way, −$1.00 at 15 ms and −$15.22 at 25 ms. Refuse one otherwise successful request and block its contract for 50 ms. In the worst case +$4.47 became **−$18.47**. [Timing and refusal results](ledger/simultaneous.csv)
- **Use all visible size.** At discovery, matched depth suggested +$82.88. Only one pair kept both prices and enough shares through 255 ms. Selecting that quantity requires hindsight. Committing to the size visible at discovery instead gave −$106.62 at 5 ms. A 100-share cap gave +$19.97 at 5 ms and −$132.32 at 15 ms. [Depth bounds](ledger/capacity.csv) · [Size at entry](ledger/nba_size.csv)
- **Allow partial purchases or use several price levels.** The best of 42 combinations earned +$53.10 at 5 ms. One adverse refusal took that to −$91.68. All 42 lost with that stress and all lost at 25 ms. [All depth variations](ledger/depth.csv)
- **Post a bid and wait.** At 100 ms, 15,124 simulated five-share bids gave three possible direct matches worth +$0.28 after cover. Allowing trades on the opposite contract as evidence of matching added one exposure and took the total to −$0.25. Queue priority is unknown. [Standing orders](ledger/standing_orders.csv)

The best evidence for buying both sides comes from [people who actually did it](receipts.md). That evidence has a different limitation. We can see their purchases, but we cannot count the requests that failed.

---

[Next · Completed purchases](receipts.md) · [Back to the investigation](README.md)
