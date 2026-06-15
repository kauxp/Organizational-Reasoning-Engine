import json
import logging
import uuid

from app.chroma import get_embedding_fn, get_patterns_collection
from app.schemas import GapAnalysis, LearnedPattern

logger = logging.getLogger(__name__)


async def save_pattern(question: str, gap: GapAnalysis, question_type: str = "general") -> LearnedPattern:
    collection = get_patterns_collection()
    pattern_id = str(uuid.uuid4())

    pattern = LearnedPattern(
        pattern_id=pattern_id,
        question_context=question,
        pattern_description=gap.learned_pattern,
        keywords=gap.pattern_keywords,
        improvement_hint=(
            f"Missing: {'; '.join(gap.missing_facts[:2]) or 'none'}. "
            f"Hallucinated: {'; '.join(gap.hallucinated_facts[:2]) or 'none'}."
        ),
    )

    collection.upsert(
        ids=[pattern_id],
        documents=[f"Question context: {question}\nPattern: {gap.learned_pattern}\nKeywords: {', '.join(gap.pattern_keywords)}"],
        metadatas=[{
            "pattern_id": pattern_id,
            "question_context": question,
            "pattern_description": gap.learned_pattern,
            "keywords": json.dumps(gap.pattern_keywords),
            "improvement_hint": pattern.improvement_hint,
            "question_type": question_type,
        }],
    )

    logger.info("Saved learned pattern %s (type=%s)", pattern_id, question_type)
    return pattern


async def retrieve_patterns(question: str, top_k: int, question_type: str = "general") -> list[LearnedPattern]:
    collection = get_patterns_collection()
    if collection.count() == 0:
        return []

    ef = get_embedding_fn()
    results = collection.query(
        query_embeddings=[ef.embed_query(question)],
        n_results=min(top_k, collection.count()),
        include=["metadatas", "distances"],
    )

    patterns = []
    for meta in results["metadatas"][0]:
        try:
            patterns.append(LearnedPattern(
                pattern_id=meta["pattern_id"],
                question_context=meta["question_context"],
                pattern_description=meta["pattern_description"],
                keywords=json.loads(meta.get("keywords", "[]")),
                improvement_hint=meta.get("improvement_hint", ""),
            ))
        except Exception:
            logger.warning("Could not parse stored pattern metadata")

    logger.info("Retrieved %d patterns for: %.60s", len(patterns), question)
    return patterns
