# Decision criteria and source checks

[All designs](README.md) · [Read the results](../methods.md) · [Main study](../../README.md)

These are historical research plans. They describe proposed simulations and the evidence known at that stage.

- [15. What would make this worth building?](scope.md#15-what-would-make-this-worth-building)
- [16. Outside samples](scope.md#16-outside-samples)
- [17. Counterexamples to test after the first pass](scope.md#17-counterexamples-to-test-after-the-first-pass)
- [18. Holdout and market book checks](scope.md#18-holdout-and-market-book-checks)

---

## 15. What would make this worth building?

This last round is about a decision on the project, including software, data and speed. It is a simulation. No orders, accounts, live collection or paid services. The earlier results are known. This is a prospective specification of **additional tests**, not a blind trial on the original archive. Before expanding the screen we already looked at first-second message counts on the earlier 32 game cases.

### Decision rule

A repeated, self-financing opportunity needs matching settlement, contemporaneous prices and enough size, a positive margin after fees, and a way to complete both legs often enough to keep the gains. Evaluate the best evidence **for** it, including cases where earlier filters may have hidden real pairs. Distinguish three decisions.

* Is there a repeatable discrepancy in posted prices?
* Does it survive conservative but explicitly hypothetical execution costs and a check on later prices? Could only faster computation save it?
* Do these observations justify paying for data, faster hardware or a live system? Require positive results beyond one game and one date, robustness to dropping the best event and a small cost error, and evidence that remaining one-sided risk is contained. Report results even if this fails. Do not impute a fill, a rejection or a loss to a silent quote. If the record cannot support that risk, decline the investment. This rule can reject an opportunity that a better connected participant could exploit.

### Tests to run

1. Replay both sides of each prior first game opportunity at 0, 10, 50, 100, 250, 500, 1,000, 2,000, 5,000, 15,000, 30,000 and 60,000 ms. Assume a common discovery clock. Separate prices carried forward from a new report, actual price changes, withdrawals, ties, expiration and worse offers. Check the original limits, even if a price recovers. Attribute the smallest plausible timing benefit and the maximum gain under the specified perfect-pair assumption separately. Include looser freshness rules to test dependence on that choice.
2. Search the two millisecond exchanges, Novig and ProphetX, on every retained game with both orientations. Add winners and short baseball periods where the sides can be matched. Show these separately when tie, void or pitcher rules may differ. Require the same event, period, market and threshold. Primary screen uses prices 1.20–6, explicit size of at least 100 on both selected sides, both books' opposing quotes consistent within 5 seconds, and **any** positive return after the earlier assumed fees. Count events, not recurring messages. Explore 1 second, 60 seconds, both selected quotes only, missing size, extreme prices, no-fee and higher-fee scenarios. Audit the outliers rather than accepting them on sight. Recheck after a delay, mark missing evidence, and compare gains with and without the single best game. Do not call displayed size actual liquidity.
3. Use the first qualifying clock per game for each strategy, breaking ties by deterministic contract order. Do not retrospectively pick the best quote. A game may appear in separate comparisons. Count distinct opportunities as a sensitivity. Show raw observations, delayed prices and stress at an additional 0.5 and 1 percentage point of combined cost per unit of payout. Put unmatched risk in the same units as profit. Report break-even failure rates under transparent loss assumptions, never as estimates of actual failure.
4. Look for a counterexample outside that pair, including other exchanges, other sports, three-way or related contracts, and slower or passive alternatives. Prefer actual public historical offers, dates with independent coverage and timestamped sizes. Keep partial observations and mismatched clocks out of the primary sample. Identify any decisions made after seeing these additional sources.
5. Benchmark the calculation on this computer against real message bursts. Distinguish data acquisition, read/parse, computation, network and venue decisions. Do not use the archive to infer actual order speed or the age of a price at the customer.
6. Verify inputs and outputs independently, consult relevant primary documentation and research, and obtain an adversarial review. Bring the earlier player, game, news and all-score evidence into one decision. All simulations assume aligned rules and usable venues unless explicitly tested. No inferred yearly income or universal claim about all betting markets.

---

## 16. Outside samples

These choices were made after reading the descriptions and first lines of the new files, before comparing prices on them. A date with an earlier SmartStake game can still have an independent recording, so distinguish different events from different providers.

* Use the free all-sports week from The Odds Gap. Count every complete pregame board at a single recorded scan, exactly matching game, period, line and covered results. Keep the home handicap convention. Use all three outcomes for soccer winners. Treat ties, integer pushes, sport-specific rules and uncertain market mappings separately. The provider says exchange prices already reflect its taker assumptions. Do not subtract the same fees twice. Best price per side is knowable at the scan. Require the contributing venues to show complete, individually plausible boards. Check domestic retail books separately from broader mixes, and do not assume any user can access every book. Show gross, 0.5-point and 1-point extra cost, high outliers, event concentration and sensitivity to stale prices. Pick the first positive scan per event and compare the **same named legs** at the very next event scan, including missing legs, and later where feasible. Compare a new choice of books at that next scan as a secondary check. Flag non-simultaneous prices manufactured from different scans. Keep the game clock and individual source changes distinct. Use this to test slower line shopping and cross-provider consistency, not speed within a scan.
* For the public 20-match soccer sample, treat the draw as a separate result. Examine pregame and in-play quotes separately and avoid using future information to pick a price. A sparse or rounded source can show how mixing updates creates apparent gaps. Do not impute same-time availability.
* For the public Polymarket sports sample, match two complementary tokens of the exact same binary market in the exact same quarter-second bin. Use both best asks and bids, check sizes, proper directions, fee sensitivity, repetition and stale artifacts. Compare with a lagged match. A matched time bucket is weaker than an atomic market snapshot. The final book window was selected in hindsight and is an execution diagnostic only. Where available, also test related mutually exclusive or nested contracts.
* Keep counts per provider separate. No outcome or final resolution will be used for selecting any pair. Describe any changes in scope and the effect of strongly correlated or stale observations.

---

## 17. Counterexamples to test after the first pass

These are adversarial follow-ups. We have already seen the first exchange and cross-sport totals, including a large suspect college line, a favorable looking MMA subset and 13 retail repeats. No claim of independent selection on those files.

* Revalue for published December straight pregame prices, versus the export convention in October and the old baseline. Retain coherent pairs and also deliberately relax the opposing quotes. Distinguish a cold price, a price with contradictory other-side evidence and a new display. Audit timing at individual updates, including withdrawals and reopenings. Model failed-leg cost by repricing with actual later quotes where recorded. Do not equate money at risk with a loss.
* Compare continuous 25- and 100-unit capacity on raw Novig and ProphetX prices at **any** positive size. Treat the size as a stake ceiling and repeat treating it as a payout ceiling. The public football files discard small prices in preprocessing, so check the original raw football dates in addition to baseball. No carrying unknown size. One selection per game. Add player and other matching contracts and venue pairs on the raw dates. Treat alternate ladders, reused IDs, suspensions, copied books and close-to-kickoff time carefully.
* Retail manual competitor. Filter 0–5% at detection before choosing first events. Compare placing a hypothetical first side against waiting for a second favorable reading **before** risking anything. Compare same-venue legs and alternative hedges at the next scheduled observation including unfavorable outcomes. Separately ask for a changed price, a 0.5-point buffer and stable fixtures. Check for reversal and missing outcomes and show the effect of one-sided risk. Test MMA independently by card and venue set. Use millisecond game data to check faster human delays. On overlapping events, compare systems directly where contract mapping is clean.
* Alternative structures. Check nested thresholds and related markets where a better line can cover a worse one. Check other exchanges with clocks clearly distinguished. Look for market making evidence with both depth and actual trades. Do not count touching a passive price as a fill. Reject claims that assume a queue position or unrestricted account access. Only historical local simulations.
* Independent controls. Compare a second implementation for the core fee and timing count, reprice the slower study directly from its raw prices, and test fee scenarios, unknowns, identity, line signs and same-time edge cases. Use local benchmarks, with no order or feed connections. The reviewers' suggestions can add robustness checks but cannot redefine the original primary screen.

---

## 18. Holdout and market book checks

The three October tick files have already been examined. If the same licensed archive is still accessible, use **October 25 and the November Sundays** for a new check. October 25 overlaps the new independent scan week. November advances the calendar. Do not tune a new threshold on those dates and count it as confirmation. Repeat the full depth screen by date. Compare a frozen player rule on the two exchanges requiring recent coherent boards, both selected quotes changing on the same ID, matching venue market and event IDs on each board, decimal prices 1.2–6, a net margin above zero through 5% at published December fees and room for at least 25 units combined. Select once per player-game. Check prices after 100 ms and at later times, including 5–60 seconds. Revisit capacity as shares vs stake, evaluate small price changes, concentration and one-sided risk. Use only historical data already approved. If unavailable, keep the three-date finding exploratory.

For the separate public Marketlens samples, the metadata and a few rows have been inspected. Use all four sports folders. Treat trades and snapshots as anchors. Intermediate changes were compacted, so fine timing is limited. Match complementary shares of a single binary, adjacent and non-adjacent half-unit lines of the same proposition, opposing winner and handicap lines where the outcome order is certain, and mutually exclusive or exhaustive outcomes of a single period. Do not count a frozen or crossed book as two executable orders. Compare no fees and a 0.05 taker coefficient for international Polymarket, ignoring rebates. Require depth and recent anchors on each leg.

Test passive orders separately. Use one tick inside a wide spread on one leg and the displayed opposite leg in a related binary with enough size for five shares. Require estimated positive net at decision time. Exclude unverified tick conventions. Model 100 ms to activate, a five-second lifetime, cancellation when the hedge breaks with 100 ms latency, actual opposing trades strictly through the price for at least five shares as a fill proxy, then a fresh hedge check. Count touches, lost hedges, failures to observe and residual exposures. Each queue assumption is hypothetical. Do not assign realized maker income or treat the international and US venues as interchangeable.

---

[All designs](README.md) · [Read the results](../methods.md) · [Main study](../../README.md)
