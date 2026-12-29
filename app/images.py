import json, os, re
from pathlib import Path
from app import llm

DIR = Path(__file__).parent.parent / "images"
MIN_SIM = float(os.getenv("IMG_MIN_SIM", 0.55))
_cache = None

def load():
    global _cache
    if _cache is None:
        items = [m for m in json.loads((DIR / "images.json").read_text()) if (DIR / m["file"]).is_file()]
        texts = [f"{m['title']}. {', '.join(m['keywords'])}. {m['description']}" for m in items]
        _cache = items, llm.embed(texts) if items else None
    return _cache

def pick_image(question, reply):
    items, vectors = load()
    if not items:
        return None
    q, a = llm.embed([question, reply], "query")
    scores = 0.6 * (vectors @ q) + 0.4 * (vectors @ a)
    words = set(re.findall(r"\w+", f"{question} {reply}".lower()))
    scores += [0.03 * len(words & set(m["keywords"])) for m in items]
    best = int(scores.argmax())
    return items[best] if scores[best] >= MIN_SIM else None
