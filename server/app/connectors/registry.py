import logging

from app.chroma import get_knowledge_collection
from app.connectors import github, notion, slack
from app.schemas import Document, IngestResult

logger = logging.getLogger(__name__)

_CONNECTORS = {
    "github": github.fetch_documents,
    "notion": notion.fetch_documents,
    "slack": slack.fetch_documents,
}


async def ingest_all() -> IngestResult:
    collection = get_knowledge_collection()
    by_source: dict[str, int] = {}
    all_docs: list[Document] = []

    for name, fetch in _CONNECTORS.items():
        try:
            docs = await fetch()
            by_source[name] = len(docs)
            all_docs.extend(docs)
            logger.info("Ingested %d docs from '%s'", len(docs), name)
        except Exception:
            logger.exception("Connector '%s' failed during ingest", name)
            by_source[name] = 0

    if all_docs:
        collection.upsert(
            ids=[d.id for d in all_docs],
            documents=[d.content for d in all_docs],
            metadatas=[{**d.metadata, "source": d.source} for d in all_docs],
        )

    return IngestResult(total_docs=len(all_docs), by_source=by_source)


async def get_all_documents() -> list[Document]:
    collection = get_knowledge_collection()
    result = collection.get(include=["documents", "metadatas"])
    docs = []
    for doc_id, content, meta in zip(result["ids"], result["documents"], result["metadatas"]):
        docs.append(Document(
            id=doc_id,
            content=content,
            source=meta.get("source", "unknown"),
            metadata=meta,
        ))
    return docs
