# What changes when size is visible?

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

An exchange shows how many shares are offered at a price. A sportsbook price history often leaves that out. Visible quantity gives the replay a stricter test. It still leaves open who got to buy first.

The strongest demonstration was a **three-outcome soccer market**. Home, draw and away settle on common terms, so exactly one of them happens. A complete set can be bought in either direction. YES on all three pays on one contract. NO on all three pays on two. At five shares a contract, a complete YES set returns $5 and a complete NO set returns $10. Even the positions eventually covered on all three outcomes lost **$47.50** in the delay model.

## Three prices and two deadlines

The study examined 19:00–20:00 UTC on 15 dates. It selected matches by identity, timing, rules and contract settings, then reconstructed offers from snapshots and price changes. The recordings come from several collectors for **one venue**. They describe different fixtures.

| Recording | Dates | Matches | Usable | At least one gap |
| --- | ---: | ---: | ---: | ---: |
| PMXT | 6 | 269 | 226 | 67 |
| AG6 | 4 | 158 | 128 | 43 |
| PendulumFlow V3 | 5 | 195 | 167 | 58 |
| **All** | **15** | **622** | **521** | **168** |

Use the first qualifying instant per match on the recorder clock. The three books must be unambiguous and two-sided, with a source age of at most five seconds, enough size for five shares each and a gain after historical fees. One signal preceded scheduled kickoff. That leaves **167** for the main comparison. A scheduled start is an imperfect proxy for the actual start of play.

**First deadline.** Send the three simulated orders together. Give each 100 ms of processing and travel. Model release at the next whole UTC second strictly after arrival in July and August and a full second after arrival in October. The [historical delay notice](sources.md) motivated this distinction. On the venue clock, require enough size at or below each submitted limit at release.

**Second deadline.** If only some purchases succeed, wait another 100 ms for their replies. Use prices now visible to set new limits on each missing side once. Repeat the same timing. Each side buys all five shares or none. The modeled order never changes the book.

| Result | Matches | YES sets | NO sets | Payout | At submitted limits | With every better price |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Covered on the first try | 57 | 21 | 36 | $465 | +$7.81 | +$9.62 |
| Covered after retry | 78 | 34 | 44 | $610 | −$55.32 | −$35.45 |
| Still exposed, using the scores | 30 | 16 | 14 | $115 | −$6.95 | −$2.05 |
| Bought nothing | 2 | 1 | 1 | $0 | $0.00 | $0.00 |
| **Total** | **167** | **72** | **95** | **$1,190** | **−$54.46** | **−$27.88** |

The initial quotes implied **+$29.53**. At submitted limits, purchases cost $1,244.46 and returned $1,190 at the recorded scores. A covered set pays the same whatever the score, so its payout follows from the direction alone. On the first try 21 YES sets at $5 and 36 NO sets at $10 return $465. Counting one winning contract per set would give $285.

The 30 uncovered positions hold some legs of a set and miss others. Their $115 is what the recorded scores paid. Across all possible scores they could have returned between $45 and $195. Allowing all outcomes takes the total from **−$124.46 to +$25.54**. At the actual scores 13 of 15 days lost money. The two matches that bought nothing are counted at zero. Totals use unrounded values.

A separate test used **227 other matches** during the same hours. Of 196 eligible matches, six showed a pregame gap before fees. None qualified after fees across 364,993 eligible times. A simulation offering prices in advance found no qualifying trade for 57 bids.

[Selection by recording](ledger/soccer_scope.csv) · [Settlement outcomes](ledger/soccer.csv) · [Pregame](ledger/pregame.csv) · [Standing orders](ledger/passive.csv) · [Soccer designs](protocols/soccer.md)

## From a snapshot to a full order book

The soccer test followed three earlier attempts to tell a true gap from a mismatch in timestamps.

