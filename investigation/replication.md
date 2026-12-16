# How to check the results

[Labels & Fills](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md) · [NBA decisions](orders/README.md) · [Sources](sources.md)

Everything in the [research guide](README.md) is readable on GitHub. The commands below are for readers who want to check a claim. Run them from the repository root. The programs work on local files. There is no live feed, account connection or order interface. The programs simulate the study’s orders. The [completed purchases](receipts.md) chapter also examines other people’s recorded trades.

## Start here

The first three commands check the homepage findings offline with Python 3.9 or newer. They use the supplied records. Rebuilding the baseball sample from the original files is [a separate check](../audit/methods.md#run-it).

```sh
python3 -m audit
python3 -m audit.index
python3 -m investigation.nba --signal S16
```

Look for 465 disagreements, 134 missed by the time check, and a second order that found only four of the seven contracts requested. The following commands cover the wider study and also run offline.

```sh
python3 -m investigation
python3 replay.py
python3 -m investigation.montreal
python3 -m study.cadence
```

| Command | What it shows | What it cannot show |
| --- | --- | --- |
| `python3 -m audit` | Recomputes the [repeated-ID scores](../audit/README.md) from [10,407 matched hitter-games](../audit/hits.csv) and prints the Brandon Nimmo case. | Why one archive ID covered two games, or how often that happens across the archive. |
| `python3 -m audit.index` | Checks the [55 game pairs](../audit/games.csv) and compares disagreement rates on either side of the [six-hour threshold](../audit/starts.sql) from [the recorded starts](../audit/starts.csv). | The [neighboring-day checks](../audit/nearby.csv) require the original batting records. |
| `python3 -m investigation` | Reconciles the headline figures with the evidence tables, then replays the NBA repeat test. It recomputes denominators, cross-checks related tables and stops on the first mismatch. | Whether a quoted price could have been bought. |
| `python3 -m investigation.nba` | Replays the 22 signals from the repeat test at a fixed 5 ms each way from the [decision extract](orders/README.md). Add `--signal S16` to see the recorder’s decision times, limits, quantities, venue arrivals and charges for one signal. The total reconciles exactly to a net of **−$2.0339283**. `python3 -m investigation.decisions` prints the [decision table](orders/README.md#all-22-decisions). | The raw feed, which messages the recorder missed, lags that varied by order, and whether the venue would have accepted each order. |
| `python3 replay.py` | Rebuilds the 12 [MLB alerts](../cases/README.md) from 810,060 included messages. [Baseball instructions](../docs/replication.md) | How often alerts occur across the full archive, because the extract was enriched with selected cases. |
| `python3 -m investigation.montreal` | Proves with exact fractions that the four [Vegas at Montreal](scores.md#the-four-ticket-hockey-case) prices cover every legal final score and that no smaller set does. The modeled minimum at 72 shares each is +$13.9348656. With NumPy installed it repeats the check with a second, independent algorithm. | Whether the four orders would have filled. The [selected observations](scores.md#the-four-ticket-hockey-case) suffice to reconstruct the one-second hold and repair, but the full recording is excluded. |
| `python3 -m study.cadence` | Checks the 12 MLB alerts and compares six of them with 75 earlier windows in the same games. [Cadence results](../docs/cadence.md) | The remaining six MLB alerts have no eligible comparison. The [three-league result](timing.md) also includes nine college football alerts. |

The NBA replay reconstructs the sequential orders at 5 ms. The other delays and the simultaneous rule in [basketball.csv](ledger/basketball.csv) are summary results.

## What is reproducible?

| Claim | What is here | Where the check stops |
| --- | --- | --- |
| [Repeated game IDs](../audit/README.md) | [Matched hitter-games](../audit/hits.csv), [scoring code](../audit/score.py) and [input digests](../audit/inputs.sha256) | Scores run here. Rebuilding the hits file needs the 18 source partitions and Retrosheet’s 2026 archive. [Methods](../audit/methods.md) |
| [Source volume](archive.md) | File metadata for [127 SmartStake files](ledger/files.csv), [22 hourly recordings](ledger/recordings.csv) and [194 NFL file versions](ledger/versions.csv) | Totals and consistency are checkable here. Verifying original file contents requires those files. |
| [Baseball](../docs/baseball.md) | [810,060 selected messages](../evidence/README.md), exact decision histories, renderer, full scan code and the [cadence comparison](../docs/cadence.md) | The included extract is deliberately enriched with selected cases. Estimating frequency requires the full source. |
| [Three-league decisions](timing.md) | Fixture checks, eight screens, 972 decisions and 210 primary checkpoints | Rebuild from 101 public source files using the instructions below. |
| [Monthly costs](costs.md) | Usage, preselected candidates, subscription alternatives, daily payout arithmetic | Repricing and choosing menus are reproducible. The initial raw sportsbook scan is summarized. |
| [Basketball repeat test](basketball.md) | Every 5 ms decision for the 22 triggers in the [order extract](orders/README.md), plus scenario tables and daily resampling | Delays other than 5 ms and the original 115-game study are summaries. Raw feed membership, varying lags and venue acceptance stay outside. |
| [Soccer](exchanges.md) | [Settlement groups](ledger/soccer.csv) with YES and NO set counts and simulated payouts | Individual match decisions and quote arrivals require the source recordings. |
| [Completed purchases](receipts.md) | Grouped matches, shared score and quantity checks | Individual transaction histories are excluded. Failed orders cannot be observed. |
| [Score constraints](scores.md) | Exact payoff proof, feasibility solver and independent flow algorithm | The Montreal proof and synthetic comparisons run here. The 22 million interval search is reported in aggregate. |
| [Lineups](lineups.md), [player prices](players.md) | Checks by date, market, rule and window | The date bootstrap runs here. Upstream identity joins and restricted observations are omitted. |
| [C++ timing](compute.md) | Hourly measurements, alert timings, benchmark source and synthetic input | Timings depend on machine and input. Repeating the historical run needs the normalized tapes. |

## Included checks

Start with the Python standard library. The offline checks were designed for Python 3.9 or newer. Optional tests skip if their dependencies are unavailable.

```sh
python3 -m investigation
python3 -m investigation.plots
python3 -m unittest discover -s tests
```

[The reconciliation check](audit.py) recomputes denominators and cross-checks tables. [The figure generator](plots.py) compares SVG content with the files in Git. Its optional `--write` flag regenerates the cross-sport figures.

| To inspect | Run |
| --- | --- |
| One [NBA decision](orders/README.md) with every attempt | `python3 -m investigation.nba --signal S01` |
| Current [source manifest](archive.py) without source files | `python3 -m investigation.archive` |
| [Daily result](costs.py) at one cent per dollar of payout | `python3 -m investigation.costs --bps 100 --fee 30` |
| [456 monthly combinations](menus.py) and low-usage exceptions | `python3 -m investigation.menus` |
| [A synthetic retry](sequence.py) on a changing book | `python3 -m investigation.sequence` |
| [A shared score](positions.py) versus separate worst outcomes | `python3 -m investigation.positions` |
| [Fractional size checks](matched_core.py) with a bound on the optimum | `python3 -m investigation.matched_core` |
| [Hockey payoff](scores.py) and [exact cost proof](certificates.py) | `python3 -m investigation.scores` then `python3 -m investigation.certificates` |
| Independent [network flow checks](score_flow.py) | `python3 -m investigation.score_flow` |
| [All 12 baseball games](../cases/README.md) | `python3 replay.py` then `python3 -m study.render` |

## Optional dependencies

The full checks were run with Python 3.12, DuckDB 2.0.1 and NumPy 2.5.5. The two native programs require a C++17 compiler named `c++` on the path. Use a little-endian system with IEEE binary64 doubles.

**With internet access.** A normal install from the Python Package Index is the simplest route. It is a one-time step you run yourself.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r investigation/requirements.txt
```

**Without internet access.** Install from an existing local wheel directory. Replace `/path/to/wheels` with its location.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-index --find-links /path/to/wheels -r investigation/requirements.txt
```

Either way, the checks below then run offline.

```sh
.venv/bin/python -m investigation.resample
.venv/bin/python -m investigation.montreal
.venv/bin/python -m investigation.demo
.venv/bin/python -m unittest discover -s tests
```

The optional [baseball audit rebuild](../audit/methods.md) needs Python 3.11 or newer and DuckDB. Point it at a directory holding the files in [inputs.sha256](../audit/inputs.sha256). It verifies the four CSV files in `audit/` byte for byte without changing the repository and prints counts for the five- and fifteen-minute sensitivities.

```sh
.venv/bin/python -m audit.rebuild DIRECTORY
```

No program in this repository installs packages, downloads data or sends orders on its own. The only download step is the explicit [baseball source fetch](../docs/replication.md#rebuild-the-full-scan).

The [resampling code](resample.py) repeats the NBA calculation with seed 112023 and 10,000 draws, and the lineup calculation with seed 726 and 5,000 draws. [The native demo](demo.py) creates temporary synthetic data and compiles the [sportsbook screen](native/screen.cpp) and [exchange timing program](native/benchmark.cpp). The [score search tests](../tests/test_score_search.py) compare feasible outcomes and portfolio constraints using independent algorithms.

## Three-league replay

Provide local copies of the three **public** SmartStake mainline datasets in [Sources](sources.md#player-and-game-archives). No restricted NFL tick files are needed. Preserve the relative paths from [files.csv](ledger/files.csv) under a directory containing no unrelated Parquet files. For example, the first file of each dataset belongs here.

```text
source/
  cfb-mainlines/kick_day=2026-08-27/data.parquet
  mlb-mainlines/game_date=2026-06-30/part-000.parquet
  nfl-mainlines/kick_day=2026-09-09/data.parquet
```

```sh
.venv/bin/python -m investigation.archive --root source --dataset nfl-mainlines
.venv/bin/python -m investigation.mainlines source --sport nfl
.venv/bin/python -m investigation.mainlines source
```

The last command runs all three. It checks file hashes and Parquet counts, matches [fixture eligibility](ledger/fixtures.csv), rebuilds the filtered price history and checks first decisions and follow-ups. It uses a temporary directory for the native executable, arrays and DuckDB spill files. A different upstream release can fail the digest comparison even when the filenames match.

| Dataset | Files | Eligible rows | Decisions across eight rules | Primary checkpoints |
| --- | ---: | ---: | ---: | ---: |
| NFL | 24 | 22,428,072 | 100 | 0 |
| MLB | 37 | 14,307,483 | 479 | 120 |
| College football | 40 | 75,671,655 | 393 | 90 |
| **Total** | **101** | **112,407,210** | **972** | **210** |

The [Python driver](mainlines.py) feeds ordered batches to the [C++ screen](native/screen.hpp). The [Python engine](../study/engine.py) checks selected decisions and traces the primary paths independently. The scope of this rebuild is the main start-time clock. The alternative that also credits football end messages is in [the comparison table](ledger/clocks.csv).

**The full MLB rebuild has its own input layout.** Follow the [baseball instructions](../docs/replication.md) for the original extraction, schedule check, all sensitivity results and optional interactive view.

[Return to the project](../README.md)

---

[Back to the investigation](README.md)
