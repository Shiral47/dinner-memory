# Engineering brief and prompt log

## Ground rules

Keep the starter’s Colab secret handling, Supabase schema, pool, Store, Saver and helper interfaces. No secrets in files or output. No RAG, embeddings, documents or semantic search. Use one model constant in dinner_agent.py. Keep the catalog out of the system prompt. Compile with both persistence backends and `context_schema=Context`.

## Yours to decide — proposed decisions

[Memory design](memory-design.md) defines the complete schemas. Read current rules every turn. Store `member, kind, tag, updated_on` under `(family_id, "rules") / member:kind:tag`. Read meals when filtering or reviewing. Store `dish, eaten_on` under `(family_id, "meals") / YYYY-MM-DD:dish`. Use deterministic upserts and targeted deletes. No separate change log or end-of-chat extraction.

The model interprets intent, asks clarifying questions and calls tools. Python injects runtime context and Store privately, validates arguments and enforces constraints. Never expose family, namespace, thread or clock as model-selectable inputs. Perform writes before recommendation reads. A failed write must be reported, never acknowledged as saved.

| Tool | Purpose |
| --- | --- |
| apply_changes(plan: Plan) | Validate rules (action, member, kind, tag) and meals (action, dish, when). Write or remove exact family keys. |
| find_recipes(minutes: int or None, temporary: list[str]) | Apply time, guest, household and seven-day constraints. |
| review_memory(scope: str) | Return allergies, last_week or memory from the current family. |

The chatbot returns a structured plan. The tools node dispatches operations in order and renders catalog results directly. The model interprets confirmations and temporary scope. Python resolves relative dates and validates keys. No reflection runs.

## Codex prompt log

1. **Initial user request, summarized.** Set up Shir Alkalay’s dinner-memory homework from the ZIP, inspect the supplied code and recipes, verify Shiral47 and configure local Git identity. Create an empty public repository. Draft ignore rules, design memory before implementation, document Colab setup and T1–T8, and record engineering choices and prompts. Stop for review without committing or pushing.

2. **GitHub connection.** “connect to github”
3. **Revised setup request, summarized.** Recheck the starter, catalog, Git identity and public remote. Document Adam’s nut allergy, Tom’s mushroom dislike and Tomato Pasta eaten March 1. Retain the review checkpoint before any commit or push.

4. Build the standalone Colab notebook, LangGraph agent, graph drawing, March 1–8 acceptance suite, restart checkpoint and optional review. Explain Python versus model responsibilities and pre-commit checks.

Append future implementation and revision prompts here, excluding secrets.
