"""Compare dated single-season enterprise budgets. Run with a JSON file argument."""

import argparse
import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

Amount = Annotated[Decimal, Field(ge=0, allow_inf_nan=False)]
Label = Annotated[str, Field(min_length=1)]
CATEGORIES = {
    "labour",
    "seed",
    "fertilizer",
    "irrigation",
    "machinery",
    "harvest",
    "transport",
}
SCENARIOS = ("downside", "central", "upside")


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Cost(Record):
    category: Label
    uzs_ha: Amount
    cash: bool
    fixed: bool
    date: date
    source: Label


class Sale(Record):
    sold_t_ha: Amount
    uzs_t: Amount
    date: date
    source: Label


class Ledger(Record):
    costs: list[Cost]
    sales: Annotated[list[Sale], Field(min_length=1)]
    all_variable_costs_covered: bool
    all_cash_payments_covered: bool
    all_fixed_costs_covered: bool


class Candidate(Record):
    screening: Literal["suitable", "unsuitable", "insufficient_evidence"]
    scenarios: dict[Literal["downside", "central", "upside"], dict]


class Comparison(Record):
    region: Label
    start: date
    end: date
    area_ha: Annotated[Amount, Field(gt=0)]
    budget_uzs: Amount
    crops: dict[Label, Candidate]


def evaluate(plan: Comparison, ledger: Ledger) -> dict:
    missing = sorted(CATEGORIES - {c.category for c in ledger.costs if not c.fixed})
    if not ledger.all_variable_costs_covered:
        missing.append("complete variable costs")
    if not ledger.all_cash_payments_covered:
        missing.append("complete cash payments")
    if any(
        not plan.start <= item.date <= plan.end
        for item in [*ledger.costs, *ledger.sales]
    ):
        missing.append("payments and receipts within comparison period")
    if missing:
        return {"missing": missing}

    variable = sum(c.uzs_ha for c in ledger.costs if not c.fixed)
    fixed = sum(c.uzs_ha for c in ledger.costs if c.fixed)
    tonnes = sum(s.sold_t_ha for s in ledger.sales)
    revenue = sum(s.sold_t_ha * s.uzs_t for s in ledger.sales)
    amounts = {
        "revenue": revenue,
        "variable_cost": variable,
        "gross_margin": revenue - variable,
    }
    if ledger.all_fixed_costs_covered:
        amounts["net_profit"] = revenue - variable - fixed

    # Pay expenses before receiving same-day proceeds.
    events = [(c.date, 0, -c.uzs_ha) for c in ledger.costs if c.cash]
    events.extend((s.date, 1, s.sold_t_ha * s.uzs_t) for s in ledger.sales)
    balance = peak = Decimal(0)
    for _, _, change in sorted(events):
        balance += change
        peak = max(peak, -balance)
    required = peak * plan.area_ha
    return {
        "per_ha_uzs": amounts,
        "field_uzs": {key: value * plan.area_ha for key, value in amounts.items()},
        "peak_cash_uzs": required,
        "affordable": required <= plan.budget_uzs,
        "gross_margin_break_even_uzs_t": variable / tonnes if tonnes else None,
    }


def compare(plan: Comparison) -> dict:
    if plan.start > plan.end:
        raise ValueError("Comparison end precedes start")
    results = {}
    rankings = {}
    for name in SCENARIOS:
        rows = {}
        eligible = []
        for crop, candidate in plan.crops.items():
            try:
                ledger = Ledger.model_validate(candidate.scenarios.get(name, {}))
                row = evaluate(plan, ledger)
            except ValidationError as exc:
                row = {
                    "missing": [
                        ".".join(map(str, e["loc"])) + ": " + e["msg"]
                        for e in exc.errors()
                    ]
                }
            rows[crop] = {**row, "screening": candidate.screening}
            if candidate.screening == "suitable" and row.get("affordable"):
                eligible.append(crop)
        rankings[name] = sorted(
            eligible, key=lambda c: (-rows[c]["field_uzs"]["gross_margin"], c)
        )
        results[name] = rows
    return {
        "region": plan.region,
        "start": plan.start,
        "end": plan.end,
        "area_ha": plan.area_ha,
        "budget_uzs": plan.budget_uzs,
        "scenarios": results,
        "rankings": rankings,
        "ranking_changed_from_central": {
            s: rankings[s] != rankings["central"] for s in SCENARIOS
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            compare(Comparison.model_validate_json(args.file.read_bytes())),
            default=str,
            indent=2,
        )
    )
