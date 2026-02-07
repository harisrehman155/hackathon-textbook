from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from app.config import QDRANT_URL, QDRANT_API_KEY, QDRANT_COLLECTION
from app.rag.embeddings import get_embedding


_client: AsyncQdrantClient | None = None


async def get_qdrant_client() -> AsyncQdrantClient:
    global _client
    if _client is None:
        _client = AsyncQdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    return _client


async def search_textbook(
    query: str,
    top_k: int = 5,
    chapter_filter: str | None = None,
) -> list[dict]:
    """Search the textbook content using semantic similarity."""
    client = await get_qdrant_client()
    query_vector = await get_embedding(query)

    search_filter = None
    if chapter_filter:
        search_filter = Filter(
            must=[
                FieldCondition(
                    key="chapter",
                    match=MatchValue(value=chapter_filter),
                )
            ]
        )

    results = await client.query_points(
        collection_name=QDRANT_COLLECTION,
        query=query_vector,
        query_filter=search_filter,
        limit=top_k,
        with_payload=True,
    )

    return [
        {
            "content": point.payload.get("content", ""),
            "chapter": point.payload.get("chapter", ""),
            "module": point.payload.get("module", ""),
            "section": point.payload.get("section", ""),
            "score": point.score,
        }
        for point in results.points
    ]
