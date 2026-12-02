"""Self-check: the salt sensor prefers the live enriched_data value.

Run: python3 tests/test_salt_enriched.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def enriched(device: dict, *path):
    """Mirror of MyIquaEntity._enriched."""
    node = (device or {}).get("enriched_data")
    for key in path:
        if not isinstance(node, dict):
            return None
        node = node.get(key)
    return node


def salt_value(device: dict, precision=0):
    """Mirror of MyIquaSensor.native_value for the salt sensor."""
    live = enriched(device, "water_treatment", "salt_level_percent")
    if live is not None:
        return round(float(live), precision)
    prop = (device.get("properties") or {}).get("salt_level_tenths")
    raw = prop.get("value") if prop else None
    return None if raw is None else round(float(raw) * 0.1, precision)


def main() -> int:
    fixture = json.loads((ROOT / "tests" / "device_fixture.json").read_text())
    # stale raw counter says 3.0 %, live estimate says 37.5 %
    assert fixture["properties"]["salt_level_tenths"]["value"] == 30
    assert salt_value(fixture) == 38, salt_value(fixture)

    # no enriched block -> fall back to the raw property
    stripped = {k: v for k, v in fixture.items() if k != "enriched_data"}
    assert salt_value(stripped) == 3.0, salt_value(stripped)

    # enriched present but without the salt path -> also fall back
    partial = dict(fixture, enriched_data={"water_treatment": {}})
    assert salt_value(partial) == 3.0, salt_value(partial)

    print("ok: enriched salt preferred, raw fallback intact")
    return 0


if __name__ == "__main__":
    sys.exit(main())
