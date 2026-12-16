# MLB data and attribution

[Full investigation](../README.md) · [MLB study](../docs/baseball.md) · [Game pages](../cases/README.md) · [Methods](../docs/README.md) · [Column guide](#reading-the-files)

For a first look, compare the [ten checkpoints](checkpoints.csv) with [the first later report for each price](next.csv). The [full ledger](intervals.csv) shows the changes between those snapshots.

## Price records

SmartStake (2026). [*SmartStake MLB Mainline Odds (2026)*](https://huggingface.co/datasets/SmartStake/mlb-mainlines). Hugging Face. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The publisher describes a historical research and education dataset, warns about gambling risk, gives a 21+ notice and disclaims affiliation with sportsbooks. This analysis is independent. The provider and the books did not review or endorse it. The data license applies to the source material and the attributed data extracts. It is separate from rights in the project code.

- [Pinned snapshot](https://huggingface.co/datasets/SmartStake/mlb-mainlines/tree/2f2bbc6e315e93a32bf417fc2e53be7bc84e14d8) at revision `2f2bbc6e315e93a32bf417fc2e53be7bc84e14d8`. The [source inventory](../study/source.csv) lists 37 files totaling 496,464,096 bytes and SHA-256 values from the source file metadata.
- The dates refer to scheduled first pitch in US Eastern time, June 30–August 7, 2026. The [dataset card](https://huggingface.co/datasets/SmartStake/mlb-mainlines#coverage) notes an outage before the first file and incomplete early histories. A listed start can change. The file clock describes when the provider recorded an observation.
- **Changes made here.** The replay selects seven book labels and specific full-game markets. It converts timestamps to epoch milliseconds, normalizes team case and line signs, marks unavailable quotes, orders records and computes derived prices, states and summary statistics. The bundled history contains the screened rows of 22 selected IDs. The charts, case pages and interactive tables are derived from those records. The raw archive is omitted.

## Schedule sensitivity

The optional [league schedule comparison](../study/schedule_check.py) uses [MLB’s public schedule query](https://statsapi.mlb.com/api/v1/schedule?sportId=1&startDate=2026-05-25&endDate=2026-08-23) as a separate identity check. Only the aggregate diagnostic is included. The raw schedule is not distributed. The recorded file's SHA-256 was `14860f7fe58508b884b7edf0eb89c7cb3c9ef05ef1deede82a62e95c8e2e8ec1`. A later download can change. The checker reports snapshot drift before comparing the aggregate.

The three qualifying IDs with another screened game on the same date and team pairing correspond to doubleheader dates. See the league's results for [Pittsburgh at Cleveland, July 18](https://www.mlb.com/scores/2026-07-18), [Pittsburgh at New York, July 22](https://www.mlb.com/scores/2026-07-22) and [Atlanta at New York, July 29](https://www.mlb.com/scores/2026-07-29). A match on team names alone cannot establish which game an operator intended.

## Reading the files

CSV text is UTF-8. Blank cells mean unknown or inapplicable. Monetary figures are dollars. A cost is the amount paid per dollar of gross payout, including returned stake. Small differences in displayed arithmetic are from rounding. Times with `ms` in their names use milliseconds.

| File | Unit and interpretation |
| --- | --- |
| [games.csv](games.csv) | One source ID. Start range, teams, file date and counts. Blank screened counts identify revised starts. Zero means eligible with no screened messages. |
| [books.csv](books.csv) | One book. Raw rows, usable price rows, sizes, collisions and adjacent reports. Price counts precede same-time collision handling. |
| [entries.csv](entries.csv) | One selected ID for a policy, age and omitted book. Filter `age_s=60`, `backup=1`, blank `omit` for the main sample. `p` and `q` are first and second costs. `ms` is the alert time. `first_ms` and `second_ms` are the respective record times. |
| [earliest.csv](earliest.csv) and [combined.csv](combined.csv) | Two **separate** rescans, including changed starts or accepting identical simultaneous prices. Each changes one assumption. |
| [events.csv.gz](events.csv.gz) | Game, market, line, time, book, side, decimal odds and recorded size. Zero side means home or over. One means away or under. Spread is always the signed home handicap. Missing odds withdraw that side. Winner line is zero. |
| [at_alert.csv](at_alert.csv) | Six price streams per alert. The two named sides and the backup each need a companion at that book. Report age measures time since the last message. Run age measures time since the present price first appeared without a subsequent change or invalidation. |
| [five_seconds.csv](five_seconds.csv) | Separate first alerts, five seconds later. The two-book search, main study and no-reset sensitivity use their own clocks. Blank cover and margin denote missing prices. |
| [paths.csv](paths.csv) | Alert × horizon. Original prices, first interruptions, ages, replacement book, costs and conditional margins. `net_full` uses the higher allowance. `exposed` is the first stake when a cover is absent. |
| [checkpoints.csv](checkpoints.csv) | One delay. Counts and subtotals for that same delay. Never sum across delays. `downside` assumes the entire stake is lost for each unknown cover. |
| [intervals.csv](intervals.csv) | One state per alert over `[start_ms, stop_ms)` relative to the alert. Last-message offsets may be negative. The last interval includes 300,000 ms. |
| [next.csv](next.csv) | First later batch on each named side, censored at five minutes. `silent` indicates no later observed batch in that span. |
| [matches.csv](matches.csv) | One row per alert. Earlier clock and ages if matched. The two `new` columns count named sides with any unambiguous usable report within five seconds, regardless of direction. |
| [influence.csv](influence.csv) | Five-second margin excluding the best game or the best UTC alert date, separately. |
| [identity.csv](identity.csv) | Aggregate five-second results under stricter fixture definitions. |
