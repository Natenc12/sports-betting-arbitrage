# The 12-competition sportsbook screen

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

**9,368,825 comparisons yielded 78 first decisions.** The first number counts repeated observations of markets. The second counts distinct game IDs under the break-even backup rule. Seven failed a separate schedule check.

Each comparison is one game, market, line and scan. A single game can have several lines at the same clock and be checked again minutes later. The 5,893 distinct provider IDs include games quoted before the end of a window even if the games started later. The dates below refer to recorded prices.

![The 12 competitions ranked by compared game IDs. Men’s college basketball led with 1,789 IDs and 34 checked decisions.](figures/competitions.svg)

[Every period and competition](ledger/competitions.csv) · [Rules for spare prices](protocols/retail.md#30-can-a-spare-sportsbook-protect-a-delayed-hedge) · [Subscription alternatives](costs.md)

## What had to happen

1. At least two books offer opposing prices that cover the payout cost plus a half-cent reserve. Count the event once if this ever happens. This broad test found **712** IDs.
2. Require the named prices on the same line to qualify again on the next scan, one to 15 minutes later, with both timestamps advancing. Reject gross returns above 5% in the decision rule.
3. At confirmation, compare both orders of purchase. A third book must offer the missing side at break-even after the reserve. Keep the order with the better backup. Start with a hypothetical $100 across the preferred pair.
4. Use the earliest qualifying decision for the game. At the same scan, lower combined cost wins, followed by a fixed market, line and book ordering. Only **78** IDs pass. Check team identity, orientation and start time against separate schedules. **71** remain.
5. Assume the first side was purchased at confirmation. On the following scan, take the best qualifying opposing price from another book, even if unfavorable. Require a newer timestamp within 15 minutes and over five minutes to the earlier start. Adjust the second stake to keep the payout fixed.

The full screen used the archive labels BetMGM, BetRivers, DraftKings, Fanatics, FanDuel and `williamhill_us`. The main two-way test used half-point spreads and totals and eligible winner markets. In the final six weeks only NBA and men’s college basketball supplied winner lines to this comparison. The [all-score test](scores.md) separately handles pushes, ties and draws.

## Same rule on other dates

| 2026 window, Eastern | Game IDs | Comparisons | With gap | Decisions | Checked | Margin at 0.5¢ | Margin at 1¢ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| May 25–Aug 23 | 1,015 | 543,221 | 130 | 10 | 10 | +$14.13 | +$9.05 |
| Aug 24–Nov 1 | 1,939 | 4,828,128 | 189 | 23 | 22 | +$21.10 | +$9.92 |
| Nov 2–Dec 13 | 2,939 | 3,997,476 | 393 | 45 | 39 | +$57.91 | +$38.02 |

Across all three windows the 71 checked decisions cost $7,101.04 and returned $7,230.34 before the reserve. The result was **+$93.15** at half a cent per dollar of payout and **+$57.00** at one cent. I added the [unrounded margins](ledger/competitions.csv) before rounding to cents. Men’s college basketball supplied $52.56 at the lower reserve.

Amounts are simulated on checked cases before any data bill. The one-cent column changes the charge on the same cases. It does not rerun selection. The six-week sample was examined first. The earlier periods tested the rule retrospectively using the same source. This is a comparison across seasons with different sport mixes and recording intervals. Annualizing it would be misleading.

| Competition | Game IDs | Comparisons | Gap | First decision | Checked |
| --- | ---: | ---: | ---: | ---: | ---: |
| Men’s college basketball | 1,789 | 1,556,389 | 308 | 40 | 34 |
| MLB | 1,155 | 737,996 | 205 | 14 | 13 |
| College football | 946 | 3,469,211 | 4 | 0 | 0 |
| NHL | 514 | 402,402 | 42 | 6 | 6 |
| NBA | 385 | 706,438 | 94 | 8 | 8 |
| Korean baseball (KBO) | 343 | 128,722 | 17 | 5 | 5 |
| NFL | 224 | 1,431,802 | 0 | 0 | 0 |
| WNBA | 179 | 382,794 | 39 | 5 | 5 |
| English Premier League | 160 | 299,347 | 0 | 0 | 0 |
| World Cup | 104 | 33,429 | 3 | 0 | 0 |
| Champions League | 54 | 152,689 | 0 | 0 | 0 |
| La Liga | 40 | 67,606 | 0 | 0 | 0 |

## Three ways the strategy could look better than it was

**Selecting books after seeing the prices.** A separate October week had ten labels. There are 1,013 ways to keep at least two of them. Of these, 942 pools had a repeated signal. Only 76 stayed positive at half a cent after dropping each pool’s best day. The best remainder was $0.56. None passed that comparison in both parts of the week. These overlapping pools share prices and games. [Pool results](ledger/pools.csv)

**Trusting a hard cutoff.** A separate rule allowed a $1 backup loss. In the summer it left four of 22 checked decisions without a cover. The four WNBA scans arrived 908 to 920 seconds after the first price, just beyond the 900-second limit. Extending only the follow-up to 920 seconds found all four and produced +$13.23 on the full sample. The missing-price penalty under the original rule could instead bring the subtotal to −$163.70. This was an exploratory change after seeing the gaps.

**Treating a listed price as an accepted one.** Under the looser rule, 95 checked six-week cases made +$61.63 before data. A later report supported the original first limit in 61. The other 34 supplied +$37.92 of the total. If the preferred cover always failed and the next eligible alternative had to be used, the result was −$31.33. [Purchase stress tests](ledger/retail_stress.csv)

The slower archive cannot answer what happened in those gaps. The next study replays individual timestamps.

---

[Next · Three-league replay](timing.md) · [Back to the investigation](README.md)
