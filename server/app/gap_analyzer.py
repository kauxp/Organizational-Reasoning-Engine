import json
import logging
import re
from textwrap import dedent

from app.llm.factory import get_llm_provider
from app.schemas import GapAnalysis

logger = logging.getLogger(__name__)


def _extract_json(text: str) -> str:
    start = text.find('{')
    if start == -1:
        raise ValueError("No JSON object in response")
    depth, i = 0, start
    for i, ch in enumerate(text[start:], start):
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    raise ValueError("Unmatched braces in response")


async def analyze(question: str, ai_answer: str, expert_answer: str) -> GapAnalysis:
    llm = get_llm_provider()
    system = dedent("""
        You are a strict AI evaluation expert. Compare an AI answer to a human expert answer fact by fact.

        Extract every concrete, specific claim from the expert answer — names, numbers, dates, file paths,
        commit hashes, ticket IDs, service names, exact metrics, people involved, decisions made.
        These are the ground truth facts. Every single one matters.

        Classify each fact:
        - matched_facts: fact is present in the AI answer (even if worded differently)
        - missing_facts: fact is in the expert answer but the AI did not mention it at all
        - hallucinated_facts: AI stated something specific that the expert answer does not confirm

        Be exhaustive. Do not skip small details — a missing person name, a missing line number,
        a missing commit hash, or a missing exact metric all count as missing facts.

        Respond with a JSON object matching this exact schema:
        {
          "matched_facts": ["<fact>", ...],
          "missing_facts": ["<fact>", ...],
          "hallucinated_facts": ["<fact>", ...],
          "learned_pattern": "<one sentence: what specific type of detail the AI consistently misses>",
          "pattern_keywords": ["<keyword>", ...]
        }
    """).strip()

    user = (
        f"Question: {question}\n\n"
        f"AI Answer:\n{ai_answer}\n\n"
        f"Expert Answer:\n{expert_answer}\n\n"
        "Classify the facts. Respond with only the JSON object."
    )

    try:
        raw = await llm.complete(system, user)
        return GapAnalysis.model_validate(json.loads(_extract_json(raw)))
    except Exception:
        logger.exception("Gap analysis failed; using fallback")
        return GapAnalysis(
            matched_facts=[],
            missing_facts=["Could not complete gap analysis"],
            hallucinated_facts=[],
            learned_pattern="When unsure, check multiple sources before concluding.",
            pattern_keywords=["evidence", "verification"],
        )
