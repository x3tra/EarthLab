"""Read historical price benchmarks and preserve them with field downloads."""

import csv
import json
from pathlib import Path

PRICE_TABLE = Path(__file__).resolve().parents[2] / "data/economics/crop-price-ranges.csv"
PRICE_SNAPSHOT = "crop-prices.json"


REFERENCE_TABLE = PRICE_TABLE.with_name("reference-economics.json")


def reference_economics(folder=None):
    """Read published budgets and dated market quotes for crop cards."""
    if folder is not None:
        saved = folder / REFERENCE_TABLE.name
        if not saved.is_symlink():
            try:
                return json.loads(saved.read_text())
            except FileNotFoundError:
                pass
    return json.loads(REFERENCE_TABLE.read_text())


def price_rows(folder=None):
    """Prefer the saved price table for reproducible field analysis."""
    if folder is not None:
        snapshot = folder / PRICE_SNAPSHOT
        if not snapshot.is_symlink():
            try:
                return json.loads(snapshot.read_text())
            except FileNotFoundError:
                pass
    with PRICE_TABLE.open(newline="") as source:
        return list(csv.DictReader(source))
