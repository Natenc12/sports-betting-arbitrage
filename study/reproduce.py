"""Rebuild the study from local historical sources into an empty directory."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import replay

from study import render, schedule_check
from study.archive import csv_out, evidence, sha256, shards


def rebuild(paths, schedule, root):
    import duckdb

    if duckdb.__version__ != "2.0.1":
        raise ValueError("Install the pinned DuckDB version in requirements.txt")

    folder = root / "evidence"
    root.mkdir(parents=True, exist_ok=False)
    with duckdb.connect(config={"threads": 3}) as db:
        evidence(db, paths, folder)
    tables = replay.compute(folder)[2]
    for name, rows in tables.items():
        csv_out(folder / name, replay.formatted(rows))

    league = schedule_check.load_schedule(schedule) if schedule else None
    checks = replay.formatted(schedule_check.summary(league, folder))
    if not schedule:
        print("No MLB schedule supplied. Reusing only the published single-fixture aggregate.")
        (official,) = [
            r for r in replay.read("identity.csv") if r["sample"] == "single_final_exact"
        ]
        checks.append(official)
    csv_out(folder / "identity.csv", checks)
    for name, text in render.files(folder).items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))


def compare(root: Path, reference: Path):
    """Require both the exact exhibit inventory and identical contents."""
    available = {p.relative_to(root) for p in root.rglob("*") if p.is_file()}
    expected = {
        p.relative_to(reference)
        for p in (reference / "evidence").iterdir()
        if p.is_file() and (p.name.endswith(".csv") or p.name.endswith(".csv.gz"))
    }
    expected.update([Path("docs/figures/seattle.svg"), Path("docs/interactive/index.html")])
    for pattern in ("docs/figures/*.svg", "cases/*.md"):
        expected.update(p.relative_to(reference) for p in reference.glob(pattern) if p.is_file())
    if available != expected:
        raise ValueError(f"Unexpected or missing outputs: {sorted(available ^ expected)}")
    for path in sorted(expected):
        zipped = path.suffix == ".gz"
        if sha256(root / path, compressed=zipped) != sha256(reference / path, compressed=zipped):
            raise ValueError(f"Rebuild differs from reference: {path}")
        print(f"Matched {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local copy of the 37 pinned Parquet files")
    parser.add_argument(
        "--schedule", type=Path, help="Optional MLB schedule JSON for the identity check"
    )
    parser.add_argument(
        "--out", type=Path, help="Keep the new files instead of comparing against the release"
    )
    args = parser.parse_args()
    if args.schedule and not args.schedule.is_file():
        parser.error("Schedule JSON not found")
    if args.out and args.out.exists():
        parser.error("Use a new output directory")
    paths = shards(args.folder)
    if args.out:
        rebuild(paths, args.schedule, args.out)
    else:
        with TemporaryDirectory() as temp:
            result = Path(temp) / "rebuild"
            rebuild(paths, args.schedule, result)
            compare(result, replay.ROOT)


if __name__ == "__main__":
    main()
