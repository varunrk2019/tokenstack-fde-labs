"""Tools for the research agent: search a small document set, read one document."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = {d["id"]: d for d in json.load(open(os.path.join(HERE, "data", "docs.json")))}


def search_docs(query, k=4):
    q = set(re.findall(r"[a-z0-9]+", query.lower()))
    score = lambda d: len(q & set(re.findall(r"[a-z0-9]+", (d["title"] + " " + d["text"]).lower())))
    hits = sorted(DOCS.values(), key=lambda d: (-score(d), d["date"]), reverse=False)[:k]
    return json.dumps([{"id": d["id"], "title": d["title"], "date": d["date"]} for d in hits])


def read_doc(doc_id):
    d = DOCS.get(doc_id)
    return json.dumps({"id": d["id"], "text": d["text"], "date": d["date"]}) if d else json.dumps({"error": f"no document {doc_id}"})


SCHEMAS = [
    {"type": "function", "function": {"name": "search_docs", "description": "Search the document set. Returns ids, titles and dates.",
                                      "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "read_doc", "description": "Read one document by id.",
                                      "parameters": {"type": "object", "properties": {"doc_id": {"type": "string", "pattern": "^D\\\\d+$"}}, "required": ["doc_id"]}}},
]
