"""Puts the chunks into Qdrant with two named vectors per point: 'dense' (embedding) and 'bm25' (sparse).
Default is Qdrant's local mode: a Python library, no server, nothing to install beyond qdrant-client.
Set QDRANT_URL=http://localhost:6333 to use a real server started with Docker instead (same code)."""
import os
from qdrant_client import QdrantClient, models
from hybrid import Hybrid

COLLECTION = "kb"


def connect():
    url = os.getenv("QDRANT_URL")
    return QdrantClient(url=url) if url else QdrantClient(":memory:")


def build(h=None, client=None):
    h = h or Hybrid()
    client = client or connect()
    dim = len(h.dense.vecs[0])
    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    client.create_collection(
        COLLECTION,
        vectors_config={"dense": models.VectorParams(size=dim, distance=models.Distance.COSINE)},
        sparse_vectors_config={"bm25": models.SparseVectorParams()},
    )
    points = []
    for i, c in enumerate(h.chunks):
        idx, val = h.bm25.sparse_doc(i)
        points.append(models.PointStruct(
            id=i,
            vector={"dense": h.dense.vecs[i], "bm25": models.SparseVector(indices=idx, values=val)},
            payload={"chunk_id": c["id"], "doc": c["doc"], "team": c["team"], "audience": c["audience"], "text": c["text"]},
        ))
    client.upsert(COLLECTION, points)
    return h, client


def audience_filter(audience):
    """Contractors may only read documents marked audience=all."""
    if audience is None:
        return None
    return models.Filter(must=[models.FieldCondition(key="audience", match=models.MatchValue(value=audience))])


def hybrid_query(h, client, q, k=4, pool=20, flt=None, rrf_k=None):
    from rag import norm
    from common.llm import embed
    dq = norm(embed([q])[0])
    idx, val = h.bm25.sparse_query(q)
    prefetch = [models.Prefetch(query=dq, using="dense", limit=pool, filter=flt)]
    if idx:   # a query with no known words has an empty sparse vector; skip that side
        prefetch.append(models.Prefetch(query=models.SparseVector(indices=idx, values=val), using="bm25", limit=pool, filter=flt))
    fusion = models.RrfQuery(rrf=models.Rrf(k=rrf_k)) if rrf_k else models.FusionQuery(fusion=models.Fusion.RRF)
    res = client.query_points(COLLECTION, prefetch=prefetch, query=fusion, limit=k, query_filter=flt, with_payload=True)
    return [(p.payload["chunk_id"], round(p.score, 4)) for p in res.points]


def single_query(h, client, q, using, k=4, flt=None):
    from rag import norm
    from common.llm import embed
    if using == "dense":
        query = norm(embed([q])[0])
    else:
        idx, val = h.bm25.sparse_query(q)
        if not idx:
            return []
        query = models.SparseVector(indices=idx, values=val)
    res = client.query_points(COLLECTION, query=query, using=using, limit=k, query_filter=flt, with_payload=True)
    return [(p.payload["chunk_id"], round(p.score, 3)) for p in res.points]
