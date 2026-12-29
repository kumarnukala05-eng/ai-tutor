from fastapi.testclient import TestClient
from app.chunker import chunk_pages
from app.extract import clean
from app.main import app

client = TestClient(app)

def test_clean_removes_noise_and_duplicates():
    assert clean("SOUND waves\nSOUND waves\nReprint 2025-26\n12") == "SOUND waves"

def test_chunk_size():
    chunks = chunk_pages(["Sound needs a medium. " * 100])
    assert len(chunks) > 1 and all(len(c["text"].split()) <= 170 for c in chunks)

def test_api_errors():
    assert client.post("/upload", files={"file": ("a.pdf", b"hello")}).status_code == 400
    assert client.post("/chat", json={"topicId": "nothere", "question": "hi"}).status_code == 404
    assert client.post("/chat", json={"topicId": "a", "question": ""}).status_code == 422
