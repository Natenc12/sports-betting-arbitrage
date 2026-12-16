# How to check the results

[The second price](../README.md) · [Research guide](README.md) · [Evidence tables](ledger/README.md)

Everything in the [research guide](README.md) is readable on GitHub. The commands below are for readers who want to check a claim. Run them from the repository root. The programs work on local files. There is no live feed, account connection or order interface.

## What is reproducible?

| Claim | What is here | Where the check stops |
| --- | --- | --- |
| [Source volume](archive.md) | File metadata for [127 SmartStake files](ledger/files.csv), [22 hourly recordings](ledger/recordings.csv) and [194 NFL file versions](ledger/versions.csv) | Totals and consistency are checkable here. Verifying original file contents requires those files. |
| [Baseball](../docs/baseball.md) | [810,060 selected messages](../evidence/README.md), exact decision histories, renderer and full scan code | The included extract is deliberately enriched with selected cases. Estimating frequency requires the full source. |
| [Three-league decisions](timing.md) | Fixture checks, eight screens, 972 decisions and 210 primary checkpoints | Rebuild from 101 public source files using the instructions below. |
| [Monthly costs](costs.md) | Usage, preselected candidates, subscription alternatives, daily payout arithmetic | Repricing and choosing menus are reproducible. The initial raw sportsbook scan is summarized. |
| [Basketball](basketball.md), [soccer](exchanges.md), [completed purchases](receipts.md) | Scenario tables, daily resampling, order logic, shared score and quantity checks | Reconstructing all quote arrivals or matching transactions requires source recordings, identities and the original processing pipeline. |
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

[The audit](audit.py) recomputes denominators and cross-checks tables. [The figure generator](plots.py) compares SVG content with the files in Git. Its optional `--write` flag regenerates the cross-sport figures.

| To inspect | Run |
| --- | --- |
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

The full checks were run with Python 3.12, DuckDB 2.0.1 and NumPy 2.5.5. To install the optional packages from an existing local wheel directory, replace `/path/to/wheels` below. The two native programs require a C++17 compiler named `c++` on the path. Use a little-endian system with IEEE binary64 doubles.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-index --find-links /path/to/wheels -r investigation/requirements.txt
.venv/bin/python -m investigation.resample
.venv/bin/python -m investigation.demo
.venv/bin/python -m unittest discover -s tests
```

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