1. **The same 20 matches, different clocks.** In a two-source soccer sample, carrying prices forward gave 14 first pregame gaps. Requiring observations within five seconds left one. Matching seconds left zero. [Clock comparisons](ledger/two_clocks.csv)
2. **Two sides of a single market.** A retrospective window contained **497,187 snapshot records across 15 categories**, from soccer to cricket, tennis, boxing and esports. Only 227,969 pairs aligned in the same 250 ms bin. At five shares and a 0.05 fee coefficient, 106 of 107 apparent buy gaps and 12 of 13 sell gaps had warning signs. Neither remaining exception repeated. Soccer supplied 425,137 records. Small categories cannot support their own performance conclusions. [Coverage by sport](ledger/binary_scope.csv) · [Size and fees](ledger/binary.csv)
3. **Different contracts on the same result.** In baseball, UFC, Counter-Strike and World Cup markets, 1,421 of 1,446 combinations were comparable. There were 118 positive runs. Two World Cup games accounted for 109. Among 115 starts matched to [full recordings](archive.md#full-hour-exchange-recordings), 76 still qualified at the same venue timestamp, 12 one second later and six after five seconds. The three UFC starts lacked matching full recordings. [Original combinations](ledger/snapshots.csv) · [Rechecks](ledger/recheck.csv)

## Crossing two venues

What if each side is bought at a different exchange? A second study compared Novig and ProphetX on the football and baseball feeds. Require decimal prices from 1.20 to 6, sizes of at least 100, four recent quotes and coherent opposing prices at each venue. The strict sample had **806** eligible games, including 119 NFL, 607 college football and 80 baseball.

Prices may already reflect a commission. The December model reverses an assumed earlier commission before applying replacement charges. Adding fees on top of it gave zero strict signals. The historical charge embedded in each price cannot be identified with certainty, so the comparison keeps multiple interpretations.

| Price and age rule | Games | First positives | Net | After half-cent reserve |
| --- | ---: | ---: | ---: | ---: |
| File prices unchanged, four within 5 s | 806 | 10 | +$4.39 | −$0.63 |
| December charges, four within 5 s | 806 | 2 | +$0.28 | −$0.71 |
| All assumed fees waived, four within 5 s | 806 | 42 | +$15.21 | −$5.83 |
| December charges, four within 60 s | 1,391 | 20 | +$8.42 | −$1.62 |
| December charges, only the chosen two within 5 s | 1,372 | 25 | +$15.99 | **+$3.40** |

**Take the positive result seriously.** For those 25 cases, carrying prices forward for 100 ms left 20 apparently intact. Five had just one side left, putting $223.85 at risk. None of the 11 later checkpoints through 60 seconds had two new supporting reports. A resting order may still be there without a new message. Only a real acknowledgment would settle the question.

[Fee scenarios](ledger/exchange_pairs.csv) · [Delay scenarios](ledger/exchange_waits.csv) · [How the price model changed](sources.md)

## Other directions worth checking

**Change which venue goes first.** In the earlier nine-game sportsbook comparison, the first opposite report between five and 60 seconds priced five cases in one direction and two in reverse. Buying DraftKings first gave +$8.56 with $201.64 in unresolved stakes. Buying FanDuel first gave −$3.69 with $402.26 unresolved. On 20 mixed sportsbook–exchange cases the [original price model](ledger/routes.csv) left $739.04 or $623.33 unresolved, depending on order. Those amounts measure potential exposure.

**Look outside team sports.** Five MMA fights on four card dates qualified in a wider set of books. At the next observation four remained favorable and all five together gave +$4.02 after the reserve. Three prices were unchanged. Only two fights could be checked six hours later, totaling −$2.21. The appealing short result depends on very few dates and the available venues. [MMA comparisons](ledger/mma.csv)

A different venue or a faster clock can change the screen dramatically. The [NBA study](basketball.md) tests what happens if the venue has no added hold and the software can respond in milliseconds.

---

[Next · NBA order replay](basketball.md) · [Back to the investigation](README.md)
