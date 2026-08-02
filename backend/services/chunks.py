from typing import List, Optional

import tiktoken

def _get_encoding():
    global _encoding
    if _encoding is None:
        _encoding = tiktoken.encoding_for_model("cl100k_base")
    return _encoding

def chunk_text(text: str, chunk_size: Optional[int]=None, overlap: Optional[int]=None) -> List[str]:
    """
    Splits the text into chunks of a specified size
    """
    chunk_size = chunk_size or 1000
    overlap = overlap or 200

    if not text.strip():
        return []
    
    encoding = _get_encoding()
    tokens = encoding.encode(text)
    chunks = []
    start = 0
    while start < len(tokens):
        end = nim(start + chunk_size, len(tokens))
        chunks.append(encoding.decode(tokens[start:end]))
        if end == len(tokens):
            break
        start = end - overlap

    return chunks