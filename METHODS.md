# Methods and replication

[Study](README.md) · [Data dictionary](DATA.md) · [Design history](design.md) · [Interactive note](index.html)

## Question and scope

After two opposing prices pass a fixed screen, how much evidence is there that both prices persist? The unit is the first qualifying alert for one archive game ID. A selection is a specific side, line, market, game and book. A board is the pair of prices a book reports for opposite outcomes. A cover is a simulated purchase of the opposite outcome for the same gross payout.

The prices were studied before building this package. The baseball results are retrospective, use a short period and include only 12 primary alerts on 10 UTC alert dates. Repeated horizons revisit the same alerts. Quote updates can cluster within a book or date. The study reports counts, exclusions and sensitivity tests. It does not treat millions of messages as independent observations, translate zero reports into a probability of refusal or estimate future returns.

## How an alert is selected

The archive has 67 provider labels. The seven below carry over the retail panel from the earlier multi-sport investigation. The goal was to compare named sportsbooks without mapping brands to each other or mixing them with exchange contracts. This is a convenience sample. A label in an archive does not establish that one person could use all seven, or that the sample represents other operators.

1. **Fix the sample.** The [source files](source.csv) contain 149,734,016 rows across 565 IDs. Within each ID require one team pair, file and listed start. Verify no two IDs share the exact start and ordered pair. The 100 IDs with a start revision are excluded using the complete archive. Of the 465 remaining, 38 have no pregame rows after filtering. The 427 screened IDs include 415 date and team combinations. External schedule matching is a separate sensitivity.
2. **Match the proposition.** Use full-game winners, half-run handicaps and half-run totals. Negate the away handicap to match the home convention. Include alternative lines, but compare only identical thresholds. Winner rows require a null source line. Exclude exchange contract IDs. Keep bet365, BetMGM, BetRivers, Caesars, DraftKings, Fanatics and FanDuel. Treat each label as a different operator. Equivalent grading, listed pitchers and void rules are assumptions.
3. **Reconstruct the board.** Process all messages on a contract with the same millisecond together. A deletion, suspension, absent price, nonfinite number or decimal odds at most 1.02 withdraws the previous price. Multiple rows on one selection at that time disable it until a later update. A repeated identical price at a later time resets its age. Never carry a withdrawn price forward. No sequencing inside a timestamp is inferred.
4. **Apply the age check.** Both sides must be at most 60 seconds old, inclusive. For decimal odds `d`, a dollar of payout costs `1/d`. The two costs within a book must add to 1.00–1.20. This screens out internally crossed and unusually wide boards. The cutoffs are assumptions, not market rules. There is no normalization to fair probabilities because this exercise compares purchase costs.
5. **Find a pair.** At each recorded time at least 15 minutes before the listed start, select the cheapest price on each side. Different books must supply them. Let the costs be `p` and `q`. Require `1/1.05 ≤ p + q < 0.995`. This caps gross return at 5% as a crude protection against bad data and leaves a half-cent reserve per payout dollar. There is no search for a more convenient pair when the cheapest one fails. An eligible alert is neither a prediction nor a transaction.
6. **Look for a backup.** A total spend of $100 at entry buys a payout `U = 100 / (p + q)`. For each possible first side, find the cheapest opposing price at a third book. Keep the order with the larger backup margin `U × (0.995 − first cost − backup cost)`. It must be nonnegative. Both intended spends and the backup spend must be at least $1. Ties prefer a cheaper first side, then home or over. The backup is a screen at entry. Later prices are allowed to get worse.
7. **Stop after the first alert per ID.** Simultaneous contracts prefer spreads, totals, then winners, then ascending signed home line or total. Book ties are alphabetical. Numeric comparisons use a tolerance of `1e-9` and backup ranking rounds the margin to ten decimal places. Prices stay unrounded in the simulation.

