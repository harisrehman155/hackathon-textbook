#!/usr/bin/env python3
"""Ingest textbook MDX files into Qdrant for RAG."""
import asyncio
import os
import sys

# Add the backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.rag.ingest import ingest_to_qdrant


async def main():
    docs_dir = os.path.join(
        os.path.dirname(__file__), "..", "..", "frontend", "docs"
    )
    docs_dir = os.path.abspath(docs_dir)
    print(f"Ingesting docs from: {docs_dir}")
    await ingest_to_qdrant(docs_dir)


if __name__ == "__main__":
    asyncio.run(main())
