# Inside the investigation

[The second price](../README.md) · [Methods](methods.md) · [Data sources](sources.md) · [Evidence tables](ledger/README.md) · [Reproduction guide](replication.md)

A pair of prices can promise the same payout whichever side wins. The hard question is what happens **between the first purchase and the second**. Each study below tests a different way the apparent profit might survive.

## Three places to start

| If you have time for one example | What to look for |
| --- | --- |
| [Vegas at Montreal](scores.md#the-four-ticket-hockey-case) | A four-ticket payoff proof. Eight total goals and a one-goal margin cannot happen together. |
| [The NBA replication](basketball.md) | A rule selected on 115 games, then used on 62 different games. Every opening was covered at the assumed five-millisecond delay. The net was negative. |
| [The best billing month](costs.md) | A search that deliberately favors the strategy. Even with hindsight, its best $100 month could absorb about 22 more cents per $100 of payout. |

## The research record

| Research question | Study | Evidence to inspect |
| --- | --- | --- |
| How much of each archive entered the tests? | [Source files, exclusions and overlaps](archive.md) | [127 SmartStake files](ledger/files.csv) · [22 exchange hours](ledger/recordings.csv) |
| Did the first NFL signal repeat? | [Player thresholds, timing and repeated messages](players.md) | [Matched early and late lines](ledger/player_pairs.csv) |
| Which sports produced a price gap? | [Periodic scans across 12 competitions](retail.md) | [Every competition and window](ledger/competitions.csv) |
| Were both prices still there? | [College football, NFL and MLB replay](timing.md) | [972 rule-specific decisions](ledger/alerts.csv) |
| Did a single snapshot hide changes? | [Baseball case study](../docs/baseball.md) | [12 game histories](../cases/README.md) · [810,060 messages](../evidence/README.md) |
| What would pay for the data? | [Billing dates, adverse refunds, scale and a free allowance](costs.md) | [Monthly choices](ledger/subscriptions.csv) · [Doubled stakes](ledger/scaling.csv) |
| What if we used exchanges? | [Novig and ProphetX, soccer, standing orders and other sports](exchanges.md) | [Three-way outcomes](ledger/soccer.csv) |
| What if we bought the cheaper side first? | [Basketball and the cost of retries](basketball.md) | [Order and delay comparisons](ledger/basketball.csv) |
| Did anyone get both sides? | [Completed purchases, unequal sizes and a $36,511 exception](receipts.md) | [Matched pairs](ledger/balanced.csv) · [Temporary exposure](ledger/timing_risk.csv) |
| Did searching only for pairs miss a better portfolio? | [NFL ties, NHL parity and all-score tests](scores.md) | [Football prices](ledger/ticket_prices.csv) · [Exchange states](ledger/states.csv) |
| Could news predict a move? | [Baseball lineups and an independent check of recorded results](lineups.md) | [Date offsets](ledger/grade_dates.csv) |
| Would faster hardware rescue the strategy? | [One pass on an M1 Pro](compute.md) | [Hourly work and queue times](ledger/benchmark.csv) |

## What counts as evidence

**Recorded** means a source contains a price, a message, a published trade or a score. The source can still be incomplete or wrong. **Simulated** means the study applied an assumed rule for timing, quantity, fees or acceptance. **Inferred** means a judgment about causes or whether to fund a system.

Read the [66 original research designs](protocols/README.md) in study order. The [methods chapter](methods.md) explains what was selected with hindsight, which games were held apart, and what would change the decision. Each chapter links to its numerical evidence. The [replication guide](replication.md) says which results can be rebuilt from source and which can be checked only from summaries.

[Return to the main results](../README.md)
