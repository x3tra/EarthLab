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


def _bundled_prices():
    with PRICE_TABLE.open(newline="") as source:
        return list(csv.DictReader(source))


def price_rows(folder=None):
    """Prefer archived rows; explicitly fill missing legacy price benchmarks.

    Filling only gaps preserves existing historical prices. Nonseasonal
    wholesale quotes are scenario references, not invented monthly observations.
    """
    bundled = _bundled_prices()
    if folder is None:
        return bundled
    snapshot = folder / PRICE_SNAPSHOT
    if snapshot.is_symlink():
        return bundled
    try:
        saved = json.loads(snapshot.read_text())
    except FileNotFoundError:
        return bundled

    by_key = {(r["crop"], str(r["sale_month"]), r["source"]): r for r in bundled}
    fallback = {(r["crop"], str(r["sale_month"])): r for r in bundled
                if r.get("price_kind") == "nonseasonal_wholesale"}
    result = []
    represented = set()
    for row in saved:
        key = (row["crop"], str(row["sale_month"]), row["source"])
        replacement = by_key.get(key)
        if not row.get("base_uzs_t"):
            replacement = fallback.get(key[:2]) or replacement
            if replacement and replacement.get("base_uzs_t"):
                row = {**replacement, "snapshot_origin": "bundled_gap_fill"}
        # Never mix extrema from a different historical sample.
        elif (
            (not row.get("low_uzs_t") or not row.get("high_uzs_t"))
            and replacement
            and all(str(row.get(k)) == str(replacement.get(k))
                    for k in ("years", "n", "base_uzs_t"))
        ):
            row = {**replacement, "snapshot_origin": "bundled_gap_fill"}
        represented.add((row["crop"], str(row["sale_month"])))
        result.append(row)
    for key, row in fallback.items():
        if key not in represented:
            result.append({**row, "snapshot_origin": "bundled_gap_fill"})
    return result
