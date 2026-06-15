import json
import logging

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.chroma import get_knowledge_collection, get_patterns_collection
from app.database import get_db
from app.models import LearningEvent, Question
from app.schemas import AnalyticsSummary, LearningEventRead

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/analytics", tags=["analytics"])


def _avg(values: list[float]) -> float:
    return round(sum(values) / len(values), 3) if values else 0.0


def _fact_precision(gap_json: str | None) -> float | None:
    if not gap_json:
        return None
    try:
        g = json.loads(gap_json)
        matched = len(g.get("matched_facts", []))
        hallucinated = len(g.get("hallucinated_facts", []))
        total = matched + hallucinated
        return matched / total if total else 1.0
    except Exception:
        return None


@router.get("/summary", response_model=AnalyticsSummary)
async def get_summary(db: AsyncSession = Depends(get_db)):
    total_q = (await db.execute(select(Question.id))).scalars().all()
    events = list((await db.execute(select(LearningEvent))).scalars().all())

    completed = [e for e in events if e.v2_similarity is not None]
    v2_gap_precisions = [p for e in completed if (p := _fact_precision(e.gap_json)) is not None]
    v1_gap_precisions = []
    for e in events:
        p = _fact_precision(e.gap_json)
        if p is not None:
            v1_gap_precisions.append(p)

    return AnalyticsSummary(
        total_questions=len(total_q),
        completed_cycles=len(completed),
        avg_v1_fact_recall=_avg([e.v1_similarity for e in events]),
        avg_v2_fact_recall=_avg([e.v2_similarity for e in completed]),
        avg_v1_fact_precision=_avg(v1_gap_precisions),
        avg_v2_fact_precision=_avg(v2_gap_precisions),
        avg_improvement_delta=_avg([e.improvement_delta for e in events if e.improvement_delta is not None]),
        knowledge_doc_count=get_knowledge_collection().count(),
        pattern_count=get_patterns_collection().count(),
    )


@router.get("/events", response_model=list[LearningEventRead])
async def get_events(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LearningEvent).order_by(LearningEvent.created_at.desc()))
    return list(result.scalars().all())
