"""Small, deterministic aggregations on published results. No external data access."""

from __future__ import annotations

import csv
from decimal import Decimal
from pathlib import Path

LEDGER = Path(__file__).parent / "ledger"


def read(name, **filters):
    with (LEDGER / (name + ".csv")).open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if not filters.keys() <= set(reader.fieldnames or ()):
            raise KeyError(f"Unknown column in {name}")
        return [
            row
            for row in reader
            if all(row[col] == str(value) for col, value in filters.items())
        ]


def total(rows, column):
    return sum((Decimal(row[column]) for row in rows), Decimal(0))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(x, y, context, tolerance="1e-7"):
    require(
        abs(Decimal(str(x)) - Decimal(str(y))) <= Decimal(tolerance),
        f"{context} differs. Got {x}, expected {y}",
    )


def unique(rows, *columns):
    result = {}
    for row in rows:
        key = tuple(row[column] for column in columns)
        require(key not in result, f"Duplicate key {columns}={key}")
        result[key] = row
    return result
