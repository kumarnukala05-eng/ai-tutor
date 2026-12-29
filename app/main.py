import httpx
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from app import chunker, extract, images, llm, rag, store

MAX_BYTES = 20 * 1024 * 1024
app = FastAPI(title="AI Tutor")

class Ask(BaseModel):
    topicId: str
    question: str = Field(min_length=1, max_length=500)

def topic_or_error(topic):
    try:
        return store.load(topic)
    except ValueError:
        raise HTTPException(400, "Invalid topicId")
    except KeyError:
        raise HTTPException(404, "Topic not found. Upload the PDF again.")

@app.post("/upload")
def upload(file: UploadFile = File(...)):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "PDF is larger than 20 MB")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "File is not a real PDF")
    try:
        pages = extract.extract_pages(data)
    except Exception:
        raise HTTPException(400, "Could not read this PDF. Is it damaged or password-protected?")
    if sum(map(len, pages)) < 200:
        raise HTTPException(422, "No extractable text (scanned PDF?)")
    chunks = chunker.chunk_pages(pages)
    try:
        vectors = llm.embed([c["text"] for c in chunks])
    except httpx.HTTPError:
        raise HTTPException(503, "The language model is not reachable. Is Ollama running?")
    return {"topicId": store.save(chunks, vectors), "chunks": len(chunks)}

@app.post("/chat")
def chat(body: Ask):
    question = body.question.strip()
    if not question:
        raise HTTPException(422, "Question is empty")
    chunks, vectors = topic_or_error(body.topicId)
    try:
        reply, pages = rag.answer(question, chunks, vectors)
        image = images.pick_image(question, reply) if pages else None
    except httpx.HTTPError:
        raise HTTPException(503, "The language model is not reachable. Is Ollama running?")
    return {"answer": reply, "pages": pages, "image": image}

@app.get("/images/{topicId}")
def list_images(topicId: str):
    topic_or_error(topicId)
    try:
        return images.load()[0]
    except httpx.HTTPError:
        raise HTTPException(503, "The language model is not reachable")

app.mount("/img", StaticFiles(directory=images.DIR), name="img")
app.mount("/", StaticFiles(directory="static", html=True), name="static")
