# Qdrant Patterns for Textbook RAG

## Collection Setup
```python
from qdrant_client.models import VectorParams, Distance

await client.create_collection(
    collection_name="textbook_chapters",
    vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
)
```

## Payload Indexes for Filtered Search
```python
from qdrant_client.models import PayloadSchemaType

# Enable fast filtering by chapter and module
await client.create_payload_index(
    collection_name="textbook_chapters",
    field_name="chapter",
    field_schema=PayloadSchemaType.KEYWORD,
)
await client.create_payload_index(
    collection_name="textbook_chapters",
    field_name="module",
    field_schema=PayloadSchemaType.KEYWORD,
)
```

## Filtered Search Query
```python
from qdrant_client.models import Filter, FieldCondition, MatchValue

results = await client.query_points(
    collection_name="textbook_chapters",
    query=query_vector,
    query_filter=Filter(
        must=[FieldCondition(key="module", match=MatchValue(value="Module 1: ROS 2"))]
    ),
    limit=5,
    with_payload=True,
)
```

## Batch Upsert Pattern
```python
from qdrant_client.models import PointStruct

points = [
    PointStruct(id=idx, vector=embedding, payload={"content": text, "chapter": chapter})
    for idx, (embedding, text, chapter) in enumerate(zip(embeddings, texts, chapters))
]
await client.upsert(collection_name="textbook_chapters", points=points)
```
