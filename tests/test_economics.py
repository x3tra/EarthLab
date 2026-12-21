"""Reproduce the M5 hand calculations and cash timing edge cases."""

from pathlib import Path

from earthlab.economics import Comparison, compare

EXAMPLE = Path(__file__).resolve().parents[1] / "data/economics/hand-check.json"


def test_hand_example():
    plan = Comparison.model_validate_json(EXAMPLE.read_bytes())
    report = compare(plan)
    central = report["scenarios"]["central"]
    assert central["wheat"]["field_uzs"]["gross_margin"] == 11_000_000
    assert central["wheat"]["peak_cash_uzs"] == 18_000_000
    assert central["barley"]["peak_cash_uzs"] == plan.budget_uzs
    assert central["barley"]["per_ha_uzs"]["gross_margin"] == 5_000_000
    assert central["barley"]["gross_margin_break_even_uzs_t"] == 1_750_000
    assert "net_profit" not in central["barley"]["field_uzs"]
    assert report["rankings"]["central"] == ["barley"]
    assert (
        report["scenarios"]["downside"]["barley"]["field_uzs"]["gross_margin"]
        == -2_000_000
    )
    plan.budget_uzs -= 1
    assert compare(plan)["rankings"]["central"] == []


def test_timing_coverage_and_ranking_change():
    plan = Comparison.model_validate_json(EXAMPLE.read_bytes())
    ledger = plan.crops["wheat"].scenarios["upside"]
    ledger["sales"][0]["date"] = "2025-01-01"
    for cost in ledger["costs"][3:]:
        cost["date"] = "2025-06-30"
    ledger["costs"].append(
        dict(ledger["costs"][0], fixed=True, category="depreciation")
    )
    ledger["all_fixed_costs_covered"] = True
    result = compare(plan)
    wheat = result["scenarios"]["upside"]["wheat"]
    assert wheat["field_uzs"]["net_profit"] == 16_000_000
    assert wheat["peak_cash_uzs"] == 6_000_000
    assert result["ranking_changed_from_central"]["upside"]
    plan.crops["barley"].screening = "insufficient_evidence"
    ledger["costs"].pop(0)
    result = compare(plan)
    assert result["scenarios"]["upside"]["wheat"]["missing"] == ["labour"]
    assert result["rankings"]["upside"] == []
