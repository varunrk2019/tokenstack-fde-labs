"""The whole RAG pipeline in one small file, no framework: load, chunk, embed, search, answer, cite.
Every step script imports from here, so you can read the pipeline top to bottom."""
import glob, json, math, os, re
from common.llm import embed, chat

HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.path.join(HERE, "data", "kb")


def load_docs():
    """Returns {doc_id: text}. doc_id is the file name without .md"""
    return {os.path.basename(p)[:-3]: open(p).read() for p in sorted(glob.glob(os.path.join(KB, "*.md")))}


# ---------------------------------------------------------------- chunking
def chunk_fixed(text, size=300, overlap=50):
    """Cut every `size` characters, stepping back `overlap` so a sentence on the boundary appears twice."""
    out, start = [], 0
    while start < len(text):
        out.append(text[start:start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return out


def chunk_by_section(text):
    """Split on '## ' headings and keep the document title on every chunk, so each chunk stands alone."""
    title = text.splitlines()[0].lstrip("# ").strip()
    parts = re.split(r"\n(?=## )", text)
    return [f"{title} - {p.strip().lstrip('# ').strip()}" if i else p.strip() for i, p in enumerate(parts) if p.strip()][1:] or [text]


def make_chunks(strategy="section", **kw):
    chunks = []
    for doc_id, text in load_docs().items():
        pieces = chunk_by_section(text) if strategy == "section" else chunk_fixed(text, **kw)
        for i, p in enumerate(pieces):
            chunks.append({"id": f"{doc_id}#{i}", "doc": doc_id, "text": p})
    return chunks


# ---------------------------------------------------------------- vectors
def norm(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


class Index:
    def __init__(self, chunks):
        self.chunks = chunks
        vecs = []
        for i in range(0, len(chunks), 16):                       # embed in small batches
            vecs += embed([c["text"] for c in chunks[i:i + 16]])
        self.vecs = [norm(v) for v in vecs]

    def search(self, query, k=4):
        q = norm(embed([query])[0])
        scored = [(sum(a * b for a, b in zip(q, v)), c) for v, c in zip(self.vecs, self.chunks)]
        scored.sort(key=lambda x: -x[0])
        return [dict(c, score=round(s, 3)) for s, c in scored[:k]]

    def save(self, path):
        json.dump({"chunks": self.chunks, "vecs": self.vecs}, open(path, "w"))

    @classmethod
    def load(cls, path):
        d = json.load(open(path)); obj = cls.__new__(cls)
        obj.chunks, obj.vecs = d["chunks"], d["vecs"]
        return obj


# ---------------------------------------------------------------- answering
SYSTEM = """You are SupportDesk, an IT help assistant. Answer ONLY from the context.
Cite the chunk id in square brackets after each fact, like [vpn#2].
If the context does not contain the answer, reply exactly: I don't know based on the IT knowledge base."""


def build_prompt(question, hits):
    ctx = "\n\n".join(f"[{h['id']}]\n{h['text']}" for h in hits)
    return f"Context:\n{ctx}\n\nQuestion: {question}"


def answer(question, index, k=4, min_score=0.0):
    hits = [h for h in index.search(question, k) if h["score"] >= min_score]
    if not hits:
        return {"answer": "I don't know based on the IT knowledge base.", "hits": [], "citations": [], "bad_citations": []}
    msg = chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": build_prompt(question, hits)}])
    text = msg.content or ""
    cites = re.findall(r"\[([a-z]+#\d+)\]", text)
    allowed = {h["id"] for h in hits}
    return {"answer": text, "hits": hits, "citations": cites, "bad_citations": [c for c in cites if c not in allowed]}
