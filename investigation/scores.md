# What a two-ticket search misses

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

**The cleanest exception was a hockey game.** Four prices could collectively cover every possible final score. Throw away any one of the four and some score loses. The prices coexisted for 22 milliseconds. The market had a one-second order delay.

## The four-ticket hockey case

Vegas at Montreal, December 8, 2026. Assume all claims settle on the same official final score including overtime and any shootout. A winning share returns $1.

| Claim | Price before fees | Displayed shares |
| --- | ---: | ---: |
| Vegas wins by at least two | $0.230 | 85 |
| Montreal wins by at least two | $0.014 | 375 |
| At most seven goals | $0.390 | 100 |
| At least nine goals | $0.140 | 75 |

The totals cover every result except **eight goals**. When the total is eight, the winning margin must be even. The game cannot end tied under the assumed rule, so somebody wins by at least two.

![Example scores for nine combinations of margin and total. Eight goals with a one-goal margin is impossible. All other reachable cells pay one or two claims.](figures/montreal.svg)

A 4–4 tie would break the proof. So would grading a total at the end of regulation and the other tickets after overtime. The rule matters as much as the price.

**From proof to simulated purchases.** The cheapest share costs 1.4 cents. At least 72 are needed for a $1 purchase. Taking 72 of each costs $57.71 including modeled fees and pays at least $72 if all four go through. Reserving $0.36 leaves **+$13.93**. See [the exact arithmetic](certificates.py).

| Same four original limits, 5 ms of extra travel | Shares acquired in full on | Minimum simulated result |
| --- | ---: | ---: |
| No venue hold | 4 of 4 | +$13.93 |
| Recorded one-second hold | 1 of 4 | −$1.42 |
| Same hold, then one attempt to repair missing sides | 3 of 4 | −$72.84 |

The last row shows how a second attempt can increase exposure. This is a worst-case payoff on the acquired claims, before asking which team won. [All hockey variants](ledger/hockey.csv) · [Hockey design](protocols/scores.md)

## Did that pattern recur?

The wider search allowed fractional portfolios with any number of eligible purchases, requiring at least five displayed shares at each quoted price. It screened full-game winners, spreads and totals for a positive minimum after modeled charges and the half-cent allowance. This is deliberately generous about splitting and minimum order size.

| Sample | Price states | States with quotes | Games with a qualifying pair | Extra games needing more claims |
| --- | ---: | ---: | ---: | ---: |
| NBA, 115 games | 13,716,680 | 13,716,570 | 50 | 0 |
| NBA, 62 other games | 7,291,361 | 7,291,284 | 23 | 0 |
| NHL, 75 games | 1,367,232 | 1,366,478 | 0 | **2** |

[22,375,273 states](ledger/states.csv) include 941 empty intervals. We start a new interval when the eligible price state changes, including expiration. Only 18 intervals, together lasting **1,126 ms**, offered a profitable combination beyond pairs. These were Vegas–Montreal and Colorado–New York Rangers. The NBA pair counts are larger than the [purchase experiment](basketball.md) because a fractional position can qualify before applying integer quantities and minimum spending.

A related check used the current score to remove impossible future results. Requiring a later, distinct play report to confirm a score increase eliminated all apparently certain single claims at an assumed 60-second reporting delay. The three remaining hockey pairs lost $4.21 in the simulation. The [scoreboard design](protocols/scores.md) explains the timing assumptions.

## How to check infinitely many scores

Let `m` be home score minus away score and `t` the total. Recover the scores as `(t + m) / 2` and `(t − m) / 2`. This gives three tests for the no-tie case.

- The margin is nonzero.
- The total is at least the absolute margin.
- Both numbers are even or both are odd.

Cut the margin and total axes at the listed half-lines. Every score in one rectangle pays exactly the same claims. For each parity use the feasible margin closest to zero and the smallest compatible total. If this total is too large for the rectangle, moving farther from zero cannot help. This handles open-ended ranges without guessing a maximum score. The [integer search](scores.py) prints one example score for every reachable rectangle.

**Can the search rule out every possible mix of stakes?** Assign nonnegative weights to legal cells summing to one. If each claim’s weighted payout is at most its effective cost, the same holds for any nonnegative combination. A combination paying strictly more than cost everywhere would contradict that average. These weights are a mathematical certificate. They need no forecasting interpretation.

The [fast test](score_constraints.py) converts threshold prices into bounds on cumulative weights. It checks whether incompatible sets of scores require more than one unit of weight. An [independent network-flow solver](score_flow.py) tests whether a legal joint distribution can fit the bounds. They agreed on [3,900 synthetic price configurations](../tests/test_score_search.py). The [fraction checker](certificates.py) verifies the four-claim example and rules out each three-claim subset with exact arithmetic. These small examples are reproducible without exchange recordings.

## Whole lines and football ties

The separate sportsbook calculation explicitly allows refunds and draws. It considered [2,067,214 game snapshots](ledger/ticket_search.csv) and evaluated every relevant integer score class. With a half-cent allowance and 5% gross cap, [398 games](ledger/score_tests.csv) qualified on an ordinary same-line cover and 403 on the wider search. The initial version excluded hockey and football winner bets. The following tests add specific settlement assumptions.

In one college basketball example, a $52.25 ticket on UMass Lowell −1 returned $102.01 if the team won by at least two. A $24.63 ticket on Marist +1½ returned $49.75, and $23.12 on Marist to win returned $52.25. If Lowell won by one, its ticket was refunded and the spread paid $49.75. If Marist won, both Marist tickets paid. All outcomes returned at least $102, leaving **$1.49** after the allowance. The half-line code above does not handle a push.

For NFL games, assume both winner tickets refund on a tie. A small underdog spread can then supply the missing profit. The price test required all three offers to qualify again with updated timestamps and froze amounts at confirmation.

| Test | At confirmation | At the next scan | Games with all next prices |
| --- | ---: | ---: | ---: |
| First seven games | +$4.91 | +$4.91 | 7 of 7 |
| Separate test on 120 scheduled NFL games | +$11.25 | **−$6.60** | 14 of 16 |

The second sample used separate games from the original rule search, with coverage overlapping the earlier retail panel. Giving the two missing games their entire original margin still leaves −$5.88. Even dropping the worst known loss leaves −$0.51. An idealized buyer able to obtain all three prices together or skip entirely would have made $6.83 on ten decisions. The records cannot establish that ability.

[All repricing times](ledger/ticket_prices.csv) · [Original tests and reserved sample](protocols/scores.md) · [Sources and settlement assumptions](sources.md)

---

[Next · Baseball lineup and grading audit](lineups.md) · [Back to the investigation](README.md)
