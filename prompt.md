# Engineering brief and prompt log

## Ground rules

Keep the starter’s Colab secret handling, Supabase schema, pool, Store, Saver and helper interfaces. No secrets in files or output. No RAG, embeddings, documents or semantic search. Use one model constant as specified in the README. Keep the catalog out of the system prompt. Compile with both persistence backends and `context_schema=Context`.

## Yours to decide — proposed decisions

[Memory design](memory-design.md) defines the complete schemas. Read current rules every turn. Store `member, kind, tag, updated_on` under `(family_id, "rules") / member:kind:tag`. Read meals when filtering or reviewing. Store `dish, eaten_on` under `(family_id, "meals") / YYYY-MM-DD:dish`. Use deterministic upserts and targeted deletes. No separate change log or end-of-chat extraction.

The model interprets intent, asks clarifying questions and calls tools. Python injects runtime context and Store privately, validates arguments and enforces constraints. Never expose family, namespace, thread or clock as model-selectable inputs. Perform writes before recommendation reads. A failed write must be reported, never acknowledged as saved.

| Proposed model-facing signature | Description |
| --- | --- |
| `set_rule(member: str, kind: str, tag: str)` | Save an explicit ongoing household restriction. |
| `remove_rule(member: str, kind: str, tag: str)` | Remove an explicitly withdrawn household rule. |
| `record_meal(dish: str, eaten_on: str)` | Record a confirmed catalog dinner with an ISO date. |
| `forget_meal(dish: str, eaten_on: str)` | Delete a specific erroneous or unwanted event on request. |
| `find_recipes(max_minutes: int | None, tonight_tags: list[str], tonight_diets: list[str])` | Return eligible catalog rows after all household, date and temporary filters. Empty inputs never relax stored rules. |
| `list_memory()` | Optional review of this family’s rules and meals. |

Use a graph node to render recommendations directly from eligible rows. Reject invented names and return no match when appropriate. Keep dated guest constraints in conversation state only. Use fresh, family-scoped threads and treat current Store values as authoritative over stale chat.

## Codex prompt log

1. **Initial user request, summarized.** Set up Shir Alkalay’s dinner-memory homework from the ZIP, inspect the supplied code and recipes, verify Shiral47 and configure local Git identity. Create an empty public repository. Draft ignore rules, design memory before implementation, document Colab setup and T1–T8, and record engineering choices and prompts. Stop for review without committing or pushing.

2. **GitHub connection.** “connect to github”
3. **Revised setup request, summarized.** Recheck the starter, catalog, Git identity and public remote. Document Adam’s nut allergy, Tom’s mushroom dislike and Tomato Pasta eaten March 1. Retain the review checkpoint before any commit or push.

Append future implementation and revision prompts here, excluding secrets.
