from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class Document(BaseModel):
    id: str
    content: str
    source: str
    metadata: dict[str, Any] = {}


class ScoredDoc(BaseModel):
    document: Document
    score: float


class EvidenceItem(BaseModel):
    source: str
    doc_id: str
    excerpt: str
    score: float = 0.0


class ReasoningOutput(BaseModel):
    answer: str
    reasoning_trace: list[str]
    evidence_used: list[EvidenceItem]
    confidence: str = Field(pattern="^(high|medium|low)$")
    gaps_noted: list[str]
    question_type: str = "general"


class QuestionCreate(BaseModel):
    text: str = Field(min_length=10, max_length=2000)


class QuestionRead(BaseModel):
    id: int
    text: str
    status: str
    created_at: datetime
    model_config = {"from_attributes": True}


class AIAnswerRead(BaseModel):
    id: int
    version: str
    answer_json: str
    created_at: datetime
    model_config = {"from_attributes": True}


class ExpertAnswerCreate(BaseModel):
    text: str = Field(min_length=10)


class ExpertAnswerRead(BaseModel):
    id: int
    text: str
    created_at: datetime
    model_config = {"from_attributes": True}


class GapAnalysis(BaseModel):
    matched_facts: list[str]
    missing_facts: list[str]
    hallucinated_facts: list[str]
    learned_pattern: str
    pattern_keywords: list[str]

    @property
    def fact_recall(self) -> float:
        total = len(self.matched_facts) + len(self.missing_facts)
        return len(self.matched_facts) / total if total else 1.0

    @property
    def fact_precision(self) -> float:
        total = len(self.matched_facts) + len(self.hallucinated_facts)
        return len(self.matched_facts) / total if total else 1.0


class LearningEventRead(BaseModel):
    id: int
    question_id: int
    v1_similarity: float
    v2_similarity: float | None
    improvement_delta: float | None
    pattern_json: str
    gap_json: str | None = None
    created_at: datetime
    model_config = {"from_attributes": True}


class LearnedPattern(BaseModel):
    pattern_id: str
    question_context: str
    pattern_description: str
    keywords: list[str]
    improvement_hint: str


class QuestionDetailRead(BaseModel):
    question: QuestionRead
    v1_answer: AIAnswerRead | None = None
    v2_answer: AIAnswerRead | None = None
    expert_answer: ExpertAnswerRead | None = None
    learning_event: LearningEventRead | None = None


class AnalyticsSummary(BaseModel):
    total_questions: int
    completed_cycles: int
    avg_v1_fact_recall: float
    avg_v2_fact_recall: float
    avg_v1_fact_precision: float
    avg_v2_fact_precision: float
    avg_improvement_delta: float
    knowledge_doc_count: int
    pattern_count: int


class IngestResult(BaseModel):
    total_docs: int
    by_source: dict[str, int]
