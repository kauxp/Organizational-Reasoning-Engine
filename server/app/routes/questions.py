import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Question
from app.question_flow import create_question, get_question_detail, list_questions, submit_expert_answer
from app.schemas import ExpertAnswerCreate, QuestionCreate, QuestionDetailRead, QuestionRead

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/questions", tags=["questions"])


@router.post("", response_model=QuestionDetailRead, status_code=201)
async def submit_question(body: QuestionCreate, db: AsyncSession = Depends(get_db)):
    return await create_question(body.text, db)


@router.get("", response_model=list[QuestionRead])
async def get_questions(db: AsyncSession = Depends(get_db)):
    return await list_questions(db)


@router.get("/{question_id}", response_model=QuestionDetailRead)
async def get_question(question_id: int, db: AsyncSession = Depends(get_db)):
    detail = await get_question_detail(question_id, db)
    if not detail:
        raise HTTPException(status_code=404, detail="Question not found")
    return detail


@router.post("/{question_id}/fail", status_code=204)
async def fail_question(question_id: int, db: AsyncSession = Depends(get_db)):
    q = await db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    q.status = "failed"
    await db.commit()


@router.post("/{question_id}/expert-answer", response_model=QuestionDetailRead)
async def post_expert_answer(
    question_id: int,
    body: ExpertAnswerCreate,
    db: AsyncSession = Depends(get_db),
):
    q = await db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    if q.status in ("learning", "complete"):
        raise HTTPException(status_code=409, detail="Expert answer already submitted")
    if q.status != "awaiting_expert":
        raise HTTPException(status_code=422, detail="V1 answer not ready yet")
    return await submit_expert_answer(question_id, body.text, db)
