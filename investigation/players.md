# The NFL clue that started the study

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

A receiver either finishes with 49 yards or fewer, or reaches 50. One book might list **under 49½ yards** while another lists **50 or more**. Those two descriptions cover every yardage total. A comparison based only on identical market names can miss the pair entirely.

The first study looked for such crossings in 2025 NFL player markets. It found a much stronger pattern in **receptions**. Following that clue into a new season revealed how much the reporting process could change the result.

## How many cases survived a change of market?

The [archive](ledger/versions.csv) contained 194 published file versions with 164 distinct file hashes. Adding version lengths gives 9,920,956 rows, including repeated files. The original regular-season receiving-yard comparison used 86 collection times and 268 games. The matching rules require the same fixture, player, statistic, observation batch and compatible thresholds at different books.

| Statistic | Comparable player-games | First positive | Using only ordinary lines | Added by milestones |
| --- | ---: | ---: | ---: | ---: |
| Receiving yards | 2,758 | 31 | 1 | 30 |
| Rushing yards | 1,292 | 27 | 11 | 16 |
| Receptions | 2,657 | **263** | **185** | 78 |
| Passing yards | 453 | 3 | 0 | 3 |

Each count keeps the first positive observation per player and game, before costs. A milestone is a listing such as “50 or more.” The passing-yard milestones used a different label type. The eligible populations differ by market.

**Concentration.** A single book, bet365, appeared in 256 of the 263 reception pairs. Removing it and repeating the search left nine. This new search can pick different prices in the same game.

**Conflicting prices.** When ordinary and milestone prices disagreed on the same threshold, the original filter discarded the conflicting side. Isolating ordinary lines instead raised the count from 185 to 249. Requiring both ordinary sides at the under book to survive cut it to 146.

**Mixing times deliberately.** Replacing the reception under with its previous batch in 3,934 matched comparisons created 23 new gaps and erased 11. The median time shift was nearly a day. This diagnostic shows that a timing mismatch can manufacture a signal. It cannot estimate the actual age of a listed price.

[All filters](ledger/player_markets.csv) · [Shifted batches](ledger/stale.csv) · [Study designs](protocols/players.md)

## Did it hold up later in the season?

Two different questions led to different answers.

**Same line, different time.** For ordinary thresholds available at all three books in both windows, compare the first capture more than 48 hours out with the last one within 24 hours. Among 316 matched reception lines, 25 were positive early and seven late. Just two were positive at both checks. Interceptions gave 22 early and six late in 139 matched lines. Knowing which lines would be available later makes this a retrospective comparison.

**Pick a rule, then advance the calendar.** Compare 11 statistics in two time windows. Rank the 22 choices on the first nine weeks by dollars remaining after an assumed $1 cost for each $100 pair. Freeze the winner. Keep the first cent-rounded pair clearing that cost per player-game, with no requirement that its line be listed later.

The winner was **receptions within 24 hours**. In weeks 10–18, 22 of 1,063 comparable player-games in 17 different games qualified. At the file prices they returned a modeled **+$26.03** on $2,200 after the cost. This positive result largely follows from selecting gaps above cost. Season-wide summaries had already been seen.

| Change after buying the first side | bet365 first | bet365 second |
| --- | ---: | ---: |
| Both prices stand | +$26.03 | +$26.03 |
| Make every second price five American odds points worse | −$17.59 | −$20.19 |
| Lose the first stake when the worst single second order fails | −$31.93 | −$38.77 |
| In that stress test use the third book as a backup, taking the worst single case | +$14.26 | +$3.05 |

Five points means a move such as +135 to +130. Its frequency is unknown. The scenarios test sensitivity to a price change or a failed purchase.

[Matched lines](ledger/player_pairs.csv) · [Every rule in both periods](ledger/player_history.csv) · [Cost and refusal tests, in cents](ledger/player_stress.csv)

## The 172.9 million NFL records

The 2026 update archive answered a different question. How often did the two prices appear close together in time? The study checked **172,918,661 source records** on October 4, 8 and 18 UTC. It looked at late receptions and early quarterback interceptions, with gross returns above 1% and no more than 5%.

| Date and market | Carry prices forward | Two recent prices | All four recent and consistent |
| --- | ---: | ---: | ---: |
| Oct 4, receptions | 26 / 176 | 8 / 169 | 0 / 35 |
| Oct 8, receptions | 3 / 14 | 1 / 14 | 0 / 5 |
| Oct 8, interceptions | 4 / 27 | 1 / 27 | 0 / 14 |
| Oct 18, receptions | 27 / 164 | 5 / 160 | 1 / 55 |
| Oct 18, interceptions | 0 / 2 | 0 / 0 | 0 / 0 |

Each cell gives qualifying player-games over comparable player-games. Each rule searches independently. Recent means within five seconds. The last column also checks the opposite price at both books. October 4 had no eligible early interceptions.

The two-price rule found **15 distinct player-games in 12 games**. All involved bet365. Twelve repeated an unchanged over. Two had conflicts between listings. One survived the four-price test. At 5, 15, 30 and 60 seconds, **none** had fresh reports for both chosen sides in the preceding five seconds. One case reached kickoff before the full minute elapsed. Missing updates do not establish that the offer disappeared.

[Daily aggregates, including zero cells](ledger/player_clocks.csv) · [Restricted archive access](sources.md)

## Short comparisons outside football

Three NBA games gave one positive comparison among 186 made-three observations. Three NHL games gave two among 230 shots-on-goal comparisons. Neither sample included bet365. The MLB strikeout files contained 47,134 rows across 23 providers. The price filters retained 2,408 complete quotes from eight books across 330 pitcher-games. **Zero** eligible book pairs shared an identical closing timestamp on the same player, game and line. The simultaneous rate is unknown.

[Basketball and hockey](ledger/player_samples.csv) · [Baseball timing tolerances](ledger/strikeouts.csv)

---

[Next · Twelve competitions](retail.md) · [Back to the investigation](README.md)
