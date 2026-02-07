import logging
from openai import AsyncOpenAI
from app.config import OPENAI_API_KEY, EMBEDDING_MODEL

logger = logging.getLogger("textbook.embeddings")

# Pricing per 1M tokens (text-embedding-3-small)
EMBEDDING_COST_PER_M = 0.02

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def get_embedding(text: str) -> list[float]:
    """Generate embedding for a single text."""
    response = await client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text,
    )
    tokens = response.usage.total_tokens
    cost = (tokens / 1_000_000) * EMBEDDING_COST_PER_M
    logger.info(f"[EMBED] 1 text | tokens: {tokens} | cost: ${cost:.6f}")
    return response.data[0].embedding


async def get_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for multiple texts."""
    response = await client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts,
    )
    tokens = response.usage.total_tokens
    cost = (tokens / 1_000_000) * EMBEDDING_COST_PER_M
    logger.info(f"[EMBED] {len(texts)} texts | tokens: {tokens} | cost: ${cost:.6f}")
    return [item.embedding for item in response.data]
