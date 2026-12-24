import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app

PLACES = {"Pune": 5.0, "Nagpur": 20.0, "Jaipur": 35.0, "Kochi": 50.0}


def test_charts_requested_at_the_same_time_are_not_mixed_up(monkeypatch, tmp_path):
    rows = [
        {"year": year, "station_name": f"{place} well", "district_name": place, "currentlevel": level + year - 2018}
        for place, level in PLACES.items()
        for year in (2018, 2019, 2020)
    ]
    monkeypatch.setattr(app, "df", pd.DataFrame(rows))

    def draw(folder, run):
        folder.mkdir()
        monkeypatch.setattr(app, "CHART_DIR", folder)
        list(run(lambda place: app.trend_lookup(place, 2018, 2020), PLACES))
        return {f.name: f.read_bytes() for f in folder.iterdir()}

    one_by_one = draw(tmp_path / "alone", map)
    with ThreadPoolExecutor(len(PLACES)) as pool:
        together = draw(tmp_path / "together", pool.map)
    assert len(one_by_one) == len(PLACES)
    wrong = [name for name in one_by_one if together.get(name) != one_by_one[name]]
    assert wrong == []
