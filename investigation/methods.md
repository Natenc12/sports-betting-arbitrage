# What would count as evidence of an edge?

[Labels & Fills](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

I would fund a strategy only if the evidence supported all three claims.

1. **Coverage.** The contracts pay enough in every allowed outcome under compatible settlement rules.
2. **Execution.** Both orders can go through at the required prices and quantities.
3. **Profit after costs.** The gains cover failed attempts, fees and the cost of finding more opportunities.

The [hockey example](scores.md#the-four-ticket-hockey-case) proves coverage for four prices. [Completed purchases](receipts.md) show that some traders obtained both sides. We cannot see all the failed attempts. **I couldn’t establish a repeatable profit after costs.**

## Start with a payout

Suppose a game has two exhaustive outcomes. At decimal odds `d`, one dollar staked returns `d` dollars including stake when it wins. To buy one dollar of payout costs `1 / d`. For two opposing offers at odds `a` and `b` the cost of a dollar of coverage is `c = 1/a + 1/b`.

Take hypothetical prices of 2.10 and 2.05. Split $100 in proportion to the two reciprocal prices. Rounding the stakes to $49.40 and $50.60 gives payouts of $103.74 and $103.73. With compatible terms and both orders filled, the lower result is **$3.73 above cost** before extra charges.

Now let the second price drop to 1.90 after the $49.40 purchase. The first payout is still $103.74. Matching it takes $54.60 at the new price. Total cost becomes $104.00. Both outcomes now lose 26 cents. Declining that second price leaves the first stake exposed.

Three-outcome markets add a third reciprocal. Different thresholds can pay more than once. A tie or a refund can change the minimum. For those cases the study [prices each possible settlement](scores.md) before claiming coverage.

## What is measured

| Label | Evidence | Limitation |
| --- | --- | --- |
| Recorded quote | A file reports a price at a timestamp. | The offer can be old, duplicated, withdrawn or available to only some users. |
| Simulated purchase | The chosen rule finds a price at the modeled arrival time, with enough quantity when known. | This assumes acceptance and omits competition for the same liquidity. |
| Matched purchase | The [transaction test](receipts.md) links public trade reports to confirmed buys by the same address. | Failed attempts and the rest of that participant’s positions are unavailable. |
| Minimum net | Lowest modeled payout less cost under the allowed scores and recorded or assumed charges. | The guarantee depends on the specified settlement, size and acceptance assumptions. |
| Net at the score | Value of the selected positions on the recorded result. | A profitable score can reward a position that was exposed. |
| Funding decision | Judgment across timing, cost, quantity, failures and replication. | It cannot rule out a different trader, strategy or venue. |

## Freeze the choices in time

Each study applies four rules in order. I fixed them before reading the outcome they control, and I mark the places where hindsight entered.

- **Eligibility.** Check game, teams, time, player and contract rules before comparing prices. Some screens remove games with later identity conflicts or use a closed catalog. That gives historical knowledge a real-time observer would lack.
- **Discovery.** Use only messages received by the candidate time. Freeze the first qualifying decision under the stated rule. A new age limit or third-book requirement can select a different opportunity. Do not subtract the results as if the same cases were nested.
- **Execution.** A price carried forward, a new report, uninterrupted availability and a successful purchase are four different facts. [The MLB histories](../cases/README.md) show why even a brief interruption matters. The exchange replay separates receipt, simulated travel, release, acknowledgment and retry.
- **Grading.** Use compatible settlement assumptions. Separate missing information from a documented refusal. Show how much was left exposed and, where possible, what the actual score paid. The [independent grade audit](lineups.md) caught errors a comparison to the source’s own labels could miss. A [later test](../audit/README.md) found reused game IDs that reversed a forecast ranking in one subset.

## Costs and sampling

A reserve of half a cent per dollar of payout means subtracting 0.005 times the planned payout. On $100 of payout it is 50 cents. It is a sensitivity parameter. It does not measure actual slippage or replace every operational cost. The early [NFL study](players.md) instead used $1 per $100 pair, and different historical exchange schedules had their own charges. Keep all amounts within their stated study.

Prices within a game share an outcome. Multiple games can move together on one date. The [date resampling](resample.py) therefore keeps each day together, including idle dates in the planned NBA window. Baseball estimates return on equal-sized entries. Basketball estimates total dollars on the selected schedule. Neither exercise corrects for all the strategies considered, time dependence across dates or missing recordings.

The [66 research designs](protocols/README.md) document when questions changed. They were internal plans. The [subscription search](costs.md) deliberately chooses with hindsight. The first NBA sample informed the order rule. The additional NBA games were fixed before their exchange prices were examined, although some dates and other information were familiar. The post-study checks of common final scores and the free allowance test were prompted by review.

## Why pass when some results were positive?

Several results point toward an edge. Each one is measured on its own sample, so the amounts below should not be added together.

| Argument for an edge | What matters for the decision |
| --- | --- |
| [The checked sportsbook decisions were positive in all three windows.](retail.md#same-rule-on-other-dates) | The 71 checked decisions made about $93 in total at the half-cent reserve and stayed positive in every window at one cent. Both purchases are assumed to succeed, and no data bill is charged. The window that set the rule was examined first. The two earlier windows tested it retrospectively on the same source. |
| [All 35 equal-size matched pairs had positive minima.](receipts.md#which-part-was-profitable) | They summed to +$9.77 after recorded fees. Copying completed purchases excludes failed attempts. The 12 unequal pairs summed to −$52.24, so unequal quantities left meaningful exposure. |
| [The separate NBA sample lost just $2.03 at 5 ms.](basketball.md#the-repeat-test) | Its 22 signals came from games fixed before their exchange prices were examined. Resampling whole dates gave a central 95% range of −$6.26 to +$1.08. That range includes zero. The true long-run return could still be positive. |
| [A more selective, larger subscription strategy made money.](costs.md) | At $200 and a higher entry reserve, one exploratory result retained $12.81, or 69 cents without its best day. One adverse refund took it to −$134.74. The best ordinary paid month left $12.05 after data at half a cent and lost $15.36 at one cent. That month is a separate hindsight search with a looser backup rule. |
| [A four-ticket position covered all scores.](scores.md#the-four-ticket-hockey-case) | The payout can be proved exactly. Availability through the venue hold is a different question. |
| [Faster code can search billions of pairs.](compute.md) | The search was already fast on the recorded workload. Faster arithmetic cannot certify acceptance, clock alignment or a fee. |

There is no defensible annual income estimate from these histories. Reversing the decision would require evidence including unsuccessful attempts, accepted quantities, settlement treatment, all relevant charges and repeat performance on separately specified dates. The simulations leave those quantities unresolved.

## Implementation and review

I tested the strategies on historical records and placed no orders. I used AI assistance with study design, implementation, analysis, writing and review. Where possible I checked results with a second calculation, including the [score feasibility test](score_flow.py) and [baseball checkpoints](../tests/checkpoints.sql). Different algorithms can still share a source error. [What readers can check](replication.md)

---

[Next · Sources and attribution](sources.md) · [Back to the investigation](README.md)
