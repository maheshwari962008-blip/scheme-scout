import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from engine import SCHEMES, evaluate

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


def explain(scheme, result, language):
    """Optional Gemini explanation. Returns "" if no key or the call fails."""
    key, model = os.getenv("GEMINI_API_KEY"), os.getenv("GEMINI_MODEL")
    if not key or not model:
        return ""
    lang = "Tamil" if language == "ta" else "English"
    prompt = (
        f"Explain this scheme eligibility result in simple {lang}, under 80 words. "
        "Use ONLY the data below. Do not change the status or add any rule, amount, "
        "date or link.\n"
        f"<data>{scheme['name']} | {scheme['benefit']} | {result}</data>"
    )
    try:
        from google import genai
        client = genai.Client(api_key=key, http_options={"timeout": 15000})
        return client.models.generate_content(model=model, contents=prompt).text or ""
    except Exception as exc:
        app.logger.warning("Gemini failed: %s", type(exc).__name__)
        return ""


@app.get("/")
def home():
    return render_template("index.html", schemes=SCHEMES.values())


@app.post("/api/check")
def check():
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not isinstance(body.get("profile"), dict):
        return jsonify(error="INVALID_INPUT"), 400
    scheme_id = body.get("scheme_id")
    if not isinstance(scheme_id, str) or scheme_id not in SCHEMES:
        return jsonify(error="SCHEME_NOT_FOUND"), 404
    scheme = SCHEMES[scheme_id]
    profile = {k: v for k, v in body["profile"].items() if isinstance(v, str)}
    result = evaluate(scheme_id, profile)
    result["explanation"] = explain(scheme, result, body.get("language"))
    result["documents"] = scheme["documents"]
    result["source"] = scheme["source"]
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=False)
