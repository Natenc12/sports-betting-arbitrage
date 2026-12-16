# Three-way markets, clocks and standing orders

[All designs](README.md) · [Read the results](../exchanges.md) · [Main study](../../README.md)

These are historical research plans. They describe proposed simulations and the evidence known at that stage.

- [19. Can the soccer result survive a more complete recording?](soccer.md#19-can-the-soccer-result-survive-a-more-complete-recording)
- [20. A second source for the three-claim result](soccer.md#20-a-second-source-for-the-three-claim-result)
- [21. Passive counterexample on the soccer tapes](soccer.md#21-passive-counterexample-on-the-soccer-tapes)
- [22. Clock rule and a later test](soccer.md#22-clock-rule-and-a-later-test)
- [23. Last challenges to the decision](soccer.md#23-last-challenges-to-the-decision)

---

## 19. Can the soccer result survive a more complete recording?

The compressed sample and its 118 positive runs are known. Three-way soccer prices account for most of them. We inspected one hour's schema and the published fee rates and identities for the relevant contracts. The hourly archive covers the July dates. It does not extend to the UFC cases in August. It is a different export of the same markets. Assume no statistical independence of collectors. Recheck every July candidate where data are present. Use each named token's actual ask. Check prices at the recorded clock and after the feed and a hypothetical delay. A crossed book, mixed clocks, volume too small, or a missed price can turn a three-leg lock into an open risk. Test realistic depth where identifiable. Do not infer traded quantity from a price or an order cancellation.

### Additional test, fixed before looking at its prices

Use the same **19:00–20:00 UTC** hour on all six Saturdays and Sundays for three consecutive weekends after the World Cup final, through the end of PMXT v2 (July 25–26, August 1–2, August 8–9, 2026). This is a sample of ordinary international fixtures. We looked at the July 25 listing format and possible kickoff times, not the quotes. Take the three mutually exclusive full-time winner contracts in one negative-risk event, including the draw. Look for scheduled starts from 17:00 through 20:00 UTC in that day's closed moneyline catalog. Include only complete matched sets with matching settlement descriptions or flag exceptions. Use identity and market settings only. Never select using the outcome, volume or final price.

One of the three YES shares pays one. Two of the three NO shares pay one each. Require recent two-sided quotes no more than five seconds old, at least five shares per leg, positive locked margin at the published fees and no gap at the moment of choosing. Compare no fees, the 0.05 schedule, and an added 0.005 of cost per unit of payout. Also check the selling equivalent through the opposite token, price coherence and larger size. Use a second screen that permits quiet books. Interpret every result as a quote test subject to identical resolution and full execution. Do not treat the odds as proof of a fill. Count first episodes per game under each separate policy, including a quick screen and a wait-for-persistence policy. Check the effects of 100 ms, 1 s and 5 s of extra delay. Use the capture clock for discovery and the market clock for the price check, subject to publisher timestamps, ordering ambiguity, available coverage and an explicit record of missing observations. Show a monitor based on prices alone as a favorable upper scenario if size is unobservable. A minute or an hour cut is censoring, never a free zero.

No income extrapolation. Do not change the project decision standard in [the original plan](scope.md#15-what-would-make-this-worth-building).

---

## 20. A second source for the three-claim result

The six weekend-hour outcomes are now known. Of 67 first alerts, 20 met all three original prices with size at 1.1 seconds and 44 were partial under the limit proxy. Completing missed legs at the same clock looks very costly. A positive screen lasting a second, or a screen requiring 100 shares of depth, looked less unfavorable. Faster than a second mattered in that sample. The draw and two win contracts have a one-second delay field. We will not assume what happened to any particular order.

Freeze those tests and try a second collector. Take all available **19:00 UTC** hours on AG6 in the gap between PMXT and PendulumFlow (August 11, 12, 13, 14). These are weekdays and different matches. Match the same official catalog and identity checks. Never use outcomes or closing prices. Use the same fee model, capture-clock discovery, actual tokens, quote ages and delayed venue rechecks. Keep provider summaries separate. Retain a case only when the observed rules make the three complementary outcomes comparable. Mark inconsistent or missing market settings.

In both sets test these possible rescues. Restrict to 0–5% margin, at least one unit per order at five shares and at least 25 visible per leg. Also wait for a second of continuous eligibility as a separate condition. If the latter sacrifices too many cases, it still counts as a test. Track 100, 1000, 1100 and 5000 ms after detection and price replacing a missing leg at the same instant or after another 1100 ms. Separate visible quantity from actual fills. Test a sale as a deliberately optimistic exit without claiming available size. Include changing-leg risk, no best game, no best day, half a percentage point of payout stress and missing coverage. If a temporary dislocation is the premise, no annualization or assumption of independent bets is justified.

---

## 21. Passive counterexample on the soccer tapes

We have seen the delayed three-order taker results and the earlier compact two-market maker diagnostics. Test an alternative on the same ten soccer hours, before examining their trade prints. This is exploratory. Use one hypothetical maker bid and two taker hedges on a complete YES or NO triple. Never count a touch or a move through a quote alone as an execution. Rely on the reported side labels as a scenario. Neither the direction nor the historical queue establishes a counterfactual fill.

Select a recent uncrossed board, five shares available on each hedge, one cent inside the spread on a plausible cent grid, and a potential margin above zero through 5%. Start with a five-second order, 100 ms activation and cancellation latency and at most one active candidate at a time per game. Stop posting if the hedge deteriorates, and allow a loss in the cancellation interval. Check the 1,100 ms activation alternative. Require an opposing sell below our price for at least five shares during the active interval. Treat an opposing buy of the complementary token on the same market as a separate sensitivity. Compare the two hedge asks at 100 and 1,100 ms after a fill proxy, with fees, missing prices and adverse execution. Show results once per game and across nonoverlapping tests, with remaining unresolved positions exposed at their full cost or valued with the final catalog outcomes only after the simulation. No assumed rebates. Displayed prices cannot establish queue position or net profit.

---

## 22. Clock rule and a later test

The July and August 2026 first signals and their results under a full second plus 100 ms are known. So are the eight less risky ways to stage the orders. After these checks we found an [October 8 implementation change](https://status.polymarket.com/cmux3mzg504gi1bqs9gvju2ch). The soccer markets in those files had a one-second delay setting. Before the change, such pending orders were released at the next whole second. A constant one-second wait models the later rule. We cannot establish whether every historical order would have been subject to a delay.

1. Reprice the original 110 decisions in both clocks. Model arrival 100 ms after receipt, next whole UTC second strictly after arrival for the earlier version, one full second for the later version. Charge the same delay policy on a single repair. Show 0, 10, 25, 50, 250 and 500 ms additional latency and an unrestricted zero-hold alternative. Simulate price improvement, risk and a complete failure to rescue. Test the thinnest leg first, the best ordering already identified in these games, with and without a further 100 ms acknowledgment. For the older rule, probe only the last 100 ms before a batch as a separate fast-information sensitivity. Use no future movement or outcome to choose.

2. Test a new date range after the clock change. Try the five days October 17 through 21 at 19 UTC, including the first full weekend at least one week after the release. We already looked at two unrelated sparse binary exceptions on October 18 at 19 and October 19 at 20. For the new full-time three-way soccer contracts, keep the same kickoff window, rules, time, fees, eligibility and entry. Keep cases on other delay settings separate. Try the full book reconstruction with size. When a provider only supplies top prices or no unambiguous size, report that limitation. Treat repeated records as one decision, exclude censoring from claims of observed outcomes and audit timestamps and book ordering. Use the original rule and thinnest first, fixed one-second wait plus 100 ms per attempt. If a newer source cannot support the same analysis, report it separately. Do not annualize. The earlier decision standard remains in force.

---

## 23. Last challenges to the decision

The results for the earlier 15 hours are known. The apparent positive return after waiting half a second for a gap relies on uncovered results. Slow passive activation looks positive in a small number of literal sell reports. The seven zero-delay groups were picked from two matches after seeing compact-book results. Use new events where the match has yet to start, so a zero-wait assumption is less speculative. Reuse the full hourly recordings from 19 to 20 UTC, excluding contract IDs or events in the original tests. No new search for a winning cutoff.

1. From the public closed moneyline catalog take end times from 20 to 23 UTC on the same 15 dates, with recorded kickoffs in that window. Use complete three-way soccer winner groups with the original rule checks. Record exceptions and missing legs. Inspect no price, outcome or volume to choose games. A retrospective catalog may omit matches. This is a holdout of contracts, not dates or recording systems.
2. Use identical quote reconstruction, receipt-time triggers and five-share sizes. Freeze first per match per rule. Apply the original fee-inclusive 5-second screen, waiting 500 or 1,000 ms as separate tests, and relax quote age to 60 seconds separately to allow quieter boards. Check only historical fees and sizes, reporting zero-fee sensitivity. No venue delay, 100 ms extra one-way time, one independent repair. Compare faster and slower assumptions and stage the thinnest leg first. Grade residual exposure only after simulation. Be explicit about any unobserved sizes and market rules. Never call a missing order an execution.
3. Repeat the passive test where coverage allows, one cent inside, strictly through trades, including partial prints and the complementary direction separately. Model posting delay of 100 ms as the main case, 1,100 ms as sensitivity, with 100 ms extra transport for hedges. Queue position is unobserved. No trading, orders or connection to a live feed.
4. In the existing in-play tapes also consider repeated gaps after a 30-second pause between starts per game. Outcomes shared by repeated entries must stay linked. Check non-marketable arrivals and order timing as a sensitivity, particularly when the book moves before a delayed order even arrives. For soccer, compare the two-way price identity behind the equivalent selling route. Size, fees, clock and funding can differ across routes.

Each alternative is separate. No stacking favorable assumptions, no annualization. Retain the decision standard in [the original plan](scope.md#15-what-would-make-this-worth-building).

---

[All designs](README.md) · [Read the results](../exchanges.md) · [Main study](../../README.md)
