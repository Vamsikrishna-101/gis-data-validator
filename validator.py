"""Quality checks for GeoJSON data."""
import argparse
import json
import sys
from collections import Counter

from shapely.errors import GEOSException
from shapely.geometry import shape
from shapely.strtree import STRtree
from shapely.validation import explain_validity


def validate(collection: dict, id_field: str = "id", required: tuple = ()) -> list[dict]:
    """Return a list of issues, each with the feature number (from 1), check name and detail."""
    issues, geometries = [], []

    def report(number, check, detail):
        issues.append({"feature": number, "check": check, "detail": detail})

    features = collection.get("features", [])
    ids = Counter(str((f.get("properties") or {}).get(id_field)) for f in features
                  if (f.get("properties") or {}).get(id_field) is not None)

    for number, feature in enumerate(features, start=1):
        props = feature.get("properties") or {}
        for field in (id_field, *required):
            if props.get(field) in (None, ""):
                report(number, "missing_attribute", f"'{field}' is empty")
        if props.get(id_field) is not None and ids[str(props[id_field])] > 1:
            report(number, "duplicate_id", f"{id_field}={props[id_field]}")
        try:
            geometry = shape(feature["geometry"])
        except (KeyError, TypeError, ValueError, AttributeError, GEOSException) as error:
            report(number, "bad_geometry", f"could not read geometry: {error}")
            continue
        if geometry.is_empty:
            report(number, "bad_geometry", "geometry is empty")
        elif not geometry.is_valid:
            report(number, "invalid_geometry", explain_validity(geometry))
        else:
            geometries.append((number, geometry))

    if geometries:
        tree = STRtree([g for _, g in geometries])
        for i, (number, geometry) in enumerate(geometries):
            for j in sorted(tree.query(geometry)):
                if j <= i:
                    continue
                other_number, other = geometries[j]
                if geometry.equals(other):
                    report(other_number, "duplicate_geometry", f"same as feature {number}")
                elif geometry.geom_type.endswith("Polygon") and other.geom_type.endswith("Polygon") \
                        and geometry.intersection(other).area > 0:
                    report(other_number, "overlap", f"overlaps feature {number}")
    return issues


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check a GeoJSON file for quality problems.")
    parser.add_argument("file")
    parser.add_argument("--id-field", default="id")
    parser.add_argument("--require", nargs="*", default=[], help="attributes that must be filled")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as handle:
        issues = validate(json.load(handle), args.id_field, tuple(args.require))
    if args.json:
        print(json.dumps(issues, indent=2))
    else:
        for issue in issues:
            print(f"Feature {issue['feature']:>3}  {issue['check']:<20} {issue['detail']}")
        print(f"{len(issues)} issue(s) found")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
