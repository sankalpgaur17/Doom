# backend/utils/pinecone_client.py
from __future__ import annotations
import os
import math
import time
from typing import List, Dict, Any
import pinecone
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()

PINECONE_API_KEY = os.environ.get("PINECONE_API_KEY")
PINECONE_ENV = os.environ.get("PINECONE_ENVIRONMENT")
PINECONE_INDEX = os.environ.get("PINECONE_INDEX", "auto-dashboard-index")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
EMBED_BATCH_SIZE = int(os.environ.get("EMBED_BATCH_SIZE", 128))
MAX_UPSERT_DOCS = int(os.environ.get("MAX_UPSERT_DOCS", 2000))

# initialize pinecone
pinecone.init(api_key=PINECONE_API_KEY, environment=PINECONE_ENV)
if PINECONE_INDEX not in pinecone.list_indexes():
    # dimension for all-MiniLM-L6-v2 is 384
    pinecone.create_index(PINECONE_INDEX, dimension=384, metric="cosine")
_index = pinecone.Index(PINECONE_INDEX)

# load local embedder (HF sentence-transformers)
_embedder = None
def get_embedder():
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(EMBED_MODEL)
    return _embedder

def _text_for_row(row: dict, max_chars: int = 800) -> str:
    parts = [f"{k}: {row.get(k,'')}" for k in row.keys()]
    txt = " | ".join(parts)
    return txt[:max_chars]

def upsert_dataframe(df, namespace: str = "default"):
    """
    Upsert rows into Pinecone. Each item: id = namespace_idx
    For large tables, sample uniformly up to MAX_UPSERT_DOCS.
    """
    n = len(df)
    if n == 0:
        return 0
    if n > MAX_UPSERT_DOCS:
        import numpy as np
        idxs = np.linspace(0, n - 1, num=MAX_UPSERT_DOCS, dtype=int)
        df_ = df.iloc[idxs].reset_index(drop=True)
    else:
        df_ = df.reset_index(drop=True)
    texts = [_text_for_row(df_.iloc[i].to_dict()) for i in range(len(df_))]
    embedder = get_embedder()
    vectors = []
    # batch encode
    for i in range(0, len(texts), EMBED_BATCH_SIZE):
        batch = texts[i:i+EMBED_BATCH_SIZE]
        embs = embedder.encode(batch, convert_to_numpy=True).tolist()
        for j, emb in enumerate(embs):
            idx = i + j
            id_ = f"{namespace}_{idx}"
            meta = {"text": texts[idx], "row_index": int(df_.index[idx])}
            vectors.append((id_, emb, meta))
        # upsert per batch
        _index.upsert(vectors=[(v[0], v[1], v[2]) for v in vectors])
        vectors = []
        time.sleep(0.1)
    return len(df_)

def query(pinecone_query: str, top_k: int = 5, namespace: str = "default") -> List[Dict[str,Any]]:
    embedder = get_embedder()
    q_emb = embedder.encode([pinecone_query], convert_to_numpy=True)[0].tolist()
    res = _index.query(vector=q_emb, top_k=top_k, include_metadata=True, namespace=namespace)
    matches = []
    for m in res.get("matches", []):
        matches.append({"id": m["id"], "score": m.get("score"), "metadata": m.get("metadata")})
    return matches
