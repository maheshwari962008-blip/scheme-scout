"""Deterministic eligibility rules. The AI never decides the status."""
import json
import math
from pathlib import Path

SCHEMES = {s["id"]: s for s in json.loads(
    (Path(__file__).parent / "schemes.json").read_text(encoding="utf-8"))}


def check_rule(value, rule):
    if value in (None, "", "unknown"):
        return "UNKNOWN"
    if rule["op"] == "lt":
        try:
            number = float(value)
        except (TypeError, ValueError):
            return "UNKNOWN"
        if not math.isfinite(number) or number < 0:
            return "UNKNOWN"
        return "PASS" if number < rule["value"] else "FAIL"
    if rule["op"] == "in":
        return "PASS" if value in rule["value"] else "FAIL"
    return "PASS" if value == rule["value"] else "FAIL"


def evaluate(scheme_id, profile):
    scheme = SCHEMES[scheme_id]
    criteria = [{"label": r["label"], "state": check_rule(profile.get(r["field"]), r)}
                for r in scheme["rules"]]
    states = {c["state"] for c in criteria}
    if "FAIL" in states:
        status = "NOT_ELIGIBLE"
    elif "UNKNOWN" in states:
        status = "MORE_INFORMATION_NEEDED"
    else:
        status = "ELIGIBLE"

    note = ""
    review = scheme.get("review_if")
    if review and status != "ELIGIBLE" and profile.get(review["field"]) == review["value"]:
        status, note = "MORE_INFORMATION_NEEDED", review["note"]

    return {"status": status, "criteria": criteria, "note": note}
