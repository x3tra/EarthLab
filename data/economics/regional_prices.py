"""Export SIAT regional market observations and comparable December prices."""

import csv
from decimal import Decimal
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
URL = "https://api.siat.stat.uz/media/uploads/sdmx/sdmx_data_{}.json"
REGIONS = dict(
    enumerate(
        [
            "Andijan",
            "Bukhara",
            "Jizzakh",
            "Kashkadarya",
            "Navoi",
            "Namangan",
            "Samarkand",
            "Surkhandarya",
            "Syrdarya",
            "Tashkent city",
            "Tashkent region",
            "Fergana",
            "Khorezm",
            "Karakalpakstan",
        ],
        3771,
    )
)
CROPS = {
    "Barley": "barley",
    "Wheat": "wheat",
    "Corn": "maize",
    "Potatoes": "potato",
    "Carrot": "carrot",
    "Onion": "onion",
    "Cucumbers": "cucumber",
    "Tomatoes": "tomato",
}
BASE = 2025


def fetch(series):
    response = requests.get(URL.format(series), timeout=30)
    response.raise_for_status()
    return response.json()[0]["data"]


def december_factor(year, indices):
    factor = Decimal(1)
    for step in range(year + 1, BASE + 1):
        factor *= Decimal(str(indices[str(step)])) / 100
    return factor


def export():
    indices = next(row for row in fetch(3003) if row["Code"] == "1700")
    rows = []
    for series, region in REGIONS.items():
        for item in fetch(series):
            crop = CROPS.get(item["Klassifikator_en"])
            if crop is None:
                continue
            for period, price in item.items():
                if "-M" not in period:
                    continue
                year, month = map(int, period.split("-M"))
                nominal = Decimal(str(price)) if price and price > 0 else None
                adjusted = None
                if nominal is not None and month == 12 and year <= BASE:
                    adjusted = round(nominal * december_factor(year, indices), 2)
                rows.append((region, crop, period, nominal, adjusted, series))
    with (ROOT / "regional-market-prices.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "region",
                "crop",
                "month",
                "market_uzs_kg",
                "dec_2025_uzs_kg",
                "siat_series",
            ]
        )
        writer.writerows(rows)


if __name__ == "__main__":
    export()
