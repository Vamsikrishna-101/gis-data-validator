import json
from pathlib import Path

from validator import main, validate

SAMPLE = Path(__file__).parent.parent / "sample_data" / "plots.geojson"


def test_sample_data_finds_each_problem():
    issues = validate(json.loads(SAMPLE.read_text()), required=("name",))
    checks = {(i["feature"], i["check"]) for i in issues}
    assert {(2, "overlap"), (2, "duplicate_id"), (3, "duplicate_id"), (4, "missing_attribute"),
            (5, "invalid_geometry"), (6, "duplicate_geometry")} <= checks


def test_clean_data_has_no_issues():
    feature = {"properties": {"id": 1}, "geometry": {"type": "Point", "coordinates": [0, 0]}}
    assert validate({"features": [feature]}) == []


def test_missing_geometry_is_reported():
    issues = validate({"features": [{"properties": {"id": 1}, "geometry": None}]})
    assert issues[0]["check"] == "bad_geometry"


def test_cli_exit_code():
    assert main([str(SAMPLE)]) == 1
