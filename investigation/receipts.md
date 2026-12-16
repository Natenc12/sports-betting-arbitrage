# Did anyone actually buy both sides?

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

**Yes.** The recorded purchases show that some traders completed profitable pairs. They also show why counting wins alone is misleading. Of 47 matched address–signal pairs, **43 had a positive minimum payoff** after the recorded fees. The four other pairs outweighed them.

## How a purchase qualified

For each [NBA signal](basketball.md), take the two named contracts, quantities and price limits. Look for initiating purchases published **more than 5 ms and at most 255 ms after discovery**, confirmed against the separate settlement record. Each side had to meet its own size and price test. Keep every qualifying purchase by the same address. Triggers were spaced far enough apart that one purchase could never serve two alerts.

| Publication clock | Original games | Separate games |
| --- | ---: | ---: |
| Signals with transaction coverage | 84 of 87 | 22 of 22 |
| Signals with a qualifying buyer of both | 33 | 10 |
| Games with such a buyer | 17 | 7 |
| Address–signal pairs | 37 | 10 |
| Positive minima | 35 | 8 |
| Minimums summed separately | −$36.00 | −$6.48 |
| Net on the recorded final scores | −$23.01 | +$6.77 |

One alert can have multiple buyers. An address can appear more than once. Each of these 47 matches happened to contain exactly one buy on each side. Totals use unrounded values. Using the collector timestamp instead gave 36 and ten matches, respectively.

The records also contain **188** one-sided address–signal combinations, 137 and 51 in the two groups. These could be deliberate wagers or positions covered elsewhere. Failed requests are invisible. Neither 33/84 nor 10/22 estimates the probability of getting both orders filled.

[Purchase filters and timing](protocols/receipts.md) · [Both clocks](ledger/purchases.csv) · [Recorded sources](sources.md)

## Which part was profitable?

Imagine buying ten shares on one side and six on the other. At least six can pay. You still have to pay for the other four, and all four could lose. We can measure how much this matters by trimming the larger side back to six shares, reducing its cost and fees proportionally.

| Quantities as bought | Pairs | Positive | Sum of minimums | Trim the excess in hindsight |
| --- | ---: | ---: | ---: | ---: |
| Equal | 35 | 35 | +$9.77 | +$9.77 |
| Unequal | 12 | 8 | −$52.24 | +$8.72 |
| **All** | **47** | **43** | **−$42.48** | **+$18.48** |

Under proportional trimming **all 47** would be positive. An [exact optimization](matched_core.py) checks the best result possible from fractions of the recorded purchases against an independent upper bound. Here it equals the trim. An order for a smaller quantity could have received a different price or no fill at all.

[Sizes and dollar totals](ledger/quantities.csv) · [First buyer and all buyers](ledger/balanced.csv)

## One score per game

Two buyers in the same game can have different worst outcomes. Their individual minima therefore give a lower bound. For example, suppose home shares cost 48 cents, away shares cost 49 cents, one side pays $1 and there are no fees.

| Hypothetical buyer | Home shares | Away shares | Home wins | Away wins |
| --- | ---: | ---: | ---: | ---: |
| A | 100 | 60 | +$22.60 | −$17.40 |
| B | 50 | 90 | −$18.10 | +$21.90 |
| Combined | 150 | 150 | **+$4.50** | **+$4.50** |

Adding the two individual minima gives −$35.50. That cannot happen here. Both buyers face the same final score.

A follow-up check grouped the actual matched purchases by game and recomputed their joint payoff over every possible untied score. Two independently implemented algorithms agreed. Each price and quantity stayed as recorded.

| Question about these purchases | Result |
| --- | ---: |
| Sum of each pair’s own minimum | −$42.475425 |
| Lowest total consistent with one final score per game | **−$41.994655** |
| Net at the recorded final scores | −$16.238107 |

The extra constraint helped by about 48 cents. Grouping only the purchases of each address within each game changed nothing. The entire difference came from pooling different buyers at the same signal. No individual buyer gained that protection. These amounts describe the selected buys under the study’s settlement rules. External hedges, prior inventory, later sales and other accounts are unknown. The calculation does not estimate anyone's overall profit.

[Grouped calculations](ledger/common_scores.csv) · [Score enumeration](positions.py) · [Run the hypothetical example](../tests/test_positions.py)

## Could the replay have received their prices?

Replace the ten successful pairs in the repeat test with the first qualifying buyers’ prices and proportional fees at the simulated sizes. Keep the other 12 simulations. This gives us someone else’s place in line after learning that their orders went through.

- The [5 ms result](basketball.md#the-repeat-test) improves from −$2.03 to **−$0.05**.
- Giving every available price improvement on the other 12 as well brings it to **+$0.57**.
- Two signals in one game account for nearly the entire first change. They went from a simulated −$1.64 to a hypothetical +$0.34.

[Price substitution test](ledger/substitutions.csv)

## The $36,511 counterexample

The longer horizon offered a more serious challenge. Count buys and sales, including trades that supplied liquidity. In 108 original games with full-game transaction coverage, select addresses active on at least two of the first eight dates with a positive minimum net after the reserve. This selected **233**. On the next twelve dates, **143** returned, **13** finished positive and **four** stayed positive when their best game and best date were removed separately. These four contributed +$96.51. We knew their identities only after seeing those results.

In **61 different games** with transaction coverage, those four made 94 trades. Together they finished at **−$68.54** after the reserve. None passed both removal checks. The two sets of games overlap in calendar time.

Looking again at the 233 in the 12 of those 61 games after the selection cutoff, 110 returned, 26 finished positive and **four different addresses** passed the removal checks. Those four had **+$36,511.27** in combined minimum net proceeds. These four traded in six of the 12 games. The whole group of 233 had a summed minimum of −$3,764.64 in the 12 games. That difference led to three further checks.

| Check | What it showed |
| --- | --- |
| Concentration | One address supplied **$36,421.01**. Across both groups of games after selection, the four earned +$11,120.50 in minimum proceeds. Removing their best game gave −$22,671.89. |
| Time needed | Even keeping any fractions of the 31 trades with hindsight, no profitable covered combination fit inside 30 seconds on the recorded block clock. Within five minutes the maximum was **$0.28** before the extra reserve. |
| Interim exposure | The largest position ended with at least +$34,568.19 before the reserve. Earlier it could have lost **$49,845.17** on these trades. Its first and last trades were 7,401 seconds apart. Giving the play log a ten-second head start left that peak risk unchanged. |

Ending with a profit on every possible score is consistent with having carried considerable risk while the price moved. The records cannot establish the traders' intent. Selection after seeing outcomes also makes the $36,511 an unsafe basis for forecasting returns.

[Initial selection](ledger/selection.csv) · [Return on different games](ledger/participants.csv) · [Concentration](ledger/concentration.csv) · [Time bounds](ledger/exposure.csv) · [Interim risk](ledger/timing_risk.csv)

---

[Next · All-score portfolios](scores.md) · [Back to the investigation](README.md)
