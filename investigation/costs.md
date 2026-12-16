# What was left after paying for data?

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

**The best $100 month left $12.05, about 11 cents per ticket.** This was the result of choosing the billing dates, competitions and markets with hindsight. Raising the cost reserve on the same purchases changed the result to a $15.36 loss.

![At zero additional reserve the best fixed month earns $39.46 after data. At 0.5 cents it earns $12.05, breaks even near 0.72 cents and loses $15.36 at one cent.](figures/cost.svg)

[Daily arithmetic](ledger/month.csv) · [Change the reserve](costs.py) · [Monthly search](menus.py) · [Research designs](protocols/costs.md)

## Give the strategy every advantage

Test every monthly start that fits in each of three historical periods. For each subscription list take the first qualifying market available in a game under that list. The rule requires two successive qualifying scans and a backup at a third book. The **break-even** rule requires that the backup cover all modeled costs. The **$1** rule allows a $1 shortfall on the backup.

A league and market type cost one credit per nonempty scan in one region. The paid scenario charged at least $30 for any usage. The historical price assumptions were $30 for 20,000 credits, $59 for 100,000, $119 for 5 million and $249 for 15 million. Costs before the first day and follow-up requests beyond the window were ignored. The actual history came from a different archive. The [pricing model](sources.md#sportsbook-history) does not establish that a subscription would have delivered the same offers.

There were **114 overlapping starts**, of which 102 had at least one paid choice under each backup rule. Twelve early windows had no chargeable candidate. Their results are blank. Skipping all purchases earns zero.

| Best paid menu at $100 per game | Summer | Early fall | Late fall |
| --- | ---: | ---: | ---: |
| $1 backup, 0.5¢ | −$17.22 | −$17.45 | **+$12.05** |
| Break-even backup, 0.5¢ | −$17.27 | −$19.07 | +$2.47 |
| $1 backup, 1¢ | −$24.54 | −$24.70 | −$15.36 |
| Break-even backup, 1¢ | −$21.06 | −$24.09 | −$7.75 |

These are optimized separately at each cost. Selection within a game still uses the original half-cent rule. The [independent enumeration](menus.py) reconstructs all 456 combinations of start, backup rule and reserve from [daily usage](ledger/usage.csv) and [grouped candidate outcomes](ledger/candidates.csv). There are 27,542 usable list and window combinations across the two rules before varying costs. Repeating the search across neighboring dates gives many chances to select a lucky period.

## The selected month by hand

November 13–December 12, 2026 tied with a window beginning a day later. The cheaper feed covered NBA and men’s college basketball winner markets for 17,166 credits. Its looser $1 rule picked **7 NBA and 47 college games**. This is a fresh search. Only 18 of these decisions coincide by game, timestamp and market with the [78 break-even decisions](retail.md).

| Cash flow assuming both purchases succeed | Amount |
| --- | ---: |
| Gross payout | $5,482.34 |
| First tickets | −$2,636.20 |
| Opposite tickets at the next scan | −$2,776.67 |
| Gross margin before rounding components | +$69.46 |
| Reserve 0.5¢ per dollar paid out | −$27.41 |
| Modeled data bill | −$30.00 |
| **Remainder** | **+$12.05** |

Calculations use unrounded stakes. The first purchase was sized for a $100 pair. Repricing the second changed actual outlay to $5,412.87. The reserve stands in for unobserved execution friction. The break-even rate on these fixed purchases is **0.7198¢ per payout dollar**. About 0.22¢ of additional cost would consume the entire remainder. Labor and taxes are excluded.

## What if one purchase fails?

| One change to that month | Result after data |
| --- | ---: |
| Drop the best date | +$2.91 |
| Skip the most valuable opening | +$8.03 |
| Replace the most damaging refused cover at the next choice | +$8.07 |
| Leave one opening uncovered, worst recorded outcome | −$64.76 |
| Refund one winner while its opposite ticket loses, worst case | −$64.76 |

In 30 of the 54 individual games an uncovered opening would have erased the month’s gain on the observed result. A winner refund could have done so in 53. These are stress scenarios, not estimates of how frequently purchases fail. [Failure calculations](ledger/failures.csv)

## Could more money save it?

Doubling every stake and the allowed backup loss leaves +$54.10 at the original cost and −$0.72 at the higher cost. Keeping the original $1 backup limit changes which games survive.

**The strongest exception** doubles size, keeps the $1 limit and uses a full cent to qualify both the original pair and its backup. Of the original 54 games, 15 survive. No later entry is substituted when a game fails. They make **+$12.81** after data, or **+$0.69** without their best day. Only six have a later acceptable first price. Refunding one winning ticket in the worst case leaves **−$134.74**. This test was added after seeing the month. It depends on unobserved capacity.

[Day-level scaling results](ledger/scaling.csv) · [All paid choices](ledger/subscriptions.csv)

## What if the data were free?

A separate calculation after review allowed up to **500 credits at no cost**. On a September 4–October 3 billing window, NHL spreads used 294 recorded requests. One $1-rule selection made +$1.34 at half a cent and +$0.83 at a full cent. The NHL total alternative lost $0.51 at half a cent under either rule.

All 294 requests occurred on **two dates**. This exception depends on the archive’s sparse coverage. The calculation assumes that a free service supplies exactly the historical book labels and prices. That access is unverified. Run `python3 -m investigation.menus` to see all three low-usage choices with a decision.

---

[Next · Soccer and exchanges](exchanges.md) · [Back to the investigation](README.md)