Seven of the 12 primary alerts followed earlier two-book signals on the same game IDs. The Cubs and Dodgers pair qualified without a backup 26.448 seconds earlier. Only BetMGM, the backup, reported at the later alert. For Pittsburgh and the Yankees the new message was on the companion side of a selected book. The clock starts at the **first backup-qualified alert**, not necessarily at a price move. [All six underlying streams](evidence/at_alert.csv)

A listed-start filter and an alert at a recorded timestamp cannot guarantee that a game had not actually begun. Only the quote replay uses information at or before each clock. Schedule exclusions use hindsight.

### Which side goes first without a backup?

Removing the backup requirement relaxes the entry condition. Both searches still rank the order of bets by the best available backup margin, even when that margin is negative. If no third book qualifies as a board, the cheaper side goes first. Of the 102 two-book alerts, 97 had no acceptable backup. The more expensive side went first in 17 of those 97. Order matters for the exposure after a missing second price.

## How to read the replay

The primary horizon is five seconds from the alert. Other delays are scenarios, not measured order latency. The selected prices are fixed as references. The initial first purchase is **assumed** successful. At each delay the replay selects the best opposing price from a current board outside the first book. This can include the original second book, the backup or any other eligible provider.

| Measure | What has to hold |
| --- | --- |
| Held | The latest recorded cost on each original side is no higher than its entry cost, ignoring age. A price can recover. |
| Uninterrupted | Neither named limit had a worse or invalid update anywhere in the recorded path. Ignores age and companion prices. |
| Current | Both original limits hold and both complete boards still qualify at the checkpoint. |
| Refreshed | Current, with later reports on both named selections strictly after the alert. The reports need not arrive together. |
| Cover updated | The selected opposing price, potentially from another book, has a later report. |

Intervals include changes at every event and the first millisecond after an age limit expires. A fresh, still-qualifying pair can be interrupted earlier. A new report can also contain exactly the old price. A recording gap has no unique explanation. Requiring two reports can favor active markets, while carrying a silent price forward can overstate availability.

For a cover at cost `h`, the conditional margin is `U × (1 − allowance − p − h)`, where `p` is the first-side cost. The two allowances are $0.005 and $0.01 per dollar paid out. They are assumptions. The cost switch holds entry times, selections and order fixed. At one cent, 10 of the 12 original pairs covered costs at entry and just three original backups broke even or better. This is a stress test of the original alerts. A fresh search with a one-cent allowance could select different games and times. If there is no cover, record the margin as unknown and count the first stake `U × p` as exposed. The downside column subtracts those stakes from the priced subtotal. It assumes every exposed purchase loses its stake, without charging the allowance on an absent pair. No subscription, tax, refusal, balance constraint or settlement discrepancy is included.

### A trace by hand

At 00:35:37.203 UTC on July 22, 2026, game ID `m~6476d5be` matched Cincinnati +1.5 at 1.73529412 to Seattle −1.5 at 2.50. The first stake was $59.03. The initial cover was $40.97. The payout was $102.43. The half-cent allowance cost $0.51.

| Milliseconds after detection | What changed | Best simulated cover | Margin |
| ---: | --- | --- | ---: |
| 0 | All required boards qualified | FanDuel | +$1.92 |
| 86 | FanDuel’s companion exceeded 60 seconds | bet365 | +$0.21 |
| 273 | FanDuel's Seattle price dropped to 2.46. Its companion was still stale. | bet365 | +$0.21 |
| 276 | The companion updated | FanDuel | +$1.25 |
| 674 | Seattle returned to 2.50 | FanDuel | +$1.92 |

See the [state intervals](evidence/intervals.csv) or run `python3 replay.py --game 'm~6476d5be' --ms 276`. A one-second comparison alone cannot see the intervening loss of the original price.

## Attempts to overturn the result

