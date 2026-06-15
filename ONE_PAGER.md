# INT-AI-01 — Organizational Reasoning Engine

## What it is

A Q&A system that answers questions about internal engineering knowledge — past incidents, commits, architecture decisions, Slack threads — and gets better over time when experts correct its answers.

---

## Architecture

```
  "Why was the v2.3.1 release delayed?"
                    │
                    ▼
         ┌─────────────────────┐
         │  Classify question  │  → type: incident
         └─────────────────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │      Retrieve       │  semantic + BM25 → RRF → BGE reranker
         └─────────────────────┘
           │    │    │    │
        commits issues slack wiki
           │    │    │    │
           └────┴────┴────┘
                    │  top-5 docs
                    ▼
         ┌─────────────────────┐
         │       Reason        │  Gather → Gaps → Conclude
         └─────────────────────┘
                    │
                    ▼
             V1 Answer  (score: 55%)
                    │
         expert submits correction
                    │
                    ▼
         ┌─────────────────────┐
         │    Gap Analysis     │  diff V1 vs expert
         └─────────────────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │    Save Pattern     │  stored in Chroma for future questions
         └─────────────────────┘
                    │
             V1 score < 0.75?
               /          \
             yes            no
              │              │
              ▼              ▼
      Re-reason with    skip V2
      patterns injected (V1 already strong)
              │
              ▼
         V2 Answer  (score: 75%, Δ +20%)
```

---

## Assumptions

- **Data fits in memory.** Everything lives in a local Chroma instance. No streaming or pagination.
- **Expert answers are correct.** Gap analysis fully trusts the correction. No handling for conflicting experts.
- **LLM similarity score = answer quality.** It's a heuristic — good enough for demo, not ground truth.
- **Similar questions recur.** Patterns only compound in value if the same kinds of questions come up again, which is realistic for org knowledge.
- **One provider at a time.** Switched via env var. No fallback.

---

## Results

4 expert correction cycles on a synthetic knowledge base (115 docs, 4 sources):

| Question                 | V1  | V2  | Δ                         |
| ------------------------ | --- | --- | ------------------------- |
| Release delay root cause | 95% | —   | skipped (above threshold) |
| Service ownership        | 90% | —   | skipped                   |
| Incident cause           | 85% | —   | skipped                   |
| Auth migration owner     | 55% | 60% | +5%                       |

Before the V2 threshold guard, pattern injection was actively hurting strong answers — average delta was −17.5%. After: V2 only runs when V1 is below 0.75.

---

## Future Improvements

**1. Evaluation framework** — a small gold dataset (20–30 pairs) to score V1/V2 on every change. Right now accuracy is only measured against the submitting expert, so there's no way to catch regressions.

**2. Retrieval debugger** — show which docs were retrieved, scores at each stage, and how they influenced the answer. Hard to diagnose bad answers without this.

**3. Source citations** — link the specific docs that grounded each answer (Slack thread, commit, wiki page). The data is already in `evidence_used`, just needs a UI change.

**4. Pattern viewer** — list all learned patterns, their type, and how often they get retrieved. Currently they're a black box inside Chroma.

**5. Better analytics** — per-type accuracy trends, pattern hit rate, which sources matter most. The current dashboard only tracks V1→V2 delta.

**6. Multi-hop reasoning** — follow references across sources before answering (Slack → Jira → commit → ADR). Single-hop retrieval misses these chains.

**7. Connector management UI** — configure and re-sync sources from the frontend instead of restarting the server.

**8. Ingestion monitoring** — track when each source last synced, what changed, surface errors. Currently ingest is fire-and-forget.

**9. Streaming responses** — stream the answer token-by-token instead of waiting for the full pipeline. Cuts perceived latency a lot.
