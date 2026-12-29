# AI Tutor (RAG + Images)

## Run
Needs Python 3.10+ and Ollama.

    ollama pull llama3.2:3b
    ollama pull nomic-embed-text
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app

Open http://localhost:8000. Tests: `python -m pytest`

## Images
Put diagrams in `images/` and edit `images/images.json` so each file name and description matches what you see. Entries with missing files are skipped. Restart after changes.

## Tune
Run `python evaluate.py TOPIC_ID`, then set `MIN_SIM` between the in-scope and out-of-scope scores. Also: `IMG_MIN_SIM`, `TOP_K`, `CHAT_MODEL`, `EMBED_MODEL`, `OLLAMA_URL`.

## Known limits
No login, no follow-up memory, no OCR, formulas may extract badly, thresholds are untuned defaults.

## Results
Threshold test with 10 in-scope and 10 out-of-scope questions:
- In-scope top scores: 0.71 to 0.85
- Out-of-scope top scores: 0.47 to 0.65
- MIN_SIM raised from 0.5 to 0.68. Off-topic questions stopped by the threshold: 1/10 before, 10/10 after.
- Bug found: "Explain echo like I am 10" was wrongly refused. Fix: style words are removed before searching. Retested in the browser: answered.
- Limits: only a few style phrases are handled; the threshold was chosen using these same questions, and the gap is small.
