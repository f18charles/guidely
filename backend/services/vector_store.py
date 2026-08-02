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

        