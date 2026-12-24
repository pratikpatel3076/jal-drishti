import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app


def test_two_unchanged_wells_in_one_district_show_no_change(monkeypatch, tmp_path):
    rows = [
        {"year": year, "station_name": well, "district_name": "Pune", "currentlevel": level}
        for well, level in (("Shallow well", 5.0), ("Deep well", 20.0))
        for year in (2018, 2019, 2020)
    ]
    monkeypatch.setattr(app, "df", pd.DataFrame(rows))
    monkeypatch.setattr(app, "CHART_DIR", tmp_path)
    _, answer = app.trend_lookup("Pune", 2018, 2020)
    assert "Total Change: +0.00 meters" in answer
    assert answer.count("2018: ") == 1


def test_years_can_be_typed_in_any_order(monkeypatch, tmp_path):
    rows = [
        {"year": year, "station_name": "Well", "district_name": "Pune", "currentlevel": level}
        for year, level in ((2018, 5.0), (2019, 6.0), (2020, 7.0))
    ]
    monkeypatch.setattr(app, "df", pd.DataFrame(rows))
    monkeypatch.setattr(app, "CHART_DIR", tmp_path)
    monkeypatch.setattr(app, "groq_client", None)
    forward = app.handle_query("Trends in Pune from 2018 to 2020")
    assert "Total Change: +2.00 meters" in forward["answer"]
    assert app.handle_query("Trends in Pune from 2020 to 2018") == forward
    assert app.handle_query("Trends in Pune in 2018, 2019 and 2020") == forward
