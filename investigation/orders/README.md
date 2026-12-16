# NBA decision files

[What a second attempt costs](../basketball.md) · [Where the evidence came from](../sources.md#exchange-books-and-prices) · [Evidence tables](../ledger/README.md)

Start with [the Lakers–Spurs example](../basketball.md#one-game-two-failures). In one signal, there were too few contracts. In the next, the price changed. The four tables here let you follow every order behind those two results and the other 20 signals.

The [NBA rule](../basketball.md#the-repeat-test) buys the cheaper side first. A *cover* is a second contract that guarantees at least one payout together with the first. It can still cost enough to lock in a loss. The replay assumes five milliseconds of travel each way.

Every order here is simulated. The original market recordings stay outside the repository. The files let you check how the simulator handled these 22 signals, including the three that never opened. They cannot show whether the recorder missed other opportunities.

| File | One row per | What it shows |
| --- | --- | --- |
| [signals.csv](signals.csv) | Selected signal, 22 rows | The two starting contracts, quantity, fee rate, starting limits and final score |
| [offers.csv](offers.csv) | Eligible cover at a decision, 172 rows | What the recorder had received when each cover was chosen |
| [attempts.csv](attempts.csv) | Simulated order, 49 rows including failures | What the venue's book showed when each order arrived |
| [results.csv](results.csv) | Signal, 22 rows | The reference answer from the saved simulation, used only for checking |

## All 22 decisions

The 22 signals led to **49 simulated orders**. Three opening orders failed. The 12 positions covered on the first try earned **+$1.112613** together. The seven that took two or three tries lost **$3.1465413** together. Net after fees and the reserve was **−$2.0339283**.

*Price* means the ask exceeded the submitted limit. *Size* means too few shares were available at the best price. A substitute covers the position at a different line. Cover prices are dollars per share. The last column is the result for the full position.

| Signal | Game | Axis × shares | Path | Cover | Net ($) |
| --- | --- | --- | --- | --- | ---: |
| S01 | 2026-11-02 OKC @ CLE | margin × 5 | First try | Try 1, original at 0.64 | +0.012125 |
| S02 | 2026-11-09 LAL @ ATL | margin × 5 | First try | Try 1, original at 0.65 | +0.013725 |
| S03 | 2026-11-09 LAL @ ATL | margin × 25 | Opening missed: size | — | 0 |
| S04 | 2026-11-09 MEM @ TOR | margin × 5 | Retry after price, price | Try 3, substitute at 0.63 | −0.192175 |
| S05 | 2026-11-09 MEM @ TOR | margin × 12 | First try | Try 1, original at 0.89 | +0.07212 |
| S06 | 2026-11-09 MEM @ TOR | total × 5 | First try | Try 1, original at 0.5 | +0.000225 |
| S07 | 2026-11-16 ORL @ BOS | total × 5 | Opening missed: price | — | 0 |
| S08 | 2026-11-16 ORL @ BOS | total × 5 | First try | Try 1, original at 0.54 | +0.001625 |
| S09 | 2026-11-16 CHI @ CLE | total × 15 | First try | Try 1, original at 0.9 | +0.258675 |
| S10 | 2026-11-22 DAL @ UTA | total × 5 | First try | Try 1, original at 0.75 | +0.035225 |
| S11 | 2026-11-22 DAL @ UTA | total × 5 | Retry after price | Try 2, substitute at 0.77 | −0.62455 |
| S12 | 2026-11-23 MIL @ TOR | total × 5 | First try | Try 1, original at 0.59 | +0.106925 |
| S13 | 2026-11-23 MIL @ TOR | margin × 5 | First try | Try 1, original at 0.7 | +0.228225 |
| S14 | 2026-11-24 DAL @ DEN | total × 7 | First try | Try 1, original at 0.81 | +0.14651 |
| S15 | 2026-11-25 SAS @ POR | total × 5 | First try | Try 1, original at 0.51 | +0.15125 |
| S16 | 2026-11-27 LAL @ SAS | total × 7 | Retry after size | Try 2, substitute at 0.929 | −0.6774425 |
| S17 | 2026-11-27 LAL @ SAS | margin × 5 | Retry after price | Try 2, substitute at 0.86 | −0.958575 |
| S18 | 2026-12-01 UTA @ GSW | total × 6 | Retry after size | Try 2, original at 0.79 | −0.00594 |
| S19 | 2026-12-01 UTA @ GSW | total × 15 | First try | Try 1, original at 0.912 | +0.085983 |
| S20 | 2026-12-10 UTA @ LAL | total × 8 | Retry after price | Try 2, substitute at 0.918 | −0.4744588 |
| S21 | 2026-12-10 HOU @ LAC | margin × 5 | Opening missed: price | — | 0 |
| S22 | 2026-12-10 HOU @ LAC | margin × 8 | Retry after price | Try 2, original at 0.87 | −0.2134 |

Of the 27 cover orders, six missed on price and two missed on size. That makes eight failed attempts on seven positions because S04 missed twice. Five of those seven positions eventually used a substitute.

[Trace S16 and S17 by hand](../basketball.md#check-a-decision-by-hand) · [Browse all 172 eligible offers](offers.csv) · [Inspect the 49 attempts](attempts.csv)

## Run the replay

Run these from the repository root with Python 3.9 or later. Only the standard library is needed.

```sh
python3 -m investigation.nba
python3 -m investigation.nba --signal S16
python3 -m investigation.decisions
```

The first command replays all 22 signals from `signals.csv`, `offers.csv` and `attempts.csv` and compares each outcome with `results.csv`. The second traces a single signal. The third generates the table above. The replay never reads `results.csv` to make a choice.

## File format

- Comma-separated with one header row and LF line endings.
- Numbers use plain decimal notation. Prices match the venue's quoted precision, normally multiples of 0.001.
- Times are whole milliseconds from the first decision on the recorder clock. I used the same timestamp as zero on the venue clock, with no correction for clock skew.
- Contracts are local integer keys, stable within one game. They carry no exchange or account identifiers.
- Flags are 0 or 1. A blank cell means the value does not apply.

## Column dictionary

### signals.csv

| Column | Meaning |
| --- | --- |
| `signal` | Key from S01 to S22, ordered by day, then hour, then trigger time, then game |
| `game` | Public fixture name such as `nba-lal-sas-2026-11-27` |
| `day` | Game night in Eastern time as YYYY-MM-DD, matching [nba_dates.csv](../ledger/nba_dates.csv) |
| `panel` | `east` for the 9–10 p.m. Eastern window or `late` for midnight–1 a.m. Eastern on the following calendar date |
| `axis` | `margin` for home points minus away points or `total` for both teams' points |
| `quantity` | Whole shares bought on each leg |
| `rate` | Fee coefficient applied to both legs |
| `a` | Contract key that pays $1 if the axis value finishes strictly above `a_line` |
| `a_line` | Line for `a` |
| `a_limit` | Best offer for `a` at discovery and its submitted limit if it opens |
| `b` | Contract key that pays $1 if the axis value finishes strictly below `b_line` |
| `b_line` | Line for `b` |
| `b_limit` | Best offer for `b` at discovery and its submitted limit if it opens |
| `home` | Home team's final points, used only to grade after every choice is fixed |
| `away` | Away team's final points, used the same way |

Every row has `a_line` below `b_line`, so at least one of the pair pays at any final score. Both pay when the final value falls strictly between the two lines. A margin line of zero is an outright winner contract, and NBA games cannot end level. Other lines are half points.

The opening side is the one with the lower limit, with ties going to the lower contract key.

### offers.csv

| Column | Meaning |
| --- | --- |
| `signal` | Signal key |
| `decision_ms` | Time of a cover decision on the recorder clock |
| `contract` | Key of an eligible cover |
| `line` | That contract's line |
| `price` | Its best offer as received by the recorder |

An eligible cover is a contract in the same game and on the same axis, pointing in the opposite direction from the opening, whose line still guarantees a payout with the opening leg. The original other leg appears whenever it qualifies. A row exists only if the quote passed the freshness, quality, quantity and $1 minimum checks. Rows are sorted by signal, decision time and contract. A decision can have several offers or none.

### attempts.csv

| Column | Meaning |
| --- | --- |
| `signal` | Signal key |
| `slot` | 0 for the opening order, 1 to 8 for cover attempts, in ascending order |
| `contract` | Key of the contract ordered |
| `decision_ms` | When the order was chosen, always `arrival_ms − 5` |
| `arrival_ms` | Milliseconds from that shared zero. Only venue events timestamped at or before arrival enter the fill check. |
| `limit` | Submitted price limit |
| `book` | `valid` if the venue's quote at arrival passed the quality checks. Otherwise the reason it failed, one of `no_quote`, `stale`, `tied` or `book` |
| `ask` | Venue's best offer at arrival. Blank unless `book` is `valid` |
| `depth` | Whole shares at that best offer, rounded down and capped at the signal's quantity. Zero means none. Blank unless `book` is `valid` |

Each row is an order the simulation actually submitted, including failures. The file has no fill column because the fill follows from the other fields.

### results.csv

| Column | Meaning |
| --- | --- |
| `signal` | Signal key |
| `opened` | 1 if the opening order filled |
| `covered` | 1 if a cover filled |
| `slot` | Attempt on which the cover filled, or 0 if no cover filled |
| `alternate` | 1 if the cover used a contract other than the signal's original other leg |
| `spent` | Dollars paid for the filled legs at the submitted limits, fees included and reserve excluded |
| `net` | Guaranteed payout minus `spent` minus the reserve, to 10 decimal places |

## How the simulation decides

**Timing.** Each message takes 5 ms each way.

| Event | Time |
| --- | ---: |
| Opening order chosen | 0 ms |
| Opening order reaches the venue | 5 ms |
| Acknowledgment returns and the first cover is chosen | 10 ms |
| First cover reaches the venue | 15 ms |
| Refusal returns, followed by a 25 ms wait | 20–45 ms |
| Second cover chosen | 45 ms |

After a refused order the next decision comes 35 ms later. If a decision finds no eligible offer, no order is sent and the simulation looks again 25 ms later. That still uses one of the eight attempts, so slot numbers in `attempts.csv` can skip. No cover decision falls later than 255 ms.

**Two clocks.** The cover is chosen from what the recorder had **received** by the decision time, which is `offers.csv`. Whether the order fills depends on the venue's own event sequence at arrival, which is `attempts.csv`. A venue event can have happened before an order arrived but reached the recorder afterward. It affects the simulated fill without informing the earlier decision. Neither shows that a real customer could have bought at that price.

**All or nothing.** An order fills only when `book` is `valid`, `ask` is at or below `limit` and `depth` equals the full quantity. There are no partial fills, queue positions, competing buyers or venue holds. A failure with `ask` above `limit` is a price failure. A failure with `depth` below the quantity is a size failure. Both can happen together.

**Cover choice.** At each cover decision the simulation takes the cheapest row in `offers.csv`, with ties going to the lower contract key, and submits that price as the limit. It buys even if this locks in a loss.

**Money.** Every filled leg costs `p + rate × p × (1 − p)` per share at its submitted limit `p`. A reserve of `0.005 × quantity` is charged once when the opening fills. A covered position pays at least `quantity` dollars. An opening left without cover pays nothing. A signal that never opens has zero cost and zero net.

## Trace a signal by hand

1. Find the row in `signals.csv`. Note the quantity, the rate and which limit is lower.
2. Find slot 0 in `attempts.csv`. Check that its contract and limit match the cheaper side and apply the fill rule.
3. For each later slot, list the `offers.csv` rows at the same `decision_ms`. The submitted contract should be the cheapest of them, and the limit should equal its price.
4. Apply the fill rule to each cover row until one fills.
5. Price the filled legs, add them and subtract the reserve from the guaranteed payout. Compare with `net` in `results.csv`.

The [worked example in the chapter](../basketball.md#check-a-decision-by-hand) carries out these steps with the fees for the two November 27 signals, S16 and S17.

## Totals to reconcile

| Group in `results.csv` | Signals | Sum of `net` |
| --- | ---: | ---: |
| Covered on the first attempt, `slot` = 1 | 12 | +1.1126130 |
| Covered after a retry, `slot` of 2 or 3 | 7 | −3.1465413 |
| Never opened, `opened` = 0 | 3 | 0 |
| **All** | **22** | **−2.0339283** |

The same totals appear in the published tables.

- `spent` sums to 134.3689283, the `paid` value in the 5 ms cheaper-first reserved row of [basketball.csv](../ledger/basketball.csv).
- Grouped by `panel`, `net` sums to −0.087855 for `east` and −1.946073 for `late`.
- Grouped by `day`, `net` matches the `cheap` rows of [nba_dates.csv](../ledger/nba_dates.csv).
- Grouped by `slot`, counts and sums match the 5 ms rows of [retries.csv](../ledger/retries.csv).
- `alternate` sums to 5.
- Graded with `home` and `away`, every covered pair pays at least once and none pays twice, for a payout of $133 as in [nba_scores.csv](../ledger/nba_scores.csv).

The replay flags a mismatch on the affected signal if a submitted limit or fill no longer agrees with the inputs.

## What these files can and cannot show

A reader can verify the arithmetic of every cost, fee, reserve and net, the timing of every order, the fill outcome given the recorded venue book, the choice of the cheapest listed cover and the grading at the final scores.

A reader cannot verify that `offers.csv` lists every eligible offer. Quality filtering happened upstream, so a missing offer cannot be told apart from a filtered one. The venue prices and sizes come from reconstructed recordings that are not included. The files also cannot show that these were the first qualifying signals, or that any real order would have filled.

## Source, license and changes

> pendulumflow, *Polymarket Orderbook Archive*, [V3.1 format](https://archive.pendulumflow.com/formats/v3.1), [archive.pendulumflow.com](https://archive.pendulumflow.com/), accessed December 15, 2026 UTC. Licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). See the [collector's credits and terms](https://archive.pendulumflow.com/credits).

These files are adapted from that material. The study filtered the recordings to the selected games and hours, separated recorder and venue times, matched contracts to the public catalog and applied the quote quality and size checks. It then replaced exchange identifiers with local keys, converted times to milliseconds from each signal's first decision and kept only the offers at cover decisions and the relevant venue price and capped size at simulated arrivals. Simulated outcomes and public final scores were added. No raw messages, account data or participant data are included.

These extracts are shared under the source’s CC BY-NC 4.0 terms. Full attribution for every source appears in [Where the evidence came from](../sources.md#exchange-books-and-prices).

---

[Back to the NBA replay](../basketball.md) · [Reproduction guide](../replication.md)
