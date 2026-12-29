import os
import httpx
import numpy as np

URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
CHAT = os.getenv("CHAT_MODEL", "llama3.2:3b")
EMBED = os.getenv("EMBED_MODEL", "nomic-embed-text")

def post(path, body):
    r = httpx.post(URL + path, json=body, timeout=120)
    r.raise_for_status()
    return r.json()

def embed(texts, kind="document"):
    out = []
    for i in range(0, len(texts), 16):
        batch = [f"search_{kind}: {t}" for t in texts[i:i + 16]]
        out += post("/api/embed", {"model": EMBED, "input": batch})["embeddings"]
    v = np.array(out, dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)

def chat(system, user):
    body = {"model": CHAT, "stream": False, "options": {"temperature": 0.2, "num_ctx": 4096},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    return post("/api/chat", body)["message"]["content"].strip()
