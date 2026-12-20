"""Offline seasonal weather checks, including leap days and independent gaps."""

import json
from datetime import date

import pytest

from earthlab import collection
from earthlab.weather import RAIN, TEMPERATURE, summarize_weather

START = date(2024, 2, 28)
END = date(2024, 3, 1)


@pytest.fixture
def raw():
    return {
        "timezone": "Asia/Tashkent",
        "daily_units": {TEMPERATURE: "°C", RAIN: "mm"},
        "daily": {
            "time": ["2024-02-28", "2024-02-29", "2024-03-01"],
            TEMPERATURE: [-3, 0, 6],
            RAIN: [0, 0.5, 1.5],
        },
    }


def test_leap_day_and_missing_precipitation(raw):
    summary = summarize_weather(raw, START, END)
    assert summary["complete"]
    assert summary["seasonal"]["precipitation_mm"] == 2
    raw["daily"][RAIN][1] = None
    partial = summarize_weather(raw, START, END)
    assert partial["seasonal"]["mean_temperature_c"] == 1
    assert partial["seasonal"]["precipitation_mm"] is None
    assert partial["seasonal"]["missing_days"][RAIN] == 1
    assert partial["data_sha256"] != summary["data_sha256"]


def test_ongoing_season(raw):
    partial = summarize_weather(raw, START, date(2024, 3, 31))
    assert partial["seasonal"]["missing_days"][TEMPERATURE] == 30
    assert partial["seasonal"]["mean_temperature_c"] is None


@pytest.mark.parametrize(
    "issue", ["unit", "duplicate", "outside", "negative", "nan", "timezone"]
)
def test_invalid_response(raw, issue):
    if issue == "unit":
        raw["daily_units"][RAIN] = "inch"
    elif issue == "duplicate":
        raw["daily"]["time"][1] = "2024-02-28"
    elif issue == "outside":
        raw["daily"]["time"][-1] = "2024-03-02"
    elif issue == "timezone":
        raw["timezone"] = "GMT"
    else:
        raw["daily"][RAIN][0] = -1 if issue == "negative" else float("nan")
    with pytest.raises(ValueError):
        summarize_weather(raw, START, END)


def test_legacy_cache_and_corruption(raw, tmp_path, monkeypatch):
    path = tmp_path / "weather.json"
    path.write_text(json.dumps({"data": raw, "complete": True}))
    record = {"season_start": START.isoformat(), "season_end": END.isoformat()}
    result = collection.weather_for_season(None, path, record)
    assert result["seasonal"]["mean_temperature_c"] == 1
    result["data"]["daily"][RAIN][0] = 100
    path.write_text(json.dumps(result))
    monkeypatch.setattr(collection, "acquire_weather", lambda *_: "refresh")
    assert collection.weather_for_season(None, path, record) == "refresh"
    assert not path.exists()


def test_refresh_keeps_partial_version(raw, tmp_path, monkeypatch):
    raw["daily"][RAIN][1] = None
    path = tmp_path / "weather.json"
    path.write_text(json.dumps({"data": raw}))
    record = {"season_start": START.isoformat(), "season_end": END.isoformat()}
    monkeypatch.setattr(collection, "acquire_weather", lambda *_: "new version")
    assert collection.weather_for_season(None, path, record) == "new version"
    history = list((tmp_path / "weather-history").glob("*.json"))
    assert len(history) == 1
    previous = json.loads(history[0].read_text())
    assert previous["seasonal"]["precipitation_mm"] is None
    assert previous["data_sha256"] == history[0].stem
