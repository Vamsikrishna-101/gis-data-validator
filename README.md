# 🗺️ GIS Data Validator

![Tests](https://github.com/Vamsikrishna-101/gis-data-validator/actions/workflows/tests.yml/badge.svg)

A command-line tool that finds quality problems in GeoJSON data before it reaches a map.

![Screenshot](docs/screenshot.png)

## Checks
| Check | Finds |
|---|---|
| `invalid_geometry` | Self-intersections and other broken shapes |
| `bad_geometry` | Missing, empty or unreadable geometry |
| `duplicate_geometry` | The same shape stored twice |
| `overlap` | Polygons that cover the same area |
| `duplicate_id` | Repeated identifiers |
| `missing_attribute` | Required fields left empty |

## Web interface
```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:8000

## Command line
```bash
pip install -r requirements.txt
python validator.py sample_data/plots.geojson --require name
```

## Sample output
```
Feature   2  duplicate_id         id=2
Feature   3  duplicate_id         id=2
Feature   4  missing_attribute    'name' is empty
Feature   5  invalid_geometry     Self-intersection[7.5 0.5]
Feature   2  overlap              overlaps feature 1
Feature   6  duplicate_geometry   same as feature 1
Feature   6  overlap              overlaps feature 2
7 issue(s) found
```

## Tech stack
Python, Shapely (STRtree spatial index), pytest

The sample data is made up for demonstration.

## Quick start on Windows
Double-click `run.bat`.
