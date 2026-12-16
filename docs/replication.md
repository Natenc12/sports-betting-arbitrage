# Reproduce the MLB study

[Full investigation](../README.md) · [MLB study](baseball.md) · [Model and rules](README.md) · [Data dictionary](../evidence/README.md) · [Code guide](../study/README.md)

## Replay the included history

From the project root, Python 3.9 or newer can reproduce the selected games offline. The first command checks the seven replay tables. The second inspects [Cincinnati at Seattle](../cases/reds-mariners.md) just as the simulation switched to the backup.

```sh
python3 replay.py
python3 replay.py --game 'm~6476d5be' --ms 86
python3 -m study.render
python3 -m unittest discover -s tests
```

[The replay](../replay.py) reads 810,060 messages for the 12 selected game IDs and 10 comparison IDs. This extract deliberately includes every primary alert. It cannot independently establish how often an alert occurred across the full archive. The renderer checks the native case pages, figures and optional interactive file against the evidence. None of these commands downloads data.

## Rebuild the full scan

The sample and core tests use the Python standard library. They were checked on Python 3.9 and 3.12. The optional database tests run automatically when DuckDB is installed and are skipped otherwise. The optional full run uses Python 3.12 and [DuckDB 2.0.1](https://pypi.org/project/duckdb/2.0.1/). From the project folder on macOS or Linux, using a new virtual environment and a local folder named `source`, run the following commands.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m study.get_source source
.venv/bin/python -m study.reproduce source
.venv/bin/python -m unittest discover -s tests
```

The first install and the explicit download require internet. The downloader uses curl, checks SHA-256 and reuses files with matching hashes. If the pinned snapshot is already present, skip the download and point the archive command at its root. Only local files are used by the replay and the renderer. The full scan needs the 496 MB archive and scratch space. One local Apple silicon scan took about two minutes using three DuckDB threads. The short replay took under three seconds on that machine. Runtime depends on the machine and other workloads.

[The full pipeline](../study/reproduce.py) checks each source hash, reconstructs the archive, writes a new sample, replays the sample, recalculates the timing checks and regenerates the case pages, charts and interactive file. It works in a temporary directory and compares every expected file. The gzip comparison uses the decompressed bytes. Each stage consumes the output of the previous one.

The official schedule is a separate input. Without it, the run openly reuses the last row of [identity.csv](../evidence/identity.csv) for the optional league comparison. The other two identity rows, all prices, all selections and every replay are rebuilt. To reproduce **all** numbers without using any shipped table, save the [MLB schedule response](../evidence/README.md#schedule-sensitivity) as `schedule.json` and add `--schedule schedule.json`. A changed schedule hash produces a notice. Changes to the aggregate fail the release comparison.

```sh
.venv/bin/python -m study.reproduce source --schedule schedule.json
.venv/bin/python -m study.reproduce source --schedule schedule.json --out build/study
```

The second command retains the new files instead of comparing. The output directory must not exist. For a quicker individual check, `python3 -m study.schedule_check schedule.json` reruns just the identity comparison. The short replay and standalone renderer each use the upstream evidence in this folder.

## What the independent checks cover

- An [SQL calculation](../tests/checkpoints.sql) reads the selected entries and raw extract. It looks backward from each checkpoint and recomputes all 20 fields for all 120 rows, including missing covers, invalid prices and first interruptions. This checks the path logic conditional on the entries.
- A [stateless reference implementation](../tests/test_reference.py) rescans prior messages at each clock on synthetic inputs. [Boundary tests](../tests/test_engine.py) exercise withdrawals, simultaneous records, ties and age cutoffs.
- The [reading checks](../tests/test_reading.py) follow the links from the study to each of the twelve cases and their evidence. [Evidence tests](../tests/test_evidence.py) compare intervals with all checkpoints and reconstruct the six price streams for every alert.

For the time slider, see the [optional offline replay](interactive/README.md). The [game pages](../cases/README.md) show the same five-minute histories in GitHub.
