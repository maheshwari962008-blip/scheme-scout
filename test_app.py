from app import app
from engine import evaluate

GIRL = {"gender": "female", "school": "government", "continuous": "yes", "higher_ed": "yes"}
FAMILY = {"resident": "yes", "family_card": "yes", "income": "100000"}


def status(scheme, profile):
    return evaluate(scheme, profile)["status"]


def test_eligible():
    assert status("pudhumai_penn", GIRL) == "ELIGIBLE"


def test_private_school_fails():
    assert status("pudhumai_penn", {**GIRL, "school": "private"}) == "NOT_ELIGIBLE"


def test_missing_is_not_fail():
    assert status("pudhumai_penn", {**GIRL, "higher_ed": ""}) == "MORE_INFORMATION_NEEDED"


def test_income_boundary():
    assert status("cmchis", {**FAMILY, "income": "119999"}) == "ELIGIBLE"
    assert status("cmchis", {**FAMILY, "income": "120000"}) == "NOT_ELIGIBLE"


def test_bad_income():
    for bad in ["-5", "nan", "abc"]:
        assert status("cmchis", {**FAMILY, "income": bad}) == "MORE_INFORMATION_NEEDED"


def test_special_cases_need_review():
    assert status("cmchis", {**FAMILY, "income": "500000", "special_case": "yes"}) == "MORE_INFORMATION_NEEDED"
    assert status("tamil_pudhalvan", {**GIRL, "gender": "transgender"}) == "MORE_INFORMATION_NEEDED"


def test_api(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    client = app.test_client()
    assert client.get("/").status_code == 200
    ok = client.post("/api/check", json={"scheme_id": "pudhumai_penn", "profile": GIRL})
    assert ok.get_json()["status"] == "ELIGIBLE"
    assert client.post("/api/check", json={"scheme_id": "x", "profile": {}}).status_code == 404
    assert client.post("/api/check", json={}).status_code == 400
