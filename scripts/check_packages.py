"""Check package identity and service-specific distribution metadata."""

import json
from pathlib import Path

import tomllib

ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads((ROOT / "catalog.json").read_text())
names = []
for path in sorted((ROOT / "packages").glob("*/pyproject.toml")):
    config = tomllib.loads(path.read_text())
    data = config["project"]
    if "readme" in data.get("dynamic", []):
        fragments = config["tool"]["hatch"]["metadata"]["hooks"]["fancy-pypi-readme"]["fragments"]
        assert all((path.parent / fragment["path"]).is_file() for fragment in fragments)
    else:
        assert (path.parent / data["readme"]).is_file()
    assert (path.parent / "LICENSE").is_file()
    names.append(data["name"])
assert len(names) == len(set(names)) == 1 + len(catalog["services"])
assert all(item["package"] in names for item in catalog["services"])
assert len({item["endpoint"] for item in catalog["services"]}) == len(catalog["services"])
print(f"Verified {len(names)} distributions and {len(catalog['services'])} distinct services")
