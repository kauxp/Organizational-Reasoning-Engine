import logging

from fastapi import APIRouter

from app import retrieval
from app.chroma import get_knowledge_collection, get_patterns_collection
from app.connectors.registry import get_all_documents, ingest_all
from app.schemas import IngestResult

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


@router.post("/ingest", response_model=IngestResult)
async def ingest_knowledge():
    result = await ingest_all()
    docs = await get_all_documents()
    retrieval.rebuild_index(docs)
    logger.info("Ingest complete: %d total docs, BM25 rebuilt", result.total_docs)
    return result


@router.get("/status")
async def knowledge_status():
    return {
        "chroma": {
            "knowledge_docs": get_knowledge_collection().count(),
            "learned_patterns": get_patterns_collection().count(),
        }
    }
