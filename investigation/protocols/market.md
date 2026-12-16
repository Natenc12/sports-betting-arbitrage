# Game markets, lineups and controls

[All designs](README.md) · [Read the results](../lineups.md) · [Main study](../../README.md)

These are historical research plans. They describe proposed simulations and the evidence known at that stage.

- [06. Two prices, then one](market.md#06-two-prices-then-one)
- [07. When does a lineup announcement help?](market.md#07-when-does-a-lineup-announcement-help)
- [08. The batting order as a signal](market.md#08-the-batting-order-as-a-signal)
- [09. Are there repeatably slow retail feeds?](market.md#09-are-there-repeatably-slow-retail-feeds)
- [10. What the shorter game file leaves out](market.md#10-what-the-shorter-game-file-leaves-out)
- [11. Return to the original NFL player question](market.md#11-return-to-the-original-nfl-player-question)
- [12. Additional tests using existing historical data](market.md#12-additional-tests-using-existing-historical-data)
- [13. Between minute marks](market.md#13-between-minute-marks)
- [14. Team totals alone](market.md#14-team-totals-alone)

---

## 06. Two prices, then one

Fixed before the new pair screen. The earlier NFL DraftKings–FanDuel comparison is known and serves as a reproduction check. This study asks whether the other price is reported again after a hypothetical first acceptance. No orders, fills, reserves or paid feeds.

### Search

- Use SmartStake's 2026 NFL and college football compact files and its uncompressed MLB mainlines. All pregame. Keep full-game half-point spreads and totals only, including alternate lines. In baseball use run lines and total runs. Both sides must represent the same threshold. Convert away baseball handicaps to the home team's sign. Football is already in home terms. Exclude inconsistent game identities and starts. Keep repeated lines on the same game together in conclusions.
- Control pair in each sport is DraftKings and FanDuel. Compare each of those books with Novig and ProphetX, and add bet365 in baseball against both books and both exchanges. No ranking by observed profit. Exclude minute-only books. For each direction take the opposite side at the other venue.
- Use only updates known by the query time. The first and last timestamps of a price run are separate sightings. A later resend cannot establish earlier freshness. Ignore a resend that reaches the next start. Treat a tied start as ambiguous. Deletion, suspension, null or a reported maximum below 100 remove a price. Missing exchange size will be flagged. A reported size is no promise of capacity. Do not infer size on a resend from the end of a run.
- Keep decimal prices 1.20 through 6 on the chosen legs. For prices a and b, the quoted gross gain per 100 of total outlay is 100 / (1/a + 1/b) − 100. Count gains above 1 through 5. Show small positives and larger gaps separately. A missing comparison is distinct from a negative one.
- Compare carrying prices forward, both chosen prices seen in 60 seconds, both seen in 5 seconds and all four prices seen in 5 seconds. Also check all four within 60 seconds. Each method finds its own first case per game, market, threshold and book direction. For four prices require a valid other side and a sum of the two inverse prices between 1 and 1.20 inclusive at each venue. Count eligibility as well as hits. The wider window and the boundaries are assumptions. Five seconds and four coherent prices is the main quality check.

### After detection

- Charge the Novig pregame taker formula as a scenario. At p = 1/odds the cost per unit of payout is p + 0.03 p (1 − p). For ProphetX model 2% of winnings on an isolated winning position. Neither is an assertion of fees on the archive date. Show no charge, main assumptions, a higher fee stress and a further half a percentage point of implied probability against the second leg. Check a one-point cost buffer after fees as well as any positive gain.
- For each recent case freeze one of the two selected prices. Re-evaluate the opposite price at 5, 15, 30 and 60 seconds in both orders. Use the latest state, observed strictly after discovery and no more than five seconds before the checkpoint. Distinguish unavailable, ambiguous, unobserved, expired, implausible and repriced outcomes. Count both unchanged messages and updates with changed prices. Compare requiring both sides to be observed again. Separately take the first new second-leg message at or after five seconds and within a minute, including adverse or withdrawn states. No searching forward for a good price. Check for interruptions between observations.
- Count overlapping opportunities once per game when describing scale. For a portfolio scenario pick the earliest detection within each group by game, breaking ties by market, line and venue names. Hold the first amount fixed at its equal-payout share of a 100-unit initial outlay, adjusting the second to preserve payout equality. Record actual additional outlay or savings, the loss if the unmatched first leg loses, and the effect of one unmatched leg. Do not assign a win probability to missing outcomes. Show the most optimistic interpretation of silence as an assumption only.
- Confirm key prices and checkpoints independently using raw records. Cross-check the existing NFL control counts. Examine settlement and repeated-print risks before making a recommendation. Numerical screens do not establish acceptance, identical settlement, simultaneous customer access or profitability.

---

## 07. When does a lineup announcement help?

This is a forecast experiment. A single choice can lose the entire amount. The data contain prices around an Underdog post. That time may be well after the first public news. Either team's players can change. A bookmaker and a collector can introduce separate delays.

### Before looking at signals

Use March and April 2026 for development. May and June are the later check. July is reserved for a further check if independent results and game identities suffice. Split by post time UTC and keep a game on one side of each boundary. Before setting this plan we inspected schemas, coverage, game IDs, book frequency, missing grades and the published research. The provider has analyzed these same months. This is a chronological check within one archive.

- Use the four common markets in the two SmartStake data releases. Match hits, total bases, RBIs and pitcher strikeouts on game, player, exact half-count and threshold. Exclude ambiguous post-to-game and player-name mappings. Treat posts for the same game as related. Exclude windows that reach the earliest recorded first pitch. Show coverage lost. Check start times and actual results independently against Retrosheet where possible. Avoid guessing on missing players or doubleheaders. A missing grade does not imply a refund.
- References are Novig, ProphetX, Sporttrade, Pinnacle, BetMGM, Bovada and PointsBet Canada. The six targets are DraftKings, FanDuel, bet365, Caesars, Fanatics and Hard Rock. Use no sibling skins and no target inside the reference set. Distinct labels do not guarantee independent traders. Evaluate each actual threshold including alternates if both sides exist. Carry the most recent state only within a window. Preserve suspensions, ambiguous timestamps and invalid states before checking eligibility.
- Center a two-minute window on each side of the public post. Repeat with a fake post 150 seconds earlier using the same pre and post lengths. Include the left boundary and exclude the right. At each end take the latest over and under for the same book in that window. Each must be 1.20–6.00 with a sum of implied probabilities from 1 through 1.20 inclusive. Estimate the chance of over by dividing its inverse price by that sum. Only compare references present at both ends.
- Primary signal requires at least two references moving at least one probability point in the same direction and a median change across all matched references of at least one point that way. Use the median post probability for a price benchmark. A rise means over, a fall means under. Count coverage, both directions and changes before the post. Compare 120 seconds with a faster 60-second reading as a sensitivity check. The control can contain genuine early information.
- At the decision time check which target books appear to offer a return above 1% against the reference probability and no more than 20%, flag larger discrepancies separately. Test the first subsequent selected-side message from 5 through 30 seconds after the decision, including withdrawals. Require both target prices observed after the decision, within five seconds of each other, for a strict recheck. Use the first such paired update within that same interval for this separate test. Count changed prices, interruptions and repeats. Do not search for a favorable later value. Compare an apparent opportunity before any recheck and a re-observed one. These are simulated entries at archive prices.
- Measure whether the *target's* probability changes in the predicted direction by minutes 10–15 after the post on the same threshold. Compare the later, target-free median price with the original offer. Also check the direction across all signals before requiring a favorable target price, to reduce selection bias from simple disagreement. Use a comparison with disagreement but no qualifying move. A later market probability is a proxy.
- For outcome tests use one selection per player-game within each rule. Take the earliest eligible decision then earliest observation, breaking ties by market, threshold, venue and side. Give each one unit. Use recorded results where game, player, stat and half-line agree. Show missing outcomes separately, bracket their impact and compare independent grades. Use date-block resampling for uncertainty, with related games or players kept together. Show both the realized return and the price after a one-unit cost per 100. No conclusion about a profit from movement alone. Avoid book rankings or choosing a winning slice from the later months.

---

## 08. The batting order as a signal

Extension after the March–April news test, before running any May–July price signal. Following two reference markets left few qualifying offers. Instead consider which direction *the news itself* suggests. The independent score check found many results assigned to the wrong date, so use Retrosheet for outcomes in both studies. Always show unmatched players separately. Retain exact odds-archive grades as a comparison only.

Retrosheet provides the starters who actually took the field. We lack the original lineup text. Assume the eventual batting order was known at the timestamp of the Underdog post for that team. This is deliberately generous. It may use information only known later, particularly after a late scratch. It tests a mechanism and cannot establish a strategy anyone could have followed.

1. Focus on over/under 0.5 hits, one common threshold whose direction is interpretable. Include exact lines even when tagged alternate. Restrict to unambiguous starters on the team posting. Use the median of the last five starts for that player and team on strictly earlier local dates. Require at least three. Ignore a game with two starts the same day as a source of history. Two or more places higher suggests over. Two or more lower suggests under. Smaller changes are the control. The median is a proxy for expectations.
2. Compare two-sided reference prices in the last two minutes before the post with the same venues 10–15 minutes later. Use the same seven reference books and six retail books as the news test. Measure how far these prices moved with the batting change. Test an equally long pre-release comparison from minutes 5–3 to the last two minutes to detect earlier movement. Keep both target and reference changes. Require both sides in each window at decimal 1.20 through 6 and a sum of inverse prices between 1 and 1.20. Measure the change in the median of within-venue changes. Never use a later price to select an entry.
3. Take each retail venue's first fresh two-sided observation from 5 through 30 seconds after the post. Require timestamps at most five seconds apart and both at least five seconds after. No price shopping after an unfavorable first paired message or a pull. Record earlier withdrawals and repeats. Across eligible venues pick the earliest observed pair, breaking ties by venue. This rule uses no predicted margin or later outcomes. Check whether all the upward and downward moves combined cover the retail markup. Compare with the inverse side of the same pair, and separately against the later median of two or more reference venues.
4. For the final check use one entry per player per game and block uncertainty by local date. Use March and April as development, May and June as a later test and July separately. Show game, date and missing counts, conditional price movements, results with a hypothetical extra unit of cost per 100, and the sensitivity to one-sided sample selection. Never pick the best month or direction in hindsight.

---

## 09. Are there repeatably slow retail feeds?

This follow-up asks about individual venues after viewing group results. Use all earlier matched players. Estimate change between pre-post prices and paired updates in the first, second and fifth minute separately. Compare the same players and clocks for different books. Look for a venue whose change in the indicated direction trails its peer early, catches up by the late window and leaves the best offered price favorable. Require an observation of both prices in each one-minute window and compare with the last two minutes before the post. See how often the initial price is merely repeated.

Use the 0.5-hit line only and club-specific batting moves of two or more places. Compare every pair of the six original retail targets for the same post and player, requiring the same pre-release and late prices to be measurable at both places. Express the difference as the first book's signed change minus the second's change. Separate absolute changes, the earlier timing control and later catch-up. Use matched players only for price comparisons. Coverage gaps alone cannot rank a book. Treat every comparison as exploratory. Later quotes used to assess catch-up cannot inform which earlier offer we select.

---

## 10. What the shorter game file leaves out

This is a measurement check added after the main study. SmartStake supplies a first and last observation for each NFL game price run and individual messages on three approved NFL dates. The files share a source. The comparison cannot validate a real offer. None of the five strict NFL game selections in the main analysis occurred on those three dates.

Use the same NFL game IDs with agreed kickoffs, spreads expressed in home terms, half points, totals, sides, prices, book names and size rules. Keep each UTC day separate. Use the starts and last reports of a run only when they actually occurred, processing overlaps and ambiguous messages as in the main study.

1. At each shared valid start of a run in the two files, require the same price and millisecond and at least another full minute before kickoff and day end. Regardless of any pricing discrepancy, compare the first message 5 to 60 seconds later. Count silence in the shorter file when the raw file has a message. Check whether the raw quote simply repeats the initial price. Also check whether the next visible price or withdrawal differs. Report by venue. Clocks can overlap and the sample favors active lines.
2. Replay the original five-second two-price and four-price screens on both versions for the same game days. Count the same threshold, direction and venue combinations once per day. Distinguish shared and one-file-only hits. The raw feed also has bet365, absent from the public game file. Show its comparisons separately. Keep one first strict signal per game and class across all three days. Use the same first delayed message in both orders and report missing or adverse results. Do not treat any newly observed quantity as a fill.

Keep individual observations in memory. Only aggregate counts and simulated sums are written locally.

---

## 11. Return to the original NFL player question

Before adding player exchanges, reuse the existing three approved October days locally. Keep raw and record-level results private. Use the original player design, statistic and time windows, exact half-lines, ordinary labels, same-timestamp and prior detection rules in [the NFL tick study](players.md#05-a-replay-of-individual-nfl-player-price-updates). Compared with game markets, the original four-price rule has no upper cap on a book's implied sum. Flag unusually wide books above 1.20. Apply a minimum recorded exchange size of 100 and the same fee scenarios. Keep retail, retail versus exchange, and exchange pairs separate.

Reproduce the original book-only detections and examine the same player, line and time in both sequence orders. Also compare all five books after suppressing unchanged messages. Count native identifiers and conflicting active prices on the same player, game, ordinary line and side recorded during the preceding minute. Distinguish actual changes, confirmations, withdrawals and alternate reclassifications. Take the first second-leg message from 5 through 60 seconds, even when adverse. Mark end of file or kickoff separately. Count one earliest signal per player-game, day and venue class. Preserve missing data. A repeated archive message supplies weak evidence of a real option.

---

## 12. Additional tests using existing historical data

These are exploratory. The earlier results and the aliases in the single strict reception case are known. We asked a separate reviewer about hypothetical simulation designs without sharing archive records. Two ideas worth checking are same-venue pricing inconsistencies and joint coverage of all possible score pairs. Neither is a new independent sample.

### Within one venue

At every update in the original NFL player windows, compare fresh ordinary offers at the same book, on the same game, player, statistic and half-line. Use only the latest state per selection ID in the last five seconds. Check both the most favorable and least favorable usable combinations. Count a threshold once per player-game, statistic, day and venue across lines. Look for differences between listings for one side. An apparent single-book gain could come from unsynchronized listings, promotional prices or genuine inconsistencies. A four-price consistency requirement on the same book could rule out the discrepancy by definition, so leave it out. This is a diagnostic, not a null distribution for independent venues.

### Joint coverage

Use the three previously approved historical NFL dates with team totals, game totals and handicaps on the same game, at DraftKings, FanDuel, bet365, Novig and ProphetX. The price data and exact two-leg results on these dates are already known. This test asks whether combinations of three or more can cover every possible score when a pair cannot. No moneylines, pushes, alternate periods, live records, borrowing or short selling. Use half-lines, aligned team IDs, a common scheduled start and normal completed games. The score set includes every nonnegative integer pair, even improbable scores. It must not end at an arbitrary score ceiling.

At whole UTC minutes in each day's pregame window, require two coherent sides from each venue and threshold included. Use observed prices from the previous five seconds, then a generous 60 seconds separately. Filter out unconfirmed sizes at exchanges, observations after withdrawal, ambiguous same-time records and quotes outside decimal 1.20 through 6. Require inverse-price sums from 1 through 1.20, as in the main analysis. Count clocks with at least two venues, at least three distinct score dimensions among home, away, total and margin, and at least one team total. Also report the number with all four. Use the fee assumptions of the main study. Run a separate sensitivity that shifts team total observations one minute later, deliberately using older offers. Do not pool the shifted and aligned samples.

Buy a nonnegative quantity of each payout to minimize total cost subject to paying at least one unit for every possible score. Compare with the cheapest single covering pair on the identical clock. A distinct multiple-leg candidate requires a modeled return above 1% and through 5% with no profitable two-leg cover, using at least three legs. Report any larger gains separately. Show one first result per game, verify all scores and repeat with higher fees and half a probability point of adverse movement per leg if anything qualifies. Without a candidate, stop. Price stability, depth, sequential fills, restrictions and grading compatibility remain unverified even if a candidate appears.

---

## 13. Between minute marks

Only 18 game-minutes supported a five-second test of combinations. Check for missed opportunities between minute marks. This is a sensitivity using the same raw data and the same score, fee and venue assumptions as the [earlier design](market.md#12-additional-tests-using-existing-historical-data).

Construct the exact interval where two coherent prices on one line are each no older than five seconds. End the interval before the next message for either selection, kickoff or midnight UTC. Compare the minutes that fall inside those intervals against the independently sampled five-second data. Check every new qualifying two-sided quote time in each game with at least three score dimensions and two venues. Pure expirations can only remove available choices.

To limit computation, pool the best price for each outcome appearing anywhere in a five-second block of eligible updates. Such a union is deliberately too generous. Its minimum cost is a lower bound on the cost of covering scores at any individual clock. Where the lower bound permits a gain, go back and solve the individual updates, including any that lose. Check the strongest pair at the same time and any genuinely better positive portfolio. Report only the results at actual clocks as opportunities. A union is never a quote.

---

## 14. Team totals alone

The between-minute extension produced 241 positive updates on team totals out of 254. These include repeated sightings of the same prices as other parts of the board changed. This motivates a separate exploratory check using the same three NFL days. It is not an independent replication.

Take every qualifying interval for home or away points, even when the game total or spread is missing. Use the same strict five-second and two-sided coherence conditions from the joint-score study. Use different venues, identical team, time window and half-line. Count eligible and first 1–5% gross hits by game, side, line, pair, direction and UTC day. Separately keep the earliest gross hit in each game and venue class across days, breaking ties by team, threshold and venue name. Use the original fee assumptions.

Measure what the first subsequent message shows for each selected side, including an unusable price, and how often the first reported state from seconds 5–60 remains favorable assuming the other side was accepted. Keep repeats, changed offers, high discrepancies, unusable states and missing evidence distinct. Measure how often both sides have new reports within five seconds and separately whether each side has a later report through five minutes. Treat either kickoff or midnight as the end of observation. As a diagnostic for batched updates, count how many other thresholds also had a signal within one second of the game’s first qualifying observation for that class.

---

[All designs](README.md) · [Read the results](../lineups.md) · [Main study](../../README.md)
