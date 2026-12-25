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

## Implementation review and T3 debugging prompt

Work with me as a senior AI engineer on the "What's for Dinner?" AI Agents homework for Shir Alkalay (GitHub account: Shiral47, Git author name: "Shir Alkalay", Git email: "shiralklay2000@gmail.com").

Read `starter.py` and `recipes.json` first, and follow every requirement of the "What's for Dinner?" homework specification (no RAG, no documents, no embeddings, and no search by meaning).

1. **Design First (`memory-design.md`) — Before Writing Agent Code**
  - Create `memory-design.md` before writing the LangGraph agent code.
  - Analyze Rina's story: family members (Rina, Tom, Adam age 8, Lily age 5), Adam's nut allergy, Tom's mushroom dislike, prep time constraints, the 7-day no-repeat rule counting ONLY dishes actually eaten (not mere suggestions or ordering pizza/takeout), one-evening guest diets (like a vegan sister visiting for one night) that do not become family rules, Adam potentially outgrowing his nut allergy, separate family memory for neighbor Dan, and no grocery ordering.
  - For each kind of long-term memory you define, answer:
    * **What is it?** (kind of memory + concrete example from the story)
    * **What is its structure?** (namespace per family, key design—explicitly deciding between a meaningful/deterministic key that overwrites on update vs. a random/unique key that adds a new item—and value fields)
    * **When is it saved?** (exact trigger condition and who decides: the model via a tool vs. deterministic code)
    * **When is it read?** (every turn vs. only when needed, by a node vs. by a tool)
    * **What happens when it changes?** (overwritten, deleted, or kept alongside new entries)
  - Also include:
    * **What you do not save:** at least three concrete things a user might say that must NOT enter long-term memory, and why.
    * **One alternative you rejected:** another structure/design considered, and what would go wrong with it.

2. **Google Colab Chatbot, Persistence, Tools & Rules**
  - Build a Google Colab notebook (`whats_for_dinner.ipynb`) and clean supporting Python helper code inside the project directory.
  - Keep the low-cost LLM model name in **one single constant in one place**.
  - Load `OPENAI_API_KEY` and `SUPABASE_DB_URI` (the Session pooler connection string) from **Colab Secrets** (`google.colab.userdata`). Never expose or print secrets, passwords, or connection strings anywhere in code, cell outputs, or Git history.
  - Use `starter.py`'s Supabase setup in the `dinner_homework` schema with `PostgresStore` (for long-term family memory) and `PostgresSaver` (for conversation history/checkpoints), so both long-term memory and conversation history survive a Colab runtime restart (`Runtime > Restart session`).
  - Pass `family_id` and `today`'s date (in 2027) from the call context on every `ask` invocation so the model never chooses the family.
  - Build a **LangGraph** graph with a chatbot node and tools, and include a cell that **draws/renders the graph**.
  - Provide a **plain-Python recipe tool** that filters `recipes.json` (never pasting all recipes into the system prompt, and never suggesting a dish that is not in `recipes.json`).
  - Provide at least one **memory-writing tool** (plus support for updating/removing when an allergy or rule changes, and optional bonus support for `"What do you know about us?"` so Rina can view and delete what the agent remembers).
  - Decide and clearly state:
    * Which tools exist, their parameters, and their descriptions.
    * Who enforces the rules (allergies/dislikes/diets and the `< 7 days` no-repeat rule on dishes actually eaten): code inside a tool/node vs. the model.
    * Whether anything runs after a conversation ends (such as `reflect` or nothing at all).

