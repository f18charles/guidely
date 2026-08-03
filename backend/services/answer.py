from typing import Dict, List
from openai import AsyncOpenAI
from config import settings

client = AsyncOpenAI(
    api_key=settings.openrouter_api_key,
    base_url=settings.openrouter_base_url,
)

SYSTEM_PROMPT = (
    """
    You are an Internal knowledge assistant. 
    Answer the question using only the provided context snippets.
    If the answer isn't in the context, reply that you do not have enough information
    Be concise
    """
)


async def generate_answer(question: str, matches: List[Dict]) -> str:
    if not matches:
        return "Sorry, couldn't find relevant information"
    
    context = "\n\n".join(f"[Source: {m["doc_name"]}]\n{m['text']}" for m in matches)

    response = await client.chat.completions.create(
        model=settings.chat_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}
        ],
        temperature=0.2
    )
    return response.choices[0].message.content.strip()