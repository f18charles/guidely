import time
from typing import Any, Dict, List
from pinecone import Pinecone, ServerlessSpec
from config import settings


class VectorStore:
    def __init__(self):
        self.pc = Pinecone(api_key=settings.pinecone_api_key)
        self.namespace = settings.pinecone_namespace
        self._ensure_index()
        self.index = self.pc.index(name=settings.pinecone_index_name)

    def _ensure_index(self):
        existing = [idx.name for idx in self.pc.list_indexes()]
        if settings.pinecone_index_name not in existing:
            self.pc.create_index_for_model(
                name=settings.pinecone_index_name,
                cloud=settings.pinecone_cloud,
                region=settings.pinecone_region,
                embed={"model": settings.pinecone_embed_model, "field_map": {"text": "text"}},
            )
        while not self.pc.describe_index(settings.pinecone_index_name).status["ready"]:
            time.sleep(1)

        return

        

    def upsert(self, doc_id: str, doc_name: str, chunks: List[str]):
        records = [
            {
                "_id": f"{doc_id}#{i}", 
                "text": chunk, 
                "doc_id": doc_id, 
                "doc_name": doc_name
            }
            for i, chunk in enumerate(chunks)
        ]
        # Integrated-embedding upserts are capped at 96 records/call.
        for i in range(0, len(records), 96):
            self.index.upsert_records(
                namespace=self.namespace, records=records[i : i + 96]
            )
        
    def delete(self, doc_id:str):
        #remove every chunk belonging to a document when the document is removed
        ids: List[str] = []
        for batch in self.index.list(prefix=f"{doc_id}#"):
            ids.extend(item.id for item in batch.vectors)
        if ids:
            self.index.delete(ids=ids)

    def search(self, query_text: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        response = self.index.search(
        namespace=self.namespace,
        query={
                "inputs": {"text": query_text},
                "top_k": top_k,
            },
        )
        return [
            {
                "doc_id": hit["fields"]["doc_id"],
                "doc_name": hit["fields"]["doc_name"],
                "text": hit["fields"]["text"],
                "score": hit["score"],
            }
            for hit in response["result"]["hits"]
        ]

    def count(self) -> int:
        stats = self.index.describe_index_stats()
        return stats["total_vector_count"]

    def count_for_doc(self, doc_id: str) -> int:
        """Return the number of chunks currently stored for *doc_id*."""
        count = 0
        for batch in self.index.list(prefix=f"{doc_id}#", namespace=self.namespace):
            count += len(batch.vectors)
        return count

    
    @property
    def id_map(self) -> List[Dict[str, Any]]:
        results = []
        for batch in self.index.list():
            ids = [item.id for item in batch.vectors]
            if not ids:
                continue
            fetched = self.index.fetch(ids=ids)
            for record in fetched.vectors.values():
                results.append({
                    "doc_id": record["metadata"]["doc_id"],
                    "doc_name":record["metadata"]["doc_name"],
                    "text": record['metadata']["text"],
                })
        return results


class _LazyVectorStore:
    """Defers creating the real Pinecone-backed VectorStore (and the
    network calls its constructor makes) until it's actually used.

    Without this, `vector_store = VectorStore()` ran at import time, which
    meant `import services.vector_store` -- and therefore `import main` or
    `import services.reindex` -- required live Pinecone credentials and
    network access. That made it impossible to unit-test document
    extraction/chunking/error-handling (e.g. corrupted-file handling) in
    isolation. Every attribute access is transparently forwarded to a
    real VectorStore, created on first use.
    """

    def __init__(self):
        self._impl: "VectorStore | None" = None

    def _get(self) -> "VectorStore":
        if self._impl is None:
            self._impl = VectorStore()
        return self._impl

    def __getattr__(self, name):
        return getattr(self._get(), name)


vector_store = _LazyVectorStore()