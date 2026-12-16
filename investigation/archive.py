"""Count distinct source files and optionally verify their bytes and Parquet footers.

A file can contain repeated observations. Different files can describe the same
events. This is a measure of stored records. It says nothing about distinct
events, tradable opportunities or independent samples.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path, PurePosixPath

MANIFEST = Path(__file__).parent / "ledger" / "files.csv"
FIELDS = ["dataset", "path", "sha256", "bytes", "rows"]


def unsafe(
    p: str,
) -> bool:  # anything but a normalised, relative, portable, glob-free path
    pure = PurePosixPath(p)
    return (
        not pure.parts
        or pure.is_absolute()
        or str(pure) != p
        or ".." in pure.parts
        or p != p.strip()
        or not p.isprintable()
        or any(c in p for c in "\\:*?[]")
    )


def read_manifest(manifest: Path) -> tuple[list[dict], list[str]]:
    rows, errors, seen = [], [], {}
    with manifest.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != FIELDS:
            return [], [
                f"manifest header must be {','.join(FIELDS)}, got {reader.fieldnames}"
            ]
        for rec in reader:
            line = reader.line_num
            if None in rec or None in rec.values():
                errors.append(f"manifest line {line}: expected {len(FIELDS)} fields")
                continue
            checks = {
                "empty dataset": not rec["dataset"].strip(),
                "dataset and path disagree": not rec["path"].startswith(
                    rec["dataset"] + "/"
                ),
                f"unsafe path {rec['path']!r}": unsafe(rec["path"]),
                "sha256 is not 64 lowercase hex digits": not re.fullmatch(
                    "[0-9a-f]{64}", rec["sha256"]
                ),
                "bytes and rows must be non-negative integers": not all(
                    rec[c].isascii() and rec[c].isdigit() for c in ("bytes", "rows")
                ),
            }
            for kind, value in (
                ("path", rec["path"].casefold()),
                ("sha256", rec["sha256"]),
            ):
                first = seen.setdefault((kind, value), line)
                checks[f"duplicate {kind}, first on line {first}"] = first != line
            errors += [
                f"manifest line {line}: {msg}"
                for msg, failed in checks.items()
                if failed
            ]
            rows.append(rec)
    return rows, errors or ([] if rows else ["manifest lists no files"])


def verify_root(root: Path, picked: list[dict], listed: set[str]) -> list[str]:
    import duckdb

    base = root.resolve(strict=True)
    with duckdb.connect(
        ":memory:", config={"autoinstall_known_extensions": False}
    ) as con:
        return verify_files(base, picked, listed, con)


def verify_files(base, picked, listed, con):
    import duckdb

    errors = []
    for rec in picked:
        rel, target = rec["path"], base.joinpath(*PurePosixPath(rec["path"]).parts)
        if not target.is_file() or not target.resolve().is_relative_to(base):
            errors.append(
                f"{rel}: missing, not a regular file, or resolves outside the root"
            )
            continue
        sha, size = hashlib.sha256(), 0
        with target.open(
            "rb"
        ) as fh:  # one bounded-memory pass; size is bytes actually read
            while chunk := fh.read(1 << 20):
                sha.update(chunk)
                size += len(chunk)
        try:  # footer metadata only, one file at a time
            found = con.execute(
                "SELECT num_rows FROM parquet_file_metadata(?)", [str(target)]
            ).fetchall()
            rows = found[0][0] if len(found) == 1 else f"ambiguous {found}"
        except duckdb.Error as exc:
            rows = f"unreadable ({exc})"
        for what, got, want in (
            ("sha256", sha.hexdigest(), rec["sha256"]),
            ("bytes", size, int(rec["bytes"])),
            ("rows", rows, int(rec["rows"])),
        ):
            if got != want:
                errors.append(f"{rel}: {what} is {got}, manifest says {want}")
    for path in sorted(base.rglob("*")):
        rel = path.relative_to(base).as_posix()
        if (
            path.suffix.lower() == ".parquet"
            and path.is_file()
            and rel.casefold() not in listed
        ):
            errors.append(
                f"{rel}: Parquet file is not in the manifest (stray or duplicate copy)"
            )
    return errors


def audit(manifest: Path, root: Path | None = None, datasets: list[str] | None = None):
    """Return ({dataset: Counter(files, bytes, rows)}, [problems]); ValueError on a bad selection."""
    rows, errors = read_manifest(manifest)
    if errors:
        return {}, errors
    known = {rec["dataset"] for rec in rows}
    chosen = sorted(known) if datasets is None else list(dict.fromkeys(datasets))
    if not chosen or not set(chosen) <= known:
        raise ValueError(
            f"empty or unknown dataset selection {datasets}; manifest has {sorted(known)}"
        )
    counts = {name: Counter() for name in chosen}
    picked = [rec for rec in rows if rec["dataset"] in counts]
    for rec in picked:
        counts[rec["dataset"]].update(
            files=1, bytes=int(rec["bytes"]), rows=int(rec["rows"])
        )
    if root is not None:
        errors = verify_root(root, picked, {rec["path"].casefold() for rec in rows})
    return counts, errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Offline, read-only archive audit against a CSV manifest."
    )
    ap.add_argument("manifest", type=Path, nargs="?", default=MANIFEST)
    ap.add_argument(
        "--root",
        type=Path,
        help="local copy to verify by content; omit to check the manifest only",
    )
    ap.add_argument(
        "--dataset",
        action="append",
        help="audit only this dataset (repeatable, exact name)",
    )
    args = ap.parse_args(argv)
    try:
        counts, errors = audit(args.manifest, args.root, args.dataset)
    except (OSError, ValueError, csv.Error, ImportError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    union = sum(counts.values(), Counter())
    for name, c in [*counts.items(), ("[total]", union)] if counts else []:
        print(f"{name}\tfiles={c['files']:,}\tbytes={c['bytes']:,}\trows={c['rows']:,}")
    scope = (
        "manifest and file contents"
        if args.root
        else "manifest only, no file contents read"
    )
    print(
        *[f"FAIL {problem}" for problem in errors],
        f"{'FAILED' if errors else 'OK'}: {len(errors)} problem(s), checked {scope}",
        sep="\n",
        file=sys.stderr,
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
