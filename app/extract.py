import re
import fitz  # PyMuPDF

NOISE = re.compile(r"^(reprint.*|science|\d{1,3})$", re.I)

def clean(text):
    out = []
    for line in (l.strip() for l in text.splitlines()):
        if line and not NOISE.match(line) and (not out or out[-1] != line):
            out.append(line)
    return " ".join(out)

def extract_pages(data):
    pages = []
    with fitz.open(stream=data, filetype="pdf") as doc:
        for page in doc:
            mid = page.rect.width / 2
            blocks = [b for b in page.get_text("blocks") if b[6] == 0]
            blocks.sort(key=lambda b: (b[0] >= mid, b[1]))  # left column first
            pages.append("\n".join(filter(None, (clean(b[4]) for b in blocks))))
    return pages
