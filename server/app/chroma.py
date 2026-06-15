import logging
from typing import Optional, TYPE_CHECKING

import chromadb
from sentence_transformers import SentenceTransformer

from app.config import settings

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)


class _BGEEmbeddingFunction(chromadb.EmbeddingFunction):

    def __init__(self, model_name: str, query_prefix: str = "") -> None:
        logger.info("Loading embedding model: %s", model_name)
        self._model = SentenceTransformer(model_name)
        self._query_prefix = query_prefix

    def __call__(self, input: chromadb.Documents) -> chromadb.Embeddings:  # type: ignore[override]
        return self._model.encode(list(input), normalize_embeddings=True).tolist()

    def embed_query(self, query: str) -> list[float]:
        text = f"{self._query_prefix}{query}" if self._query_prefix else query
        return self._model.encode(text, normalize_embeddings=True).tolist()


_client: Optional[chromadb.PersistentClient] = None
_embedding_fn: Optional[_BGEEmbeddingFunction] = None


def get_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
    return _client


def get_embedding_fn() -> _BGEEmbeddingFunction:
    global _embedding_fn
    if _embedding_fn is None:
        _embedding_fn = _BGEEmbeddingFunction(
            model_name=settings.EMBED_MODEL,
            query_prefix=settings.EMBED_QUERY_PREFIX,
        )
    return _embedding_fn


def get_knowledge_collection() -> chromadb.Collection:
    return get_client().get_or_create_collection(
        name="knowledge_base",
        embedding_function=get_embedding_fn(),
        metadata={"hnsw:space": "cosine"},
    )


def get_patterns_collection() -> chromadb.Collection:
    return get_client().get_or_create_collection(
        name="learned_patterns",
        embedding_function=get_embedding_fn(),
        metadata={"hnsw:space": "cosine"},
    )
