# Scheme Scout

A small Tamil Nadu government scheme eligibility explorer (MVP).
A rule engine decides the result; Google Gemini (optional) only explains it in Tamil or English.

**Informational only.** Not a government portal. Final eligibility is decided by the department.

## Schemes
- Pudhumai Penn
- Tamil Pudhalvan
- CM Comprehensive Health Insurance (CMCHIS)

## Run
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## AI explanation (optional)
Copy `.env.example` to `.env` and fill in your Gemini API key and a model name from Google AI Studio.
Never commit `.env`.

## Test
```bash
pytest
```

## Structure
`app.py` (Flask + Gemini), `engine.py` (rules), `schemes.json` (data and sources), `templates/` (UI).

## Limitations
- Only 3 schemes. Rules are simplified and were checked on 2026-12-24; verify before relying on them.
- The CMCHIS source page also has a line mentioning a Rs 72,000 limit, which conflicts with its Rs 1,20,000 limit. This app uses Rs 1,20,000.
- Document lists are indicative.
- Keyword/vector retrieval (RAG), SQLite and more schemes are future work.
