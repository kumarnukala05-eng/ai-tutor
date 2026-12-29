import re
HEADING = re.compile(r"^(\d+\.\d+(\.\d+)?)\s+[A-Z].{0,60}")

def chunk_pages(pages, size=140, overlap=30):
    chunks, words, section, fresh = [], [], "", 0  # words: (word, page)

    def flush(keep):
        nonlocal words, fresh
        if fresh:
            nums = [p for _, p in words]
            chunks.append({"text": " ".join(w for w, _ in words),
                           "pages": sorted(set(nums)), "section": section})
        words, fresh = (words[-overlap:] if keep and overlap else []), 0

    for number, page in enumerate(pages, 1):
        for block in page.split("\n"):
            head = HEADING.match(block)
            if head:
                flush(False)
                section = head.group(0)
            for sentence in re.split(r"(?<=[.?!])\s+", block):
                s = sentence.split()
                for i in range(0, len(s), size):  # hard-split run-on text
                    part = s[i:i + size]
                    if fresh and len(words) + len(part) > size:
                        flush(True)
                    words += [(w, number) for w in part]
                    fresh += len(part)
    flush(False)
    return chunks