- **Change the reporting clock.** Seventeen of the 72 required price streams had an unchanged run longer than a minute, affecting eight alerts. Ten of those 17 were on backup boards, four were companion prices on the original boards and three were selected prices. Fourteen came from bet365. The Seattle backup’s last report was 17,745 ms old and its identical run had lasted 1,414,815 ms. Allowing a repeat to refresh the clock and requiring a new price answer different questions. A new full scan from the start of each run produced six alerts. Four had the original time. At five seconds all six held, five had current boards at those limits and none had both selected sides freshly reported.
- **Remove the backup.** In a separate search of 102 IDs, 96 held at five seconds, 94 had no interruption and 89 were current. None refreshed at both limits. We could price 101 covers, leaving $43.16 exposed on the remaining first side. [Three five-second comparisons](evidence/five_seconds.csv)
- **Change the age limit.** Requiring the backup gives 1, 12, 20 and 43 alerts at ages 5, 60, 120 and 900 seconds. Without a backup requirement those counts are 28, 102, 121 and 152. These are separate searches, not subsets defined by future outcomes. [Entries](evidence/entries.csv)
- **Remove a book.** The full scan removes its prices and clocks. The numbers remaining are BetRivers 5, bet365 6, FanDuel 7, DraftKings 8, BetMGM 9, Caesars 10 and Fanatics 11. All resulting IDs also appear among the original 12. Time and venue choices can change. Six first prices and one second price came from BetRivers. All 236,968 priced BetRivers messages carried a zero size. The other 17 selected sides had missing sizes. The archive does not establish what that zero represents.
- **Question fixture identity.** Removing every repeated date and team pairing leaves 405 IDs. Requiring a single matching final MLB fixture with exactly the scheduled timestamp leaves 389. Both checks leave nine alerts, eight uninterrupted and none refreshed at five seconds. Separately, allowing revised starts using the earliest listed time gives 16 alerts. This is a hindsight sensitivity. [Identity](evidence/identity.csv) · [Earlier starts](evidence/earliest.csv)
- **Resolve collisions differently.** Among 14,307,483 messages, 1,848,143 belong to repeated selection keys within one timestamp. Collapsing identical valid prices while still invalidating withdrawals and conflicts leaves the same 12 alert times and adds four IDs. This is separate from the schedule sensitivity. [Alternative entries](evidence/combined.csv)
- **Check reporting frequency.** At five seconds one named price had been repeated identically and one had worsened then recovered. The remaining 22 had no message. By five minutes the first later batch was worse for 12 sides, unchanged for six, better for three, ambiguous for one and still absent for two. Ten alerts had at least one side with an initially worse report. Selection at unusually favorable prices can itself precede reversals. [First later messages](evidence/next.csv)
- **Compare quieter periods.** Of 12 alerts only two could be matched on the same game, books and contract in the prior two hours using the [stated age and timing criteria](design.md). No matched pair in either group had two new reports in five seconds. This low coverage prevents a useful comparison. [Matches including failures](evidence/matches.csv)
- **Remove the strongest observations.** At five seconds the conditional margin totaled +$15.28. Excluding the best game left +$12.87. Excluding the best UTC alert day instead left +$10.95. A higher allowance left +$9.17 across all twelve. None of these amounts establishes an achievable return. [Influence](evidence/influence.csv) · [Checkpoints](evidence/checkpoints.csv)

## Rebuild the full scan

