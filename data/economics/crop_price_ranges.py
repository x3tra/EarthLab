"""Build monthly historical benchmarks from archived, nominal price observations."""

import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent


def export():
    catalog = json.loads((ROOT.parent / "crop_catalog/index.json").read_text())
    snapshots = json.loads((ROOT / "wholesale-price-snapshots.json").read_text())
    series = defaultdict(lambda: defaultdict(dict))
    with (ROOT / "producer-prices-uz.csv").open() as source:
        for row in csv.DictReader(source):
            year, month = row["period"].split("-")
            series[row["crop"], "FAOSTAT", row["item"]][month][year] = Decimal(row["uzs_t"])
    with (ROOT / "regional-market-prices.csv").open() as source:
        for row in csv.DictReader(source):
            year, month = row["month"].split("-M")
            if row["region"] == "Khorezm" and year >= "2022" and row["market_uzs_kg"]:
                price = Decimal(row["market_uzs_kg"]) * 1000
                series[row["crop"], "SIAT_3783", row["crop"]][month][year] = price
    with (ROOT / "khorezm-alternatives.csv").open() as source:
        for row in csv.DictReader(source):
            year, month = row["month"].split("-M")
            crop = row["crop"]
            series[crop, "SIAT_3783", crop][month][year] = Decimal(row["market_uzs_kg"]) * 1000
    with (ROOT / "crop-price-ranges.csv").open("w", newline="") as dest:
        writer = csv.writer(dest, lineterminator="\n")
        writer.writerow(["crop", "source", "item", "sale_month", "years", "n",
                         "low_uzs_t", "base_uzs_t", "high_uzs_t", "price_kind",
                         "observed_on", "region", "url", "note"])
        crops = {Path(entry["path"]).parent.name for entry in catalog}
        for crop in sorted(crops | {"cabbage", "garlic"}):
            keys = sorted(key for key in series if key[0] == crop)
            for month in range(1, 13):
                observed = False
                for key in keys:
                    values = series[key][f"{month:02}"]
                    prices = list(values.values())
                    if not prices:
                        continue
                    observed = True
                    # Descriptive extrema, not a predictive interval; n stays visible.
                    kind = "monthly_history" if len(prices) >= 3 else "sparse_monthly_history"
                    region = "Uzbekistan producers" if key[1] == "FAOSTAT" else "Khorezm dehkan markets"
                    url = ("https://www.fao.org/faostat/en/#data/PP" if key[1] == "FAOSTAT"
                           else "https://siat.stat.uz/data/3783/?lang=en")
                    note = "Observed min/median/max; fewer than three years." if len(prices) < 3 else ""
                    writer.writerow([*key, month, "|".join(sorted(values)), len(prices),
                                     min(prices), median(prices), max(prices), kind, "", region, url, note])
                if not observed:
                    quote = snapshots.get(crop)
                    if not quote:
                        writer.writerow([crop, "missing", "", month, "", 0, "", "", "",
                                         "missing", "", "", "", "No comparable observation."])
                        continue
                    low = Decimal(quote["low_uzs_kg"]) * 1000
                    high = Decimal(quote["high_uzs_kg"]) * 1000
                    if not 0 < low <= high:
                        raise ValueError(f"Invalid wholesale quote for {crop}")
                    writer.writerow([crop, quote["source"], quote["item"], month,
                                     quote["observed_on"][:4], quote["n"], low, (low + high) / 2, high,
                                     "nonseasonal_wholesale", quote["observed_on"], quote["region"],
                                     quote["url"], quote["note"]])


if __name__ == "__main__":
    export()
