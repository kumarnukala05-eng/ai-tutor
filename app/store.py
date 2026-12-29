import json, os, re, uuid
from pathlib import Path
import numpy as np

ROOT = Path("data")

def save(chunks, vectors):
    topic = uuid.uuid4().hex[:12]
    tmp = ROOT / f".{topic}"
    tmp.mkdir(parents=True)
    (tmp / "chunks.json").write_text(json.dumps(chunks))
    np.save(tmp / "vectors.npy", vectors)
    os.rename(tmp, ROOT / topic)  # a topic appears complete or not at all
    return topic

def load(topic):
    path = ROOT / topic
    if not re.fullmatch(r"[A-Za-z0-9]+", topic):
        raise ValueError("invalid topicId")
    if not path.is_dir():
        raise KeyError(topic)
    return json.loads((path / "chunks.json").read_text()), np.load(path / "vectors.npy")
