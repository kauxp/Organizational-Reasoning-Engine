import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import retrieval
from app.config import settings
from app.connectors.registry import get_all_documents, ingest_all
from app.database import init_db

from app.routes import analytics, knowledge, questions

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database…")
    await init_db()


    docs = await get_all_documents()

    if not docs:
        logger.info("Knowledge base empty — running initial ingest…")
        await ingest_all()
        docs = await get_all_documents()
        logger.info("Ingest complete — %d documents loaded", len(docs))

    retrieval.rebuild_index(docs)
    logger.info("BM25 index ready with %d documents", len(docs))

    retrieval.get_reranker()
    logger.info("Reranker model loaded: %s", settings.RERANKER_MODEL)

    yield


app = FastAPI(
    title="Organizational Reasoning Engine",
    description="Q&A over internal knowledge — improves through expert feedback.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(questions.router)
app.include_router(knowledge.router)
app.include_router(analytics.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
