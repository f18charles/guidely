import hashlib
from typing import List, Tuple
from openai import AsyncOpenAI
import os

_client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
_cache = dict[str, List[float]] = {}

def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

async def embed_chunks(chunks: List[str]) -> Tuple[List[List[float]], int, int]:
    vectors: List[List[float]] = [None] * len(chunks)
    to_fetch = []
    hits = 0

    for i, chunk in enumerate(chunks):
        key = _hash(chunk)
        if key in _cache:
            vectors[i] = _cache[key]
            hits += 1
        else:
            to_fetch.append((i, chunk, key))

    if to_fetch:
        response = await _client.embeddings.create(
            model="text-embedding-3-large",
            input=[c for _, c, _ in to_fetch]
        )
        for (i, _, key), item in zip(to_fetch, response.data):
            _cache[key] = item.embedding
            vectors[i] = item.embedding

    return vectors, hits, len(to_fetch)

async def embed_query(text: str) -> List[float]:
    vectors, _, _ = await embed_chunks([text])
    return vectors[0]