The sample and core tests use the Python standard library. They were checked on Python 3.9 and 3.12. The optional database tests run automatically when DuckDB is installed and are skipped otherwise. The optional full run uses Python 3.12 and [DuckDB 2.0.1](https://pypi.org/project/duckdb/2.0.1/). From the project folder on macOS or Linux, using a new virtual environment and a local folder named `source`:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python get_source.py source
.venv/bin/python reproduce.py source
.venv/bin/python -m unittest discover -s tests
```

The first install and the explicit download require internet. The downloader uses curl, checks SHA-256 and reuses files with matching hashes. If the pinned snapshot is already present, skip the download and point the archive command at its root. Only local files are used by the replay and the figure generator. The full scan needs the 496 MB archive and scratch space. One local Apple silicon scan took about two minutes using three DuckDB threads. The short replay took under three seconds on that machine. Runtime depends on the machine and other workloads.

[The full pipeline](reproduce.py) checks each source hash, reconstructs the archive, writes a new sample, replays the sample, recalculates the timing checks and regenerates the note and figure. It works in a temporary directory and compares every expected file. The gzip comparison uses the decompressed bytes. Each stage consumes the output of the previous one.

The official schedule is a separate input. Without it, the run openly reuses the last row of [identity.csv](evidence/identity.csv) for the optional league comparison. The other two identity rows, all prices, all selections and every replay are rebuilt. To reproduce **all** numbers without using any shipped table, save the [MLB schedule response](DATA.md#schedule-sensitivity) as `schedule.json` and add `--schedule schedule.json`. A changed schedule hash produces a notice. Changes to the aggregate fail the release comparison.

```sh
.venv/bin/python reproduce.py source --schedule schedule.json
.venv/bin/python reproduce.py source --schedule schedule.json --out build/study
```

The second command retains the new files instead of comparing. The output directory must not exist. For a quicker individual check, `python3 schedule_check.py schedule.json` reruns just the identity comparison. The short replay and standalone renderer each use the upstream evidence in this folder.

| Exhibit | Reproduction |
| --- | --- |
| Source counts, selection, omitted books, schedules and duplicate sensitivity | [archive.py](archive.py) and [engine.py](engine.py) → [games](evidence/games.csv), [books](evidence/books.csv), [entries](evidence/entries.csv), [earliest](evidence/earliest.csv), [combined](evidence/combined.csv), [five-second comparisons](evidence/five_seconds.csv), [extract](evidence/events.csv.gz) |
| Endpoint table, messages, controls and interval ledger | [replay.py](replay.py) and [diagnostics.py](diagnostics.py) → [seven simulation tables](DATA.md#reading-the-files) |
| Static and interactive figures | [render.py](render.py) and [page template](views/note.html.in) → [Seattle](figures/seattle.svg), [interactive study](index.html) |
| Independent checkpoint comparison | [A separate SQL query](tests/checkpoints.sql) reads the selected entries and raw extract. It looks backward from each checkpoint and recomputes all 20 fields for all 120 rows, including missing covers, invalid prices and first interruptions. This checks the path logic conditional on the entries. |
| Rule boundaries and independent synthetic comparison | [Tests](tests/) include a stateless integer implementation that rescans every prior message at each clock. |

## Related work and scope of the contribution

[SmartStake’s own baseball study](https://www.smartstake.app/learn/sharpest-sportsbooks-mlb-mainlines) examines market leadership and repricing on this archive. It flags the difficulty of distinguishing a slow response from a slow update. [Simon (2024)](https://pubsonline.informs.org/doi/10.1287/mnsc.2022.00456) investigates forecast behavior as MLB lines change. [Franck, Verbeek and Nüesch (2013)](https://www.wiwi.uni-muenster.de/uf/sites/uf/files/PublikationenNuuesch/2013franck_verbeek_nueesch_2013.pdf) examine sports arbitrage and constraints on taking prices.

This study keeps the same opposing selections fixed and compares endpoint prices, intervening reversals and fresh reports. It offers a reproducible measurement exercise. Establishing live fill rates requires different evidence, including rejected orders, accepted stakes and settlement records.

The separation of exploratory checks from the original rules follows concerns raised by [Arnott, Harvey and Markowitz on backtesting](https://people.duke.edu/~charvey/Research/Published_Papers/P138_A_backtesting_protocol.pdf). The replication instructions draw on the [Social Science Data Editors' README guidance](https://social-science-data-editors.github.io/template_README/template-README.html). These are references, not a certification.
