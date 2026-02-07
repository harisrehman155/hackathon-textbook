import os
import re
import hashlib
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
    PayloadSchemaType,
)
from app.config import (
    QDRANT_URL,
    QDRANT_API_KEY,
    QDRANT_COLLECTION,
    EMBEDDING_DIMENSIONS,
)
from app.rag.embeddings import get_embeddings


def parse_mdx_file(filepath: str) -> dict:
    """Parse an MDX file and extract frontmatter + content."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract frontmatter
    frontmatter = {}
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            for line in parts[1].strip().split("\n"):
                if ":" in line:
                    key, val = line.split(":", 1)
                    frontmatter[key.strip()] = val.strip().strip('"').strip("'")
            content = parts[2].strip()

    # Strip JSX/MDX components but keep text content
    content = re.sub(r"<[^>]+/>", "", content)
    content = re.sub(r"<[^>]+>.*?</[^>]+>", "", content, flags=re.DOTALL)
    # Strip import statements
    content = re.sub(r"^import\s+.*$", "", content, flags=re.MULTILINE)

    return {"frontmatter": frontmatter, "content": content.strip()}


def chunk_by_sections(content: str, metadata: dict) -> list[dict]:
    """Split content into chunks by H2 headers."""
    sections = re.split(r"\n## ", content)
    chunks = []

    for i, section in enumerate(sections):
        if i == 0:
            # Content before first H2
            section_title = metadata.get("title", "Introduction")
            text = section.strip()
        else:
            lines = section.split("\n", 1)
            section_title = lines[0].strip()
            text = lines[1].strip() if len(lines) > 1 else ""

        if len(text) < 50:
            continue

        chunk_id = hashlib.md5(
            f"{metadata.get('chapter', '')}-{section_title}".encode()
        ).hexdigest()

        chunks.append(
            {
                "id": chunk_id,
                "content": text,
                "section": section_title,
                **metadata,
            }
        )

    return chunks


def discover_docs(docs_dir: str) -> list[dict]:
    """Walk the docs directory and parse all MDX/MD files."""
    all_chunks = []
    for root, _dirs, files in os.walk(docs_dir):
        for filename in sorted(files):
            if not filename.endswith((".md", ".mdx")):
                continue
            filepath = os.path.join(root, filename)
            rel_path = os.path.relpath(filepath, docs_dir)

            # Determine module from path
            module = ""
            if "module-01" in rel_path:
                module = "Module 1: ROS 2"
            elif "module-02" in rel_path:
                module = "Module 2: Simulation"
            elif "module-03" in rel_path:
                module = "Module 3: NVIDIA Isaac"
            elif "module-04" in rel_path:
                module = "Module 4: VLA"

            parsed = parse_mdx_file(filepath)
            chapter = parsed["frontmatter"].get("title", filename)

            metadata = {
                "chapter": chapter,
                "module": module,
                "file": rel_path,
            }

            chunks = chunk_by_sections(parsed["content"], metadata)
            all_chunks.extend(chunks)

    return all_chunks


async def ingest_to_qdrant(docs_dir: str):
    """Ingest all textbook docs into Qdrant."""
    client = AsyncQdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

    # Recreate collection
    collections = await client.get_collections()
    existing = [c.name for c in collections.collections]
    if QDRANT_COLLECTION in existing:
        await client.delete_collection(QDRANT_COLLECTION)

    await client.create_collection(
        collection_name=QDRANT_COLLECTION,
        vectors_config=VectorParams(
            size=EMBEDDING_DIMENSIONS,
            distance=Distance.COSINE,
        ),
    )

    # Create payload indexes for filtering
    await client.create_payload_index(
        collection_name=QDRANT_COLLECTION,
        field_name="chapter",
        field_schema=PayloadSchemaType.KEYWORD,
    )
    await client.create_payload_index(
        collection_name=QDRANT_COLLECTION,
        field_name="module",
        field_schema=PayloadSchemaType.KEYWORD,
    )

    # Discover and chunk all docs
    chunks = discover_docs(docs_dir)
    print(f"Found {len(chunks)} chunks from textbook")

    if not chunks:
        print("No chunks found. Check your docs directory.")
        return

    # Batch embed and upsert
    batch_size = 20
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        texts = [c["content"] for c in batch]
        embeddings = await get_embeddings(texts)

        points = [
            PointStruct(
                id=idx + i,
                vector=emb,
                payload={
                    "content": chunk["content"],
                    "chapter": chunk["chapter"],
                    "module": chunk["module"],
                    "section": chunk["section"],
                    "file": chunk["file"],
                },
            )
            for idx, (chunk, emb) in enumerate(zip(batch, embeddings))
        ]

        await client.upsert(collection_name=QDRANT_COLLECTION, points=points)
        print(f"  Ingested batch {i // batch_size + 1} ({len(batch)} chunks)")

    print(f"Ingestion complete: {len(chunks)} chunks in '{QDRANT_COLLECTION}'")
    await client.close()
