"""Offline coverage and provenance checks; no third-party dependencies."""
import csv
import json
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from earthlab.prices import PRICE_SNAPSHOT, price_rows

ROOT = Path(__file__).resolve().parents[1]


class PriceCoverageTests(TestCase):
    def test_all_catalogue_crops_have_all_months_and_positive_ranges(self):
        catalog = json.loads((ROOT / "data/crop_catalog/index.json").read_text())
        rows = price_rows()
        for entry in catalog:
            crop = Path(entry["path"]).parent.name
            selected = [row for row in rows if row["crop"] == crop]
            self.assertEqual({int(row["sale_month"]) for row in selected}, set(range(1, 13)))
        for row in rows:
            low, base, high = (Decimal(row[k]) for k in ("low_uzs_t", "base_uzs_t", "high_uzs_t"))
            self.assertTrue(0 < low <= base <= high)
            self.assertTrue(row["url"].startswith("https://"))
            self.assertGreater(int(row["n"]), 0)

    def test_wholesale_references_are_not_monthly_observations(self):
        rows = price_rows()
        for crop, expected in (("chickpea", "20000000"), ("common_bean", "20733300")):
            matching = [r for r in rows if r["crop"] == crop]
            self.assertEqual(len(matching), 12)
            self.assertEqual({r["price_kind"] for r in matching}, {"nonseasonal_wholesale"})
            self.assertEqual(len({r["observed_on"] for r in matching}), 1)
            self.assertEqual({Decimal(r["base_uzs_t"]) for r in matching}, {Decimal(expected)})
            self.assertEqual({r["source"] for r in matching}, {"WHOLESALE_SNAPSHOT"})
        self.assertTrue(all("dry seed" in r["item"] for r in rows if r["crop"] == "common_bean"))

    def test_sesame_extrema_match_archived_two_years(self):
        with (ROOT / "data/economics/producer-prices-uz.csv").open() as file:
            archive = [r for r in csv.DictReader(file) if r["crop"] == "sesame"]
        for row in (r for r in price_rows() if r["crop"] == "sesame"):
            actual = [Decimal(r["uzs_t"]) for r in archive
                      if int(r["period"].split("-")[1]) == int(row["sale_month"])]
            self.assertEqual(Decimal(row["low_uzs_t"]), min(actual))
            self.assertEqual(Decimal(row["high_uzs_t"]), max(actual))
            self.assertEqual(row["price_kind"], "sparse_monthly_history")
            self.assertEqual(int(row["n"]), 2)

    def test_archived_snapshot_only_fills_gaps(self):
        rows = price_rows()
        historical = next(r for r in rows if r["crop"] == "barley")
        historical = {**historical, "base_uzs_t": "123456"}
        sesame = next(r for r in rows if r["crop"] == "sesame")
        older = {**sesame, "low_uzs_t": "", "high_uzs_t": ""}
        missing = {"crop": "chickpea", "sale_month": "1", "source": "missing", "base_uzs_t": ""}
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            original = json.dumps([historical, older, missing])
            path = folder / PRICE_SNAPSHOT
            path.write_text(original)
            result = price_rows(folder)
            self.assertEqual(result[0], historical)
            self.assertEqual(result[1]["snapshot_origin"], "bundled_gap_fill")
            self.assertEqual(result[1]["low_uzs_t"], sesame["low_uzs_t"])
            self.assertEqual(result[2]["base_uzs_t"], "20000000")
            self.assertEqual(result[2]["snapshot_origin"], "bundled_gap_fill")
            self.assertEqual(path.read_text(), original)
