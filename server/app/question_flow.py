import json
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app import gap_analyzer, pattern_store, retrieval, reasoner
from app.config import settings
from app.models import AIAnswer, ExpertAnswer, LearningEvent, Question
from app.schemas import QuestionDetailRead

logger = logging.getLogger(__name__)


def _parse_detail(q: Question) -> QuestionDetailRead:
    v1 = next((a for a in q.ai_answers if a.version == "v1"), None)
    v2 = next((a for a in q.ai_answers if a.version == "v2"), None)
    return QuestionDetailRead(
        question=q,
        v1_answer=v1,
        v2_answer=v2,
        expert_answer=q.expert_answer,
        learning_event=q.learning_event,
    )


async def _load_full(question_id: int, db: AsyncSession) -> Question | None:
    result = await db.execute(
        select(Question)
        .options(
            selectinload(Question.ai_answers),
            selectinload(Question.expert_answer),
            selectinload(Question.learning_event),
        )
        .where(Question.id == question_id)
    )
    return result.scalar_one_or_none()


async def create_question(text: str, db: AsyncSession) -> QuestionDetailRead:
    q = Question(text=text, status="pending_v1")
    db.add(q)
    await db.commit()
    await db.refresh(q)

    question_type = await reasoner.classify_question(text)
    evidence = await retrieval.retrieve(text)
    output = await reasoner.reason(text, evidence, question_type=question_type)

    db.add(AIAnswer(question_id=q.id, version="v1", answer_json=output.model_dump_json()))
    q.status = "awaiting_expert"
    await db.commit()
    logger.info("V1 stored for question %d (type=%s, confidence=%s)", q.id, question_type, output.confidence)

    return _parse_detail(await _load_full(q.id, db))


async def get_question_detail(question_id: int, db: AsyncSession) -> QuestionDetailRead | None:
    q = await _load_full(question_id, db)
    return _parse_detail(q) if q else None


async def list_questions(db: AsyncSession) -> list[Question]:
    result = await db.execute(select(Question).order_by(Question.created_at.desc()))
    return list(result.scalars().all())


async def submit_expert_answer(question_id: int, expert_text: str, db: AsyncSession) -> QuestionDetailRead:
    q = await db.get(Question, question_id)

    db.add(ExpertAnswer(question_id=question_id, text=expert_text))
    q.status = "learning"
    await db.commit()

    v1_row = (await db.execute(
        select(AIAnswer).where(AIAnswer.question_id == question_id, AIAnswer.version == "v1")
    )).scalar_one()
    v1_data = json.loads(v1_row.answer_json)
    v1_text = v1_data.get("answer", "")
    question_type = v1_data.get("question_type", "general")

    gap = await gap_analyzer.analyze(q.text, v1_text, expert_text)
    logger.info("Gap analysis: V1 recall=%.2f precision=%.2f (type=%s)", gap.fact_recall, gap.fact_precision, question_type)

    pattern = await pattern_store.save_pattern(q.text, gap, question_type)

    v1_score = gap.fact_recall

    if v1_score >= settings.V2_THRESHOLD:
        logger.info(
            "V1 fact_recall %.2f >= threshold %.2f — skipping V2 for question %d",
            v1_score, settings.V2_THRESHOLD, question_id,
        )
        db.add(LearningEvent(
            question_id=question_id,
            v1_similarity=v1_score,
            v2_similarity=v1_score,
            improvement_delta=0.0,
            pattern_json=pattern.model_dump_json(),
            gap_json=gap.model_dump_json(),
        ))
    else:
        patterns = await pattern_store.retrieve_patterns(q.text, settings.PATTERN_TOP_K, question_type)
        evidence = await retrieval.retrieve(q.text)
        v2_output = await reasoner.reason(q.text, evidence, patterns, question_type=question_type)
        db.add(AIAnswer(question_id=question_id, version="v2", answer_json=v2_output.model_dump_json()))

        gap_v2 = await gap_analyzer.analyze(q.text, v2_output.answer, expert_text)
        v2_score = gap_v2.fact_recall
        db.add(LearningEvent(
            question_id=question_id,
            v1_similarity=v1_score,
            v2_similarity=v2_score,
            improvement_delta=v2_score - v1_score,
            pattern_json=pattern.model_dump_json(),
            gap_json=gap_v2.model_dump_json(),
        ))
        logger.info(
            "Learning complete for question %d | V1 recall=%.2f V2 recall=%.2f Δ=%.2f",
            question_id, v1_score, v2_score, v2_score - v1_score,
        )

    q.status = "complete"
    await db.commit()
    logger.info("Question %d marked complete", question_id)

    return _parse_detail(await _load_full(question_id, db))
