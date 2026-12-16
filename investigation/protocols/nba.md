# Basketball timing, size and replication

[All designs](README.md) · [Read the results](../basketball.md) · [Main study](../../README.md)

These are historical research plans. They describe proposed simulations and the evidence known at that stage.

- [24. Late-game basketball counterexample](nba.md#24-late-game-basketball-counterexample)
- [25. Second basketball sample](nba.md#25-second-basketball-sample)
- [26. Can waiting beat speed in basketball?](nba.md#26-can-waiting-beat-speed-in-basketball)
- [27. Offering one basketball price](nba.md#27-offering-one-basketball-price)
- [29. A fresh test of the five-millisecond result](nba.md#29-a-fresh-test-of-the-five-millisecond-result)
- [32. A final independent test of the combined filters](nba.md#32-a-final-independent-test-of-the-combined-filters)
- [33. Where did the price difference come from?](nba.md#33-where-did-the-price-difference-come-from)
- [39. Could incomplete orders and deeper prices rescue the economics?](nba.md#39-could-incomplete-orders-and-deeper-prices-rescue-the-economics)
- [40. Can a different contract limit the loss?](nba.md#40-can-a-different-contract-limit-the-loss)
- [42. Does limiting the study to one alert per game hide a business?](nba.md#42-does-limiting-the-study-to-one-alert-per-game-hide-a-business)
- [43. Did the hourly sample miss the busiest part of the game?](nba.md#43-did-the-hourly-sample-miss-the-busiest-part-of-the-game)
- [45. A reserved sample for conditional purchases](nba.md#45-a-reserved-sample-for-conditional-purchases)

---

## 24. Late-game basketball counterexample

The soccer, retail, exchange and first-signal backup results are known. A specific alternative comes from [Arbitrage Analysis in Polymarket NBA Markets, Appendix B](https://arxiv.org/pdf/2605.00864). Its February to March 2026 study assumes no trading fee and compares winner prices with handicaps late in play. The international exchange later changed the delay rule. Test the same economic idea with later archival quotes, measured size and market terms. This is a targeted challenge to the project decision, independent of the initial soccer matches. It is not a replication of the paper's date range or sample.

1. Use the first four Wednesdays of the 2026–27 NBA regular season, October 21 and 28 and November 4 and 11. Take one late-game hour from 9 to 10 p.m. Eastern on each night, allowing for daylight saving time. Use all identifiably matching NBA games scheduled to start from 6 through 9 p.m. Eastern. Choose no game on outcome, price, depth or duration. If a recording or identity is unavailable, show the missing coverage. Do not look for a more favorable replacement day.
2. Match winners and half-point handicaps with identical full-game settlement including overtime. A winning team beats a zero margin. Buying it to win and buying its opponent with a positive handicap pays at least once. Also test better-number covers among all full-game handicap pairs and among full-game over/under pairs. Use every available qualifying combination in either direction, including all legs from the same event, separately by family. No payout credit for both winning when computing the guaranteed gain. Explicitly exclude clocks at or after game end where a trustworthy timestamp exists. Separate unknown end times and quote-only analysis. Use final scores only after freezing selections.
3. Test the first gap per game per family after posted fees and separately with no fees. Show the latter as a favorable historical comparison. Use actual receipt timestamps, two-sided uncrossed prices at most five seconds old, at least five shares per leg, and separately more than $10 of visible value on both legs. Count distinct starts and games. Keep an additional half-cent per payout stress. Use an alternative with the better price required to stay for half a second. Never choose a more favorable later price using hindsight.
4. Simulate five shares at fixed limits. Use each contract's delay including a zero-wait sensitivity, plus 100 ms each way and a sensitivity at zero extra time. Permit a single independent repair at the next observed limit at acknowledgment of a partial, subject to the same release clock and size. Report exposed positions even where the final score made money. A match with guaranteed coverage pays at least $5. Count any upside from a middle separately. Compare favorable execution prices to paid limits. No assumption of real fills, legal access, credit, or repeatable order size.

Apply the [original economic decision](scope.md#15-what-would-make-this-worth-building). No orders or private services. Visible prices, passive trade matches and venue settings remain simulation inputs.

---

## 25. Second basketball sample

The first game of the [initial sample](nba.md#24-late-game-basketball-counterexample) has been processed. Its first gap for any pair would have completed at zero extra delay. A retry at 25 or 100 ms each way cost more than the covered payout. We know the initial panel has 37 games with zero listed delay and that the fee changes between October and November. This follow-up is set before processing the rest of those games or looking up the individual later schedules, contract terms or prices. The archive index was checked for coverage.

Continue through the next four Wednesdays, November 18 and 25 and December 2 and 9, 2026. Keep the 9–10 p.m. Eastern window, the 6–9 p.m. scheduled start filter and the first sample's discovery, pairing, size and order timing rules. Report games missed, even if a date has little coverage. No substituting a date. Value using each recorded fee and hold where identifiable. Also evaluate zero additional time and an assumed one-second hold. Flag any change in conditions.

Use the earliest decision per game from any eligible pair, resolving ties by the two token indices. Also keep first winner/handicap, handicap/handicap and total/total entries in separate comparisons. Retain the 100 ms each-way case with a single retry and five shares as the primary result. Check 0 through 500 ms, at least $1 per side, displayed value strictly over $10 each, 25 and 100 shares, half a second of continuous eligibility, a half-cent margin buffer, free trading and a common fee coefficient of 0.05. Show the covered amount without credit for both winning, any bonus for both, the result of incomplete positions, and the worst settlement after an extra half-cent per dollar covered. Remove the strongest date. These are additional tests of the [decision standard](scope.md#15-what-would-make-this-worth-building). No presumption of fills, queue priority, synchronized venue clocks or eligibility.

---

## 26. Can waiting beat speed in basketball?

The first 37 games have been inspected. With a 500 ms confirmation and 100 ms each way, 14 of 15 first pairs stayed at the original limits. All 15 were completed after a retry. The guaranteed part earned about $0.45, only $0.08 after the half-cent stress. Twelve first entries had a side worth under $1. The later calendar and fees are known and the archive files are downloaded. The later replay has not been scored. This is a refinement using earlier outcomes. Evaluate later games separately without changing the [earlier specification](nba.md#25-second-basketball-sample).

Try four alternatives. Require a positive margin continuously **above half a cent per dollar of payout after the posted fee** for 500 ms. Also require enough displayed volume to buy the same number of contracts on each side and spend at least $1 on each at the two displayed limits. Count the time only while these conditions hold. Try a fixed 5, fixed 25, fixed 100 and the smallest feasible integer size from 5 through 100 inclusive. For the adaptive rule let the size change as the quotes change until the end of the wait. Use the size required then. The $1 and 100-share cutoffs are sensitivities. They do not certify order constraints. No later discretionary selection.

Take one entry per game per rule. Check 0, 25 and 100 ms each way. Treat 100 as primary. Allow a single repair at the next limit and separately restrict the repair to orders also worth at least $1. Track costs, the result without any score upside, the stress, and the same result without the best day. Show first and later games even for a rule with no matches. Ask whether larger volume or patience changes the decision.

---

## 27. Offering one basketball price

We know the earlier soccer maker result and the first 37 basketball games' preliminary taker figures. The full taker run has started. We have not examined the later 25 games' signals, the basketball trade evidence or the maker results. This is a separate, exploratory test of a way to avoid paying two spreads. Keep the same 62 games, half-point and winner contracts, rules and recording windows. Report both panels and the fee-paying period. Distinguish paid trades from possible execution of a hypothetical order.

On each whole second use the latest receipt of the two relevant contracts. Consider every qualifying pair in both orientations. Bid one cent above a cent-grid best bid, strictly below the ask. The other contract must offer size to cover. Use the fee on that second side. Require a potential margin above half a cent through five cents per dollar of payout. Select the highest margin, breaking ties by the two token indices. Try five shares, and separately 25 with visible size and at least $1 at both quoted limits. Wait at least ten seconds between decisions in one game. Only one order may be active in that game. Use a five-second maximum life from the decision. Cancel earlier if the hedge loses its margin, its size or its freshness. Allow for the delay in canceling an order.

Use 100 ms one way for submitting, canceling, hearing about a trade and sending a hedge. Also check 25 ms. No extra hold. Only use a potential passive match where a sell report is strictly through the bid during the active window. Compare with allowing complementary buys. Take the first such print, up to its recorded quantity. Count partial quantities and assume a sub-five-share residual is exposed. Report sensitivity to requiring a full print. A trade report may lag or aggregate trades, fail to show who traded or have no bearing on our actual place in line. No price touch qualifies by itself.

On notification try to buy the other side at the price currently known, even if this locks in a loss. Require the price and quantity to hold until receipt by the venue. Separate the covered result without any score upside, the amount exposed, the worst result including the half-cent cost error, the effect of taking away the best date, and scoring the purchases using the final results. Use no fill inference for an order without a qualifying print. This test cannot establish acceptance, impact, timing or legal access.

---

## 29. A fresh test of the five-millisecond result

On the seven basketball hours the published first-pair rule, at five shares and five milliseconds each way, made $1.27 across 37 signals after charging an extra half cent per dollar of payout and writing off all unmatched holdings. This result needed more than one retry. At the assumed 100 ms the strategy lost. The 5 ms choice and eight attempts were made after seeing the timing curve. The patient, minimum-value sizing test gave four signals in the first 37 games and none in the next 25. Both could be sample accidents.

Before checking any later basketball replay prices, fix a new panel. Use every date December 3–13 Eastern other than December 9, the previously checked empty Wednesday. Reuse 9–10 p.m. Eastern, all NBA games starting from 6–9 p.m., and intersect with observed play. The archive index covers this period. The independent sportsbook price study overlaps the dates and may share games, but uses a different venue, different prices and pregame only. Report missing games, dates or hours with no replacements.

1. Follow the [original rules](nba.md#25-second-basketball-sample) for finding the first cross-line pair in each game. Use the recorded fees, first eligible timestamp for any family, same size of five, zero venue hold only when the catalog shows it, and five milliseconds additional time each way. Allow eight repairs of a missing leg. Try immediately on receipt of the two initial acknowledgments, then 25 ms after each subsequent response, or 25 ms after an unavailable quote. Use fresh limits at those times even at a loss.
2. Report the floor at the contributed limits, with any open stake entirely lost and no extra credit if both win. Apply the same half-cent cost stress. Remove the best day. Show the result if actual final scores are used after all decisions and an optimistic version crediting price improvement. Keep these separate. No observed fill claims.
3. Compare zero, 1, 5, 10, 15, 25, 50 and 100 ms, one, three or eight repair attempts, and a five-millisecond spread around selected targets. Check whether delaying until the gap lasts 500 ms changes the result. Also require $1 minimum at entry and on any repair with five shares. Test 25 and 100 shares, and revisit the [variable-size, buffered, 500 ms rule](nba.md#26-can-waiting-beat-speed-in-basketball) unchanged. Report the number of small orders on the original rule. Do not use a choice made on these new games as a replication result.
4. Test the original basketball games the same way. Evaluate the source timestamps separately from the observation clock. Check for unlikely recent refreshes, zero or limited size, clock dependence, concentration and actual price changes. If a profitable exception persists, inspect the individual cases and the dependence on a single failed hedge. The [decision standard](scope.md#15-what-would-make-this-worth-building) still applies.

---

## 32. A final independent test of the combined filters

The [five-millisecond test](nba.md#29-a-fresh-test-of-the-five-millisecond-result) lost $0.09 after stress on the fresh games. Requiring both a positive margin after the half-cent allowance and $1 per ticket simultaneously was exploratory. With immediate decisions and an adaptive integer size between 5 and 100 shares, the original hours showed $3.57 and the next hours $0.55 at five milliseconds each way, already negative together at 15 ms. The same rule at a fixed five shares also looked positive at five milliseconds. One refusal could erase the new sample's gain.

Before looking at any quotes from a third group of games, keep these two rules. Use November 26 through December 1, 2026 Eastern, the gap between the two most recent active Wednesdays. The dates and scheduled teams are known from checking public schedules for the sportsbook study. November 26 has no NBA games. There are 29 scheduled from 6–9 p.m. inclusive over the other five days. No replacements. Follow the same source, clock, line selection, play window, pregame exclusions, eligibility, fees and late-game hour as in the earlier tests.

* Primary test uses the smallest whole number of shares that clears both $1 minimums, between five and 100, with displayed size on both sides. Require a half-cent margin per dollar after stated fees. Enter at the first eligible pair per game on the receipt clock, no waiting. Use the original retry rule with up to eight attempts and a minimum $1 order including on repairs. Score the floor at submitted limits at five milliseconds each way, charging the same half-cent allowance when exposed to either side. Do not add bonus payouts or actual game winnings to this floor. Compare a fixed five shares with the same constraints.
* Compare delay, latency variation, one failed order and the other sizes from the exploratory run. Retain the pre-existing 25 ms and 100 ms checks. Report unsupported games and any selection changes. Check independent prices and trade messages where available. A positive result would be evidence of prices under this timing model only. No operational or commercial conclusions from the prices alone.

---

## 33. Where did the price difference come from?

The six-week sequential test, checks against ESPN, reversed order and cost scenarios are known. On the 103 original choices the difference to the next first-side price was a median $3.74 at the planned payout. No first price improved on the next scan. There were 33 worse first prices, four missing and 66 unchanged. A reviewer proposed checking whether one book is an outlier before inferring that all visible prices are comparable. No comparison of normalized team probabilities has yet been run.

Before doing it, define an outlier as a price at least **two percentage points** away from the median of other operators on that exact game and line. Use absolute differences for the rule. Show the direction too. Normalize each book's two implied probabilities by their sum to remove a proportional margin. Require at least two other labels reporting the market. This is a chosen comparison, with no assumption that the median is true or that multiple labels provide independent opinions. Also show one, three and five percentage points as sensitivities.

Use the same selected games, operators and direction through each check. No re-entry or change to the original rule. At confirmation and at the delayed purchase, classify the named first and opposite offers separately. Attribute gains after the half-cent stress to neither outlying, first only, opposite only or both, and retain unknowns. Use the schedule-checked games, with a separate panel for the more demanding spare rule. On subsequent observations, compare the first operator's movement with that of common peers. Require two peers besides that operator at both endpoints. Show missing observations, a 5-minute and a roughly 30-minute comparison, including when the market disappears or the scheduled start intervenes. This can diagnose disagreement and convergence. It cannot identify a bad price, who would have accepted it or how likely a void is.

---

## 39. Could incomplete orders and deeper prices rescue the economics?

In the same 35 known cases, choosing all the displayed whole shares up to 100 at the original trigger produced a simulated $19.97 after the allowance at 5 ms each way and −$132.32 at 15 ms. Removing the cap gave −$106.62 at 5 ms. The original rule required a complete execution at one displayed price, even for a repair. That can exaggerate losses. Test the following alternatives on the same observations with no new strategy selection.

- Keep initial limits and the same minimum quantity, maximum available up to 100, and uncapped apparent size. Test 0, 5, 10, 15, 25, 50 and 100 ms one way. Reconstruct multiple levels on both clocks from the last snapshot and subsequent updates. Check the best price and quantity against the normalized data. Use the board's current best only when trusted. Use deeper prices either as carried from observed updates and snapshots, or only if the deeper level was updated within the past 5 seconds. An extra sensitivity also applies this recency condition to the best price. Missing updates and stale orders remain possible.
- In the optimistic version use all valid levels up through the submitted limit. Give full credit for improvements and charge fees by price. Allow a partial purchase down to the reported quantity or require the full amount. If unequal after the first response, try to buy just the difference on the short side. At each attempt use either the best visible offer as the limit or walk the receipt-time book to price the required amount. If unwilling to accept partial purchases, require sufficient depth there. Require $1 order value at limit on each submission. Treat partial fills as accepted even below this minimum. Repair up to eight times under the [existing schedule](nba.md#29-a-fresh-test-of-the-five-millisecond-result). Do not reuse already consumed volume on a price level, even after an update. Never add subsequent receipts to an earlier decision.
- Deduct the full spend, allow only the smaller payout, charge another half cent per share of the larger purchase, and model the harm of one forced rejection blocking that contract for 50 ms. Report both sides of the evidence, including concentration and sensitivity to one cent. Count residual exposure as capable of losing in full. No assumed probability of rejection. This still assumes no competitors and that activity would leave all other prices and sizes unchanged. These are exploratory simulations. No orders or tests of a live service.

---

## 40. Can a different contract limit the loss?

The multi-price and partial-fill replays of the 35 alerts have been examined. None of their 42 pooled alternatives retains a positive floor after its single worst refusal with a 50 ms pause in that contract. All lose at 25 ms each way. They try to fill only the same missing contract. A different purchase might cover the held leg at a lower cost, especially the other outcome of the same binary market.

Keep the original 35 decisions, limits, game clocks, fees, minimum order value, and eight retries. At the smaller minimum quantity and also the most supported whole shares up to 100, test zero to 100 ms as before. Require the full quantity at the current best price. Use the following variants.

1. Price the missing contract only. This must replicate the old result.
2. Also permit the exact opposite of the side we hold. This acts like unwinding the risk without assuming an immediate resale of a recent purchase.
3. Consider all opposite directions on this game and scoring axis that would cover every non-tied game under normal grading. Use the cheapest offer meeting the same freshness, size and minimum order conditions on the receipt clock. Break ties by fixed token order. Grade on the market clock at arrival. Try the next decision under the same rule. Separately skip a missed token for 50 ms after learning of a miss.

Evaluate the submitted limits and improved prices separately. Refuse each successful simulated purchase in turn and withdraw that binary market for 50 or 250 ms. This does not assume correlated interruptions elsewhere. Recheck at the additional one-cent cost, remove the best game and date, and report the best exceptions. No probability of a failure or delay is assumed. There is no new sample here and the [original funding standard](scope.md#15-what-would-make-this-worth-building) remains in force.

---

## 42. Does limiting the study to one alert per game hide a business?

The main 35 decisions, their timing, additional depth, fallback contracts, and the [earlier repeated test](nba.md#25-second-basketball-sample) are known. New questions are whether the buffered, minimum-value rule can scale and whether lower costs would change the practical decision. We have read the [international taker program](https://docs.polymarket.com/programs/taker-rebates) and [maker program](https://docs.polymarket.com/programs/maker-rebates), without any account-level data. These comparisons are deliberately favorable to a commercial case. This is not a new holdout.

1. Use all 115 games from the three basketball panels. Compare the historical fees, a uniform coefficient of 0.05, a 60% fee rebate on historically charged trades, and free transactions. A rebate or waiver changes which pairs qualify. Repeat the signal search in each scenario. Count every first instant of each uninterrupted qualifying run, including short-lived ones, using the same price, size, $1 minimum, 5–100 shares, half-cent allowance, and tie-breaking rules. Compare the first per game, 30 seconds between successive decisions, no reuse of either initial market as well as 30 seconds, and a two-second interval that still exceeds the simulated full attempt window. Take a later run only at its own start. Do not take a run already in progress after the wait. Repeated use of liquidity might overstate capacity. Check the role of limited reuse and fresh updates.
2. Keep the first alert's original sizing and separately allow up to 100 supported shares on each attempt. Use 0, 5, 10, 15, 25 and 100 ms in both directions and the earlier eight repairs. Compare the original hedge and all equivalent substitutes on the same axis, with no waiting after a miss other than the stated schedule. Check the floor at limits, one-cent allowance, favorable execution price, failed leg with 50 ms and 250 ms lock, exclusion of the strongest day and game. Use one loss per failed leg, never impute a failure probability. Track weighted volume. A choice of later quotes cannot change an earlier decision.
3. A first tier requires 200,000 of 30-day weighted volume under current standard terms. Upper-bound feasibility for these attempted trades with no bonuses using the most favorable price weight of one quarter per fee-bearing share. Show even the top rebate as a scenario, regardless of qualification. Treat the current schedule as hypothetical on historical dates. Rounding, promotions, eligibility and activity not in the records are unknown.
4. Freeze the real purchase groups, the five early repeat buyers and the early full-game participants. For the observed historical fills, also test subtracting up to 60% of recorded taker fees and crediting passive participants up to a modeled 15% of the corresponding fee on their fills. Evaluate whether that changes the strongest case or broad conclusion. Never infer earned rebates from these data.

No accounts, wagers or live activity. Use the [same decision rule](scope.md#15-what-would-make-this-worth-building). The selected combinations overlap.

---

## 43. Did the hourly sample miss the busiest part of the game?

[Arbitrage Analysis in Polymarket NBA Markets](https://arxiv.org/abs/2605.00864) reports that opportunities concentrate late. The 9–10 p.m. window intersects the ends of 44 of our 115 games. We know the earlier price and participant results. Whole-game fills are already available for 108 games, but they have not been separated by game clock. This is an exploratory sensitivity on the sampling design.

- Mark the first recorded fourth-quarter play showing at most five minutes left and retain overtime. Also use two minutes. Use the play's wall-clock timestamp. Flag clock problems. The end-of-game study is retrospective. Never use a final result or the amount of remaining real time to trigger a purchase.
- Inside the original 22 windows, rerun the buffered, minimum-sized and 100-share cap triggers starting only in those periods. Keep the original ages, travel times, allowance, fees, substitute hedge and one failed purchase comparison. Separately count the original fixed first signals occurring late. Report observed late minutes and covered endings so the sampling limitation is visible.
- For all available active purchases from start to end in 108 games, measure the contribution of pairs outside the sampled hour or after the five-minute mark. Use exact block times only, without pretending they measure fractions of a second. Use the same fractional matching with actual fees, separately for purchases at distinct thresholds. Compare same recorded second, within two seconds and up to 30 seconds. Include checks moving the interval endpoints 30 seconds in either direction. A maximum over completed purchases with perfect hindsight ignores other exposure. It is not an upper bound on potential orders or an estimate of earnings.
- Check how much timing is lost by using blocks. Compare observed differences in reports versus block times for the same transactions in the sampled hours. Calls about millisecond delays continue to use publications, never block times.

This is a test of a specific objection, with the [same funding standard](scope.md#15-what-would-make-this-worth-building).

---

## 45. A reserved sample for conditional purchases

The [conditional entry comparison](scores.md#44-do-combinations-or-conditional-entry-change-the-decision) found a serious exception. In 87 historical decisions, taking the cheaper side first at five milliseconds and allowing any substitute gave $6.97 including the half-cent allowance. It survived a single uncovered opening. Two October dates supplied $5.15. In the other 42 opportunities no variant at five milliseconds survived a complete hedge failure. We now want a decision on the exception, without changing the rule to capture the next games.

### Sample fixed before inspecting prices

Use dates with independently saved schedules and no overlap with the 115 basketball games. The recording index and file layout are known. Some schedules, scores and retail prices were used previously. Exchange prices and transaction-level results for these new games have not been screened.

- Eastern panel, 9 to 10 p.m. Eastern. Use all November Mondays before the earlier study's November 26 cutoff and the first three dates of the new dedicated basketball archive before the Wednesday study. November 2, 9, 16, 22, 23, 24. Same scheduled starts from 6 through 9 p.m., 43 games. Use older combined sports partitions where necessary.
- Later starts, midnight to 1 a.m. Eastern on the following calendar date. Use every night November 22 to December 13 inclusive with a scheduled start after 9 p.m. through midnight, 23 games. These are separate games. Use dedicated basketball partitions. No requirement to be played in a particular city. No selection by team, overtime or score.
- Report all losses to timing, recording and grading. No substitution for a missing recording. Apply exactly the earlier five-second quote quality, mirror reconstruction, fee, delay, play-window, line and sizing criteria. Check timestamps, expected record counts and final grades independently. Use the closed catalog as a proxy for the game settings. Report hours and dates even if no signal qualifies.

### Primary and challenge tests

Select the first qualifying starts two seconds apart, with the $1 per order, 5–100 minimum adaptive quantity and half-cent rule. Buy the cheaper side first. Wait for acknowledgment. Consider any compatible hedge at the current limit for up to eight attempts. Assume no venue hold when the catalog permits, and 5 ms each way. Charge the extra half cent and value uncovered stakes at zero payout. Require positive results after the extra half cent, a full cent instead, excluding best game and date separately, one worst 50 ms rejection and one entire loss of a hedge after opening. Show the two panels separately and pooled. Check the role of repeated use of a game, price improvements, failure to purchase, and additional latency at 0, 10, 15, 25 and 100 ms. Compare the same triggers to simultaneous orders. A date block analysis counts quiet days too. A success here would establish a robust **price replay** in a specific timing scenario. It cannot establish availability of unobserved orders.

No new tuning on the reserved games. Keep the [funding standard](scope.md#15-what-would-make-this-worth-building). This is a local test of public historical data.

---

[All designs](README.md) · [Read the results](../basketball.md) · [Main study](../../README.md)
