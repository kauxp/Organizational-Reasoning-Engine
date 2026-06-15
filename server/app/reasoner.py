import json
import logging
from textwrap import dedent

from app.llm.factory import get_llm_provider
from app.schemas import EvidenceItem, LearnedPattern, ReasoningOutput, ScoredDoc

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

_QUESTION_TYPES = "incident | ownership | decision | blocker | general"


async def classify_question(question: str) -> str:
    llm = get_llm_provider()
    return await _classify(llm, question)


async def reason(
    question: str,
    evidence: list[ScoredDoc],
    learned_patterns: list[LearnedPattern] | None = None,
    question_type: str | None = None,
) -> ReasoningOutput:
    llm = get_llm_provider()
    q_type = question_type or await _classify(llm, question)
    gathered = await _gather(llm, question, q_type, evidence)
    gaps = await _identify_gaps(llm, question, gathered)
    output = await _conclude(llm, question, q_type, gathered, gaps, learned_patterns)
    output.question_type = q_type
    return output


async def _classify(llm, question: str) -> str:
    system = "You classify engineering questions into categories. Reply with exactly one word."
    user = f"Category options: {_QUESTION_TYPES}\n\nQuestion: {question}\n\nCategory:"
    try:
        result = await llm.complete(system, user)
        category = result.strip().lower().split()[0]
        return category if category in _QUESTION_TYPES.split(" | ") else "general"
    except Exception:
        logger.exception("Classify stage failed")
        return "general"


async def _gather(llm, question: str, question_type: str, evidence: list[ScoredDoc]) -> list[ScoredDoc]:
    if not evidence:
        return []
    evidence_block = "\n\n".join(
        f"[{i+1}] (source={e.document.source}, id={e.document.id})\n{e.document.content[:400]}"
        for i, e in enumerate(evidence)
    )
    system = dedent("""
        You are an expert engineer selecting the most relevant evidence to answer a question.
        Reply with a JSON array of integers representing the indices (1-based) of relevant evidence.
        Example: [1, 3, 5]
    """).strip()
    user = (
        f"Question type: {question_type}\nQuestion: {question}\n\n"
        f"Evidence:\n{evidence_block}\n\nWhich indices are relevant? Reply with only the JSON array."
    )
    try:
        raw = await llm.complete(system, user)
        indices = json.loads(raw.strip().strip("```json").strip("```"))
        selected = [evidence[i - 1] for i in indices if 1 <= i <= len(evidence)]
        return selected if selected else evidence[:3]
    except Exception:
        logger.warning("Gather stage JSON parse failed; using top-3 evidence")
        return evidence[:3]


async def _identify_gaps(llm, question: str, gathered: list[ScoredDoc]) -> list[str]:
    if not gathered:
        return ["No evidence found in knowledge base"]
    evidence_block = "\n".join(f"- [{e.document.source}] {e.document.content[:200]}" for e in gathered)
    system = dedent("""
        You identify what information is MISSING from the available evidence.
        Reply with a JSON array of strings. Each string is one specific gap.
        Example: ["No commit reference for the fix", "Unclear who made the decision"]
    """).strip()
    user = f"Question: {question}\n\nAvailable evidence:\n{evidence_block}\n\nWhat is missing?"
    try:
        raw = await llm.complete(system, user)
        return json.loads(raw.strip().strip("```json").strip("```"))
    except Exception:
        logger.warning("Gap stage JSON parse failed; returning generic gap")
        return ["Some context may be missing from the knowledge base"]


async def _conclude(
    llm,
    question: str,
    question_type: str,
    gathered: list[ScoredDoc],
    gaps: list[str],
    learned_patterns: list[LearnedPattern] | None,
) -> ReasoningOutput:
    evidence_block = "\n\n".join(
        f"[{e.document.source} / {e.document.id}]\n{e.document.content[:500]}"
        for e in gathered
    ) or "No relevant evidence found."

    patterns_block = ""
    if learned_patterns:
        patterns_block = (
            "\n\nLEARNED PATTERNS — a previous answer on this topic was corrected by an expert. "
            "You MUST incorporate these specific facts in your answer:\n" +
            "\n".join(
                f"- {p.pattern_description}\n  Specifically include: {p.improvement_hint}"
                for p in learned_patterns
            )
        )

    system = dedent("""
        You are a senior engineering expert answering internal organizational questions.

        Rules:
        - Every specific detail matters: names, commit hashes, ticket IDs, file paths, line numbers,
          exact metrics, timestamps, service names, and the people involved.
        - Never paraphrase when a specific fact exists — use the exact value from the evidence.
        - If you know who did something, name them. If you know the exact number, state it.
        - If evidence is insufficient for a specific claim, say so in gaps_noted. Do not guess.
        - Ground every sentence in the evidence provided.

        Your response MUST be valid JSON matching this exact schema:
        {
          "answer": "<string>",
          "reasoning_trace": ["<step1>", "<step2>", ...],
          "evidence_used": [
            {"source": "<source>", "doc_id": "<id>", "excerpt": "<short quote>", "score": <float>}
          ],
          "confidence": "<high|medium|low>",
          "gaps_noted": ["<gap1>", ...]
        }
    """).strip()

    user = (
        f"Question type: {question_type}\nQuestion: {question}\n\n"
        f"Evidence:\n{evidence_block}\n"
        f"Known gaps: {json.dumps(gaps)}"
        f"{patterns_block}\n\nRespond with only the JSON object."
    )

    fallback = ReasoningOutput(
        answer="Unable to generate a confident answer from available evidence.",
        reasoning_trace=["Evidence retrieved", "LLM response could not be parsed"],
        evidence_used=[
            EvidenceItem(source=e.document.source, doc_id=e.document.id, excerpt=e.document.content[:150], score=e.score)
            for e in gathered[:3]
        ],
        confidence="low",
        gaps_noted=gaps,
    )

    try:
        raw = await llm.complete(system, user)
        return ReasoningOutput.model_validate(json.loads(_extract_json(raw)))
    except Exception:
        logger.exception("Conclude stage JSON parse failed; using fallback")
        return fallback
