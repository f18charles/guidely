import hashlib
from typing import List, Tuple
import asyncio
from sentence_transformers import SentenceTransformer
from config import settings


model: SentenceTransformer | None = None

def get_model() -> SentenceTransformer:
    global model
    if model is None:
        model = SentenceTransformer(settings.embedding_model)
    return model

cache = dict[str, List[float]] = {}

def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

async def embed_chunks(chunks: List[str]) -> Tuple[List[List[float]], int, int]:
    vectors: List[List[float]] = [None] * len(chunks)
    to_fetch = []
    hits = 0

    for i, chunk in enumerate(chunks):
        key = _hash(chunk)
        if key in cache:
            vectors[i] = cache[key]
            hits += 1
        else:
            to_fetch.append((i, chunk, key))

    if to_fetch:
        model=get_model(),
        texts = [c for _, c, _ in to_fetch]
        embeddings = await asyncio.to_thread(
            model.encode, texts, convert_to_numpy=True, normalize_embeddings=True
        )        
        for (i, _, key), vector in zip(to_fetch, embeddings):
            vec = vector.tolist()
            cache[key] = vec
            vectors[i] = vec

    return vectors, hits, len(to_fetch)

async def embed_query(text: str) -> List[float]:
    vectors, _, _ = await embed_chunks([text])
    return vectors[0]