# Five seconds in Major League Baseball

[Labels & Fills](../README.md) · [Three-league comparison](../investigation/timing.md) · [All 12 games](../cases/README.md)

This chapter checks how long quoted prices lasted. For the separate question of whether a hitter’s result was recorded correctly, see [the baseball grading audit](../audit/README.md).

**Five seconds after 12 MLB arbitrage alerts, all 12 pairs still looked profitable. None had a new report on both prices.**

Of the 24 prices, **22 had no new message**. The [three messages that arrived](../cases/README.md#the-first-five-seconds) came from two games. Seattle’s price fell and recovered. The [Mets price](../cases/braves-mets.md) repeated unchanged.

[12 games](../cases/README.md) · [Methods](README.md) · [Checks](sensitivity.md) · [Data](../evidence/README.md) · [Code](../study/README.md)

## What a one-second snapshot missed

The feed showed two prices that covered every result. DraftKings quoted 1.7353 on Cincinnati to win or lose by one run. FanDuel quoted 2.50 on Seattle to win by at least two. Splitting a hypothetical $100 across the two would pay **$102.43 either way** if both bets were accepted and graded alike. Setting aside half a cent per dollar paid out left **$1.92**.

![Seattle’s simulated margin fell from $1.92 to $0.21 at 86 ms, rose to $1.25 at 276 ms and recovered to $1.92 at 674 ms.](figures/seattle.svg)

The first drop came from a rule. The replay required both sides of a book’s market to be at most 60 seconds old. FanDuel’s Cincinnati quote was already 59.915 seconds old. At **86 ms** the replay switched to bet365’s less favorable Seattle price of 2.40.

The Seattle price itself fell from 2.50 to 2.46 at **273 ms**. A new Cincinnati report made FanDuel eligible again at **276 ms**. By **674 ms** Seattle was back at 2.50. A check at one second would miss the whole sequence.

[Inspect Seattle’s prices and stakes](../cases/reds-mariners.md) · [Work through the arithmetic](README.md#seattle-by-hand)

## What survived five seconds?

The replay screened **14,307,483 pregame messages** from seven sportsbooks across 427 MLB game IDs, June 30 to August 7, 2026. It took the first alert per game where opposing prices covered assumed costs and a third book offered a break-even backup. That left **12 alerts on 10 UTC dates**.

| Test on the two original selections | Games passing |
| --- | ---: |
| Both last recorded prices were at least as good as at the alert | 12 |
| Neither price had a worse or invalid update along the way | 11 |
| Both prices still met the limits on eligible boards at five seconds | 12 |
| Both also had reports after the alert | **0** |

A feed can carry a price forward without telling us whether a customer could buy it. The archive has no order receipts or accepted stakes. **These data cannot establish an executable profit or tell us how fast a program would need to be.**

[Compare the wait for each of the 24 prices](../cases/README.md#how-long-until-the-next-report) · [See the ten checkpoints](../evidence/checkpoints.csv)

## What if the first bet went through?

Assume the first purchase succeeded. The replay then looks for the best price on the opposite outcome at any other qualifying book. This second purchase is the **cover**. Even a price that locks in a loss counts as a cover.

At one minute, 11 simulated covers had a combined margin of **+$7.36**. [San Diego at Atlanta](../cases/padres-braves.md) had no cover. Its **$51.94** first stake was exposed. If that stake lost, the combined result would be **−$44.58**. The archive records no actual purchase or settlement.

![Five-minute timelines for all 12 games. Ten had a gap without a qualifying cover and four were missing a cover at the final check.](figures/coverage.svg)

Across five minutes, **10 games had at least one gap** under the replay rules. Only **4** lacked a cover at the final snapshot. The shortest of the 18 gaps lasted [636 milliseconds](../cases/reds-mariners.md). A missing price tells us nothing about whether a sportsbook refused an order.

[See each gap and its duration](../cases/README.md#when-the-second-price-was-missing) · [Inspect the interval ledger](../evidence/intervals.csv)

## How much depends on the rules?

Each search below starts over. **Refreshed** means both selected prices received later reports and still qualified at five seconds.

| Entry rule | Alerts | Refreshed |
| --- | ---: | ---: |
| Allow two books without a backup | 102 | 0 |
| Require the third-book backup | 12 | 0 |
| Keep the backup and age each price from its last change | 6 | 0 |

On the thinnest pair, [Kansas City at Detroit](../cases/royals-tigers.md), the simulated margin was about a cent on $100.

This is a retrospective study. The results were known before the standalone implementation. Seven pairs included BetRivers, whose priced records all showed zero size. The other 17 selected prices had no size recorded. Neither tells us how much a customer could stake.

[Challenge the assumptions](sensitivity.md) · [See when decisions were made](design.md) · [Inspect the independent SQL check](../tests/checkpoints.sql) · [Reproduce the study](replication.md)

---

Prices from [SmartStake MLB Mainline Odds (2026)](https://huggingface.co/datasets/SmartStake/mlb-mainlines), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Selection, transformations and attribution](../evidence/README.md). All dollar figures are simulations.
