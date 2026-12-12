# Implementation Plan — Marketing Campaign Optimization Agent

## 1. Architectural Principles

1. **Deterministic Math & Guardrails + LLM Reasoning**:
   - All SQL queries, `as_of` cutoff filtering, metric calculations (`cost_per_outcome`, `net_value`, `max_confirmed_outcomes`, secondary rates), eligibility checks, spend-cap reconciliation, and JSON schema validation are **100% deterministic Python**.
   - The LLM orchestrator handles request interpretation (`question` nuances, test budgets/deadlines), tool selection, creative/VLM inspection, A/B comparison synthesis, creative recommendations, and rationale generation.
2. **Strict `as_of` Isolation**: Every SQLite retrieval tool enforces `reported_on <= as_of` (and `effective_on <= as_of`, `delivery_date <= as_of`) at the query layer so future data can never leak into the agent's context.
3. **Selective Multimodal Inspection + Caching**:
   - Use `google-genai` (`gemini-2.5-flash` for fast, low-cost reasoning/VLM and `gemini-2.5-pro` only if escalation is needed, or `gemini-2.5-flash` with structured JSON output).
   - Cache creative visual descriptions by `media_path` (since 88 media files are reused across 500 requests!) to slash token usage, latency, and API cost.

---

## 2. Proposed Module Layout (`code/`)

```text
code/
├── main.py                      # CLI entry point: runs 500 requests -> ../output.csv + traces
├── config.py                    # Env vars (GEMINI_API_KEY), model names, pricing table, paths
├── db/
│   ├── connection.py            # Read-only SQLite connection pool & query helpers
│   └── tools.py                 # 9 independent retrieval tools (briefs, scopes, ads, limits, delivery, outcomes, secondary, ab_tests, video_segments)
├── creative/
│   ├── inspector.py             # On-demand image (.jpg) & video (.mp4) VLM inspection + disk cache
├── engine/
│   ├── metrics.py               # Deterministic primary/secondary metric & net_value calculators
│   ├── allocator.py             # Deterministic cap-respecting budget allocator & reconciler
│   └── validator.py             # Output schema, JSON, budget, and constraint validator
├── agent/
│   ├── orchestrator.py          # Agent loop: gathers evidence, calls VLM if needed, produces structured plan
│   ├── prompts.py               # System & structured output prompts
│   └── tracker.py               # Token usage, latency, cost, and raw trace logger
└── evaluation/
    ├── main.py                  # Full-run evaluator generating evaluation.md & usage_report.md
    ├── checks.py                # Deterministic + LLM-judge checks (evidence, reasoning, decision)
    ├── evaluation.md            # Generated per-case verdicts (500 cases)
    └── usage_report.md          # Generated token & cost breakdown
```

---

## 3. Tech Stack & Model Choices

- **Language**: Python 3.12 (`sqlite3`, `csv`, `json`, `pydantic` — already installed).
- **LLM & VLM SDK**: `google-genai` (already installed), configured via `GEMINI_API_KEY` in `.env` (excluded from `code.zip`).
- **Primary Model**: `gemini-2.5-flash` (fast, native multimodal for both images and videos, structured JSON output, low cost across 500 requests).
- **Caching**: Disk-backed JSON cache for `media_path` VLM analyses and parsed `campaign_briefs/*.md`.

---

## 4. Prioritized Phased Roadmap

1. **Phase 3 — Data Retrieval Tools & Deterministic Metrics**: Build `code/db/tools.py` and `code/engine/metrics.py` with unit tests against `sample_marketing_requests.csv` (`case_01`, `case_02`, `case_03`, `case_12`, `case_27`).
2. **Phase 4 — Agent Orchestrator & Structured Output**: Build `code/agent/orchestrator.py` and `code/agent/tracker.py`; test on a 5-case sample slice.
3. **Phase 5 — Creative Intelligence**: Build `code/creative/inspector.py` with `google-genai` multimodal file/frame inspection and `media_path` caching; verify on video-segment cases (`case_01`).
4. **Phase 6 — Budget Allocation & Output Validation**: Build `code/engine/allocator.py` and `code/engine/validator.py`; run on all **37 sample requests** and benchmark against `sample_output.csv`.
5. **Phase 7 — Evaluation Framework**: Build `code/evaluation/main.py` to score evidence retrieval, metric accuracy, constraint compliance, comparisons, and rationale consistency, outputting `evaluation.md` and `usage_report.md`.
6. **Phase 8 & 9 — Full 500-Request Execution & Error Analysis**: Run `python code/main.py` on `dataset/marketing_requests.csv`, run the evaluator on all 500 cases, fix any systematic edge cases, and re-run cleanly.
7. **Phase 10 — Submission Packaging**: Verify `output.csv`, `code.zip`, and `chat_transcript.zip` (`log.txt` + `agent-trace.zip`) against `SUBMISSION.md`.
