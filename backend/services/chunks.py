from typing import List, Optional
from config import settings
import tiktoken


encoding = None

def get_encoding():
    global encoding
    if encoding is None:
        encoding = tiktoken.encoding_for_model("cl100k_base")
    return encoding

def chunk_text(text: str, chunk_size: Optional[int]=None, overlap: Optional[int]=None) -> List[str]:
    """
    Splits the text into chunks of a specified size
    """
    chunk_size = chunk_size or settings.chunk_size_tokens 
    overlap = overlap or settings.chunk_overlap_tokens 

    if not text.strip():
        return []
    
    encoding = get_encoding()
    tokens = encoding.encode(text)
    chunks = []
    start = 0
    while start < len(tokens):
        end = min(start + chunk_size, len(tokens))
        chunks.append(encoding.decode(tokens[start:end]))
        if end == len(tokens):
            break
        start = end - overlap

    return chunks