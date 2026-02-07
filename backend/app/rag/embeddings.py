from openai import AsyncOpenAI
from app.config import OPENAI_API_KEY, EMBEDDING_MODEL

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def get_embedding(text: str) -> list[float]:
    """Generate embedding for a single text."""
    response = await client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text,
    )
    return response.data[0].embedding


async def get_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for multiple texts."""
    response = await client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts,
    )
    return [item.embedding for item in response.data]
