import asyncio
import logging

from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

from app.chroma import get_embedding_fn, get_knowledge_collection
from app.config import settings
from app.schemas import Document, ScoredDoc

logger = logging.getLogger(__name__)

_corpus: list[Document] = []
_bm25: BM25Okapi | None = None


def rebuild_index(documents: list[Document]) -> None:
    global _corpus, _bm25
    _corpus = documents
    tokenized = [d.content.lower().split() for d in documents]
    _bm25 = BM25Okapi(tokenized) if tokenized else None
    logger.info("BM25 index rebuilt with %d documents", len(documents))


def _bm25_search(query: str, top_k: int) -> list[ScoredDoc]:
    if _bm25 is None or not _corpus:
        return []
    scores = _bm25.get_scores(query.lower().split())
    ranked = sorted(zip(scores, _corpus), key=lambda x: x[0], reverse=True)[:top_k]
    return [ScoredDoc(document=doc, score=float(score)) for score, doc in ranked if score > 0]


async def _semantic_search(query: str, top_k: int) -> list[ScoredDoc]:
    collection = get_knowledge_collection()
    ef = get_embedding_fn()
    query_embedding = ef.embed_query(query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count() or 1),
        include=["documents", "metadatas", "distances"],
    )
    scored = []
    for doc_id, content, meta, dist in zip(
        results["ids"][0], results["documents"][0],
        results["metadatas"][0], results["distances"][0],
    ):
        scored.append(ScoredDoc(
            document=Document(id=doc_id, content=content, source=meta.get("source", "unknown"), metadata=meta),
            score=1.0 - dist,
        ))
    return scored


def _rrf_fuse(ranked_lists: list[list[ScoredDoc]], top_k: int) -> list[ScoredDoc]:
    K = 60
    rrf_scores: dict[str, float] = {}
    doc_map: dict[str, ScoredDoc] = {}
    for ranked in ranked_lists:
        for rank, scored in enumerate(ranked, start=1):
            doc_id = scored.document.id
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + 1.0 / (K + rank)
            doc_map[doc_id] = scored
    merged = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
    return [ScoredDoc(document=doc_map[doc_id].document, score=score) for doc_id, score in merged]


_reranker: CrossEncoder | None = None


def get_reranker() -> CrossEncoder:
    global _reranker
    if _reranker is None:
        logger.info("Loading reranker model: %s", settings.RERANKER_MODEL)
        _reranker = CrossEncoder(settings.RERANKER_MODEL, max_length=512)
    return _reranker


def _rerank(query: str, candidates: list[ScoredDoc], top_k: int) -> list[ScoredDoc]:
    reranker = get_reranker()
    pairs = [(query, c.document.content) for c in candidates]
    scores = reranker.predict(pairs)
    ranked = sorted(zip(scores, candidates), key=lambda x: x[0], reverse=True)[:top_k]
    return [ScoredDoc(document=scored.document, score=float(score)) for score, scored in ranked]


async def retrieve(query: str, top_k: int | None = None) -> list[ScoredDoc]:
    k = top_k or settings.TOP_K
    semantic_results, bm25_results = await asyncio.gather(
        _semantic_search(query, k * 2),
        asyncio.to_thread(_bm25_search, query, k * 2),
    )
    candidates = _rrf_fuse([semantic_results, bm25_results], top_k=k * 3)
    reranked = await asyncio.to_thread(_rerank, query, candidates, k)
    logger.info(
        "Retrieved %d docs (semantic=%d, bm25=%d, rrf_candidates=%d) for: %.60s",
        len(reranked), len(semantic_results), len(bm25_results), len(candidates), query,
    )
    return reranked