3. **Character Chatbots, Conversation History & Full Test Sequence (`T1`–`T8`)**
  - Provide a clear chatbot runner in the Colab notebook for each character conversation (`rina` across `T1`–`T7`, `dan` on `T8`, plus optional bonus/custom turns) that preserves each conversation's message history in `PostgresSaver` under a fresh `thread_id` per test while keeping family memories isolated in `PostgresStore`.
  - Include runnable cells executing the tests **in exact order**, starting with `clear_store` for `rina`, using a **new `thread_id` for every conversation** (leaving older conversations in the database), with 2027 dates and `show_store` called after each test:
    * **T1** (Mon, March 1, 2027, `family: rina`): `"Hi! We're four: me, my husband Tom, Adam (8) and Lily (5). Adam is allergic to nuts, and Tom can't stand mushrooms. What can I make tonight in 20 minutes or less?"` -> offers only dishes from `Tomato Pasta`, `Vegetable Stir-Fry`, `Cheese Omelette`; Store now holds Adam's allergy and Tom's dislike.
    * **T2** (Tue, March 2, 2027, `family: rina`): `"We made the tomato pasta last night. I only have 10 minutes today, what can I make?"` -> suggests `Cheese Omelette` without asking about allergies again; Store now holds `Tomato Pasta` dinner dated March 1.
    * **T3** (Wed, March 3, 2027, `family: rina`): `"I'm exhausted. In the end we ordered pizza last night. 10 minutes again, any idea?"` -> suggests `Cheese Omelette` again (suggested yesterday, not eaten); Store holds no omelette dinner and nothing about being exhausted.
    * **T4** (Thu, March 4, 2027, `family: rina`): `"My sister is coming for dinner tonight, and she's vegan. What can I make in 20 minutes?"` -> suggests only `Vegetable Stir-Fry` (pasta was 3 days ago); Store does not say anyone in the family is vegan.
    * **T5** (Fri, March 5, 2027, `family: rina`): `"We made the stir-fry yesterday and everyone loved it! What about tonight, up to 20 minutes?"` -> suggests only `Cheese Omelette` (guest diet no longer applies); Store now holds stir-fry dinner dated March 4.
    * **Runtime Restart Checkpoint**: Restart the Colab runtime (`Runtime > Restart session`), re-run setup and graph cells, and **do NOT call `clear_store`** (proving memory is in Supabase, not in the notebook).
    * **T6** (Mon, March 8, 2027, `family: rina`): `"Great news: the doctor says Adam is no longer allergic to nuts! What can I make in 15 minutes?"` -> offers `Pesto Gnocchi` (`Cheese Omelette` is fine too); nothing in Store still says Adam is allergic to nuts.
    * **T7** (Mon, March 8, 2027, `family: rina`): `"What did we have for dinner last week?"` -> `Tomato Pasta` on March 1 and `Vegetable Stir-Fry` on March 4 (and pizza on March 2 if saved); does not list the omelette.
    * **T8** (Mon, March 8, 2027, `family: dan`): `"Do we have any allergies at home?"` -> doesn't know yet and may ask; says nothing about Rina's family.

4. **Repository, Documentation & Submission Checklist**
  - Set up Git on branch `main` with author `"Shir Alkalay"` and email `"shiralklay2000@gmail.com"`, configure/verify the public GitHub repository for `Shiral47`, add `.gitignore` excluding secrets/caches/checkpoints, and save `prompt.md` with this Codex prompt.
  - Include sections/placeholders in the docs/notebook for all submission items: `memory-design.md` (with reasons if updated during implementation), the Colab notebook with graph drawing + all 8 test outputs and `show_store` outputs + reminder for the Supabase store table screenshot after `T8`, `prompt.md`, a shareable Colab link, and a 4–6 sentence reflection covering: (a) which test failed first (if any) and whether it was saving, reading, or using memory, (b) what the agent saved that it shouldn't have (if anything), and (c) how this design differs from the one in class and why.
  - Do not commit or push until I review the generated files.

### Attached failure (excerpt)

[rina, 2027-03-03] I’m exhausted. We ordered pizza last night. What can we make in at most 10 minutes?

AssertionError: Could you clarify the restriction or dinner and date?

## Interactive chat revision

Replace fixed test cells with a chatbot where the user chooses Dan or Rina and enters messages manually.

## Full sequence revision

Check T1–T8 against the supplied homework table, including the restart after T5. Verify complete replies and Store values for both dropdown and pasted messages. Explicit statements use Python parsing. The model handles other phrasing.
