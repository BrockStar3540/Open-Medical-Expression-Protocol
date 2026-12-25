"""Illustrative capability. No network, patient data, authority or payment path."""
import json
from pathlib import Path


def suggest(payload, *, confirmed=False, schema="omep-extension-1"):
    if confirmed is not True:
        return {"error": "not_enabled"}
    if schema != "omep-extension-1":
        return {"error": "unsupported_version"}
    if type(payload) is not dict or payload != {"id": "demo:headache"}:
        return {"error": "outside_scope"}
    return {"id": payload["id"], "display": "Example label for review",
            "verified": False, "provenance": "fictional teaching fixture",
            "capability": "illustrate-label", "version": "1.0.0"}


if __name__ == "__main__":
    manifest = json.loads(Path(__file__).with_name("plugin-manifest.json").read_bytes())
    print(json.dumps(suggest({"id": manifest["allowedIds"][0]})))
