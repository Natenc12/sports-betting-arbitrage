"""Compile both research instruments in a temporary directory and replay tiny synthetic tapes."""

from __future__ import annotations

import csv
import io
import shutil
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from .tables import require

NATIVE = Path(__file__).parent / "native"
QUOTE = struct.Struct("<iiiiqqd")
ORDER_BOOK = struct.Struct("<dddiiii")


def build(program, folder):
    compiler = shutil.which("c++")
    if not compiler:
        raise RuntimeError("The native examples require a C++17 compiler named c++")
    exe = folder / program
    subprocess.run(
        [
            compiler,
            "-std=c++17",
            "-O3",
            "-Wall",
            "-Wextra",
            "-pedantic",
            str(NATIVE / (program + ".cpp")),
            "-o",
            str(exe),
        ],
        check=True,
    )
    return exe


def output(exe, *inputs):
    return subprocess.run(
        [str(exe), *map(str, inputs)], text=True, capture_output=True, check=True
    ).stdout


def run(folder):
    # A third book arrives one millisecond after the original pair.
    screen = build("screen", folder)
    output(screen, "--selftest")
    tape = folder / "board.bin"
    with tape.open("xb") as f:
        for stream, price in enumerate([0.48, 0.55, 0.54, 0.50, 0.49, 0.53]):
            f.write(QUOTE.pack(0, 0, 1, stream, 10 + (stream >= 4), 1_000_000, price))
    decisions = [line.split() for line in output(screen, tape).splitlines()]
    expected = [
        ["0", "0", "1", str(age), *decision.split()]
        for age in (5, 60, 120, 900)
        for decision in ("0 10 0 1 0 -1", "1 11 0 1 1 2")
    ]
    require(decisions == expected, "Opening or backup decision changed")

    # Two independent games. A conflicted quote can recover. An expired one cannot be used.
    bench = build("benchmark", folder)
    catalog = folder / "catalog.txt"
    catalog.write_text(
        "4\n0 0 0 0.5 0.05 0 9000\n0 0 1 1.5 0.05 0 9000\n"
        "1 0 0 0.5 0.05 0 9000\n1 0 1 1.5 0.05 0 9000\n",
        encoding="ascii",
    )
    book = folder / "exchange.bin"
    with book.open("xb") as f:
        # bid, ask, visible quantity, time, original timestamp, token, collision
        for row in [
            (0.40, 0.45, 10, 1, 1, 0, 0),
            (0.41, 0.48, 10, 1, 1, 1, 1),
            (0.40, 0.45, 10, 1, 1, 2, 0),
            (0.42, 0.48, 10, 2, 2, 1, 0),
            (0.41, 0.48, 10, 5002, 5002, 3, 0),
        ]:
            f.write(ORDER_BOOK.pack(*row))
    trials = list(csv.reader(io.StringIO(output(bench, catalog, book))))
    require(len(trials) == 12, "Expected two games on six passes")
    for index, result in enumerate(trials):
        target = (
            index // 2,
            index % 2,
            *((2, 0, 1, 5) if index % 2 == 0 else (-1, -1, -1, -1)),
            5,
            4,
        )
        require(
            tuple(map(int, result[:8])) == target,
            "Unexpected decision, collision or expiry behavior",
        )


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        run(Path(directory))
    print("Synthetic tapes passed. No historical speed or fill was measured.")
