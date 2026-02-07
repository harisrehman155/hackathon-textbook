# Textbook RAG Ingestor

## Description
A specialized skill for ingesting Docusaurus MDX textbook content into Qdrant vector database for RAG (Retrieval-Augmented Generation). Handles MDX-specific parsing, sidebar-aware hierarchy extraction, and chapter-aware chunking optimized for educational content retrieval.

## When to Use
- When ingesting textbook chapters into Qdrant for the RAG chatbot
- When updating the vector database after chapter content changes
- When debugging RAG retrieval quality issues
- When optimizing chunk sizes or embedding strategies

## MDX Parsing Pipeline

### Step 1: File Discovery
Walk the `frontend/docs/` directory tree, respecting the module hierarchy:
```
docs/
├── intro.md
├── module-01-ros2/      → Module 1: ROS 2
├── module-02-simulation/ → Module 2: Simulation
├── module-03-nvidia-isaac/ → Module 3: NVIDIA Isaac
└── module-04-vla/       → Module 4: VLA
```

### Step 2: Frontmatter Extraction
Parse YAML frontmatter to extract:
- `title` → Used as the chapter identifier in Qdrant payload
- `sidebar_position` → Preserved for ordering context

### Step 3: Content Cleaning
Strip MDX-specific elements that are not useful for RAG:
- Remove JSX component tags (`<PersonalizeButton />`, `<TranslateButton />`)
- Remove `import` statements
- Preserve all text content, code blocks, and markdown formatting
- Keep headers for section identification

### Step 4: Chapter-Aware Chunking
Split content by H2 (`## `) headers to create semantically meaningful chunks:

```python
chunks = re.split(r"\n## ", content)
```

Each chunk gets metadata:
```json
{
  "content": "The actual text content...",
  "chapter": "Week 3: ROS 2 Fundamentals",
  "module": "Module 1: ROS 2",
  "section": "Creating Your First Node",
  "file": "module-01-ros2/week-03-ros2-fundamentals.md"
}
```

### Step 5: Embedding & Upsert
- Model: `text-embedding-3-small` (1536 dimensions)
- Batch size: 20 chunks per API call
- Collection: `textbook_chapters` with COSINE distance
- Payload indexes on `chapter` and `module` for filtered search

## Qdrant Collection Schema

```python
VectorParams(
    size=1536,
    distance=Distance.COSINE,
)

# Payload indexes for filtered retrieval
PayloadSchemaType.KEYWORD → "chapter"
PayloadSchemaType.KEYWORD → "module"
```

## Running Ingestion

```bash
cd backend
source .venv/bin/activate
python scripts/ingest_book.py
```

## Chunk Quality Guidelines

1. **Minimum chunk size**: Skip chunks under 50 characters (likely empty sections)
2. **Maximum chunk size**: H2-level chunking keeps most chunks under 500 tokens
3. **Context preservation**: Each chunk carries its module, chapter, and section in the payload
4. **Deduplication**: Chunks are ID'd by MD5 of chapter+section for idempotent re-ingestion

## Troubleshooting

- **Empty results**: Check that docs directory path is correct
- **Poor retrieval**: Verify chunks aren't too large (check with `tiktoken`)
- **Missing content**: Ensure MDX parsing isn't stripping relevant text
- **Stale data**: Re-run ingestion after any chapter content changes
