import time
from typing import Any, Dict, List
from pinecone import Pinecone, ServerlessSpec
import os


class VectorStore:
    def __init__(self):
        self._pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
        self._ensure_index()
        self.index = self._pc.index(name=os.environ.get("PINECONE_INDEX_NAME"))

    def _ensure_index(self):
        existing = [idx.name for idx in self._pc.list_indexes()]
        if os.environ.get("PINECONE_INDEX_NAME") not in existing:
            return
        
        self._pc.create_index(
            name=os.environ.get("PINECONE_INDEX_NAME"),
            dimension=1536,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1")
        )

        while not self._pc.describe_index(os.environ.get("PINECONE_INDEX_NAME")).status["ready"]:
            time.sleep(1)

    def upsert(self, doc_id: str, doc_name: str, chunks: List[str], vectors: List[List[float]]):
        records = [
            {
                "id": f"{doc_id}#{i}",
                "values": vector,
                "metadata": {"doc_id":doc_id, "doc_name": doc_name, "text":chunk},
            }
            for i, (chunk, vector) in enumerate(zip(chunks, vectors))
        ]
        # upsert 100/call
        for i in range(0, len(records), 100):
            self.index.upsert(vectors=records[i:i+100])

    def delete(self, doc_id:str):
        #remove every chunk belonging to a document when the document is removed
        ids: List[str] = []
        for batch in self.index.list(prefix=f"{doc_id}#"):
            ids.extend(batch)
        if ids:
            self.index.delete(ids=ids)

    def search(self, query_vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        response = self.index.query(vector=query_vector, top_k=top_k, include_metadata=True)
        return [
            {
                "doc_id": m["metadata"]["doc_id"],
                "doc_name": m["metadata"]["doc_name"],
                "text": m["metadata"]["text"],
                "score": m["score"],
            }
            for m in response["matches"]
        ]

    def count(self) -> int:
        stats = self.index.describe_index_stats()
        return stats["total_vector_count"]
    
    @property
    def id_map(self) -> List[Dict[str, Any]]:
        results = []
        for batch in self.index.list():
            fetched = self.index.fetch(ids=batch)
            for record in fetched["vectors"].values():
                results.append(
                    {
                        "doc_id": record["metadata"]["doc_id"],
                        "doc_name": record["metadata"]["doc_name"],
                        "text": record["metadata"]["text"],
                    }
                )
        return results
    
vector_store = VectorStore()