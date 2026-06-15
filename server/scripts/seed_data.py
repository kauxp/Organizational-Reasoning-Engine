"""Seed script — ingest all synthetic data sources into Chroma and build BM25 index.

Run once before starting the server:
    cd server
    python scripts/seed_data.py
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add server root to path so `app` is importable
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.connectors.registry import get_all_documents, ingest_all
from app.retrieval import bm25

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger("seed")


async def main() -> None:
    logger.info("Starting data ingest…")
    result = await ingest_all()
    logger.info(
        "Ingest complete — %d total documents ingested:\n%s",
        result.total_docs,
        "\n".join(f"  {src}: {count} docs" for src, count in result.by_source.items()),
    )

    logger.info("Building BM25 index…")
    docs = await get_all_documents()
    bm25.rebuild_index(docs)
    logger.info("BM25 index ready with %d documents", len(docs))

    logger.info("Seed complete. Run `uvicorn main:app --reload` to start the server.")


if __name__ == "__main__":
    asyncio.run(main())
