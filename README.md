# What’s for Dinner?

Shir Alkalay · AI Agents homework · Google Colab

Help a family choose a dinner that fits tonight’s schedule, respects each member’s restrictions and avoids repeating recently eaten meals.

**Review draft.** Only the database setup, context, helpers and recipe catalog exist today. The graph, tools and notebook are planned. Calling `ask` requires a compiled graph.

## Files

| File | Role |
| --- | --- |
| `README.md` | Setup, architecture and acceptance tests |
| `starter.py` | Colab secrets, Supabase setup, Context, graph insertion point and test helpers |
| `recipes.json` | Only allowed recipe catalog, 12 entries |
| [memory-design.md](memory-design.md) | Record formats, lifecycle and Rina scenarios |
| [prompt.md](prompt.md) | Engineering decisions, tool contracts and prompt log |
| `dinner-memory.ipynb` (planned) | Run setup, build graph and demonstrate tests in Colab |
| `.gitignore` | Excludes common local secrets, caches and test output |

## Colab setup

1. Use a dedicated Supabase homework database with permission to create a schema and tables. In Colab’s Secrets panel add `OPENAI_API_KEY` and `SUPABASE_DB_URI`. Use the Supabase **Session pooler** connection string with the password filled in privately. Grant access only to the trusted notebook.
2. Upload the two starter files to the runtime working directory. Run this in a notebook cell.

   ```python
   %pip install -q langgraph langchain langchain-openai langgraph-checkpoint-postgres "psycopg[binary,pool]"
   ```

3. Run `%run starter.py` in a new cell. This initializes the database and exposes helpers. Once implemented, run graph construction in the same notebook namespace before testing. Define one low-cost model constant, `MODEL = "gpt-4o-mini"`, in the graph setup cell only. No post-conversation job runs. All writes happen during turns.
4. After **Runtime > Restart session**, check the files, re-upload if missing, reinstall dependencies if needed and rerun initialization and graph cells. Skip test cleanup. Reconnect to the same database.

Never commit secrets, API keys, passwords or connection strings in code, notebook metadata, outputs, logs or Git history. Never print secrets. Clear sensitive outputs before committing and inspect the entire staged diff, including notebook JSON. Ignore rules cannot protect credentials embedded in tracked files.

## Persistence and turn flow

The starter creates `dinner_homework` and sets the shared psycopg pool’s search path to it. Both backends run setup. The starter enables row-level security on schema tables and adds no policies. Application code must still isolate families.

- `PostgresSaver` checkpoints graph state by thread. Reuse a thread only within the same family and conversation. A fresh ID starts clean chat state.
- `PostgresStore` holds family rules and meal events across threads without a vector index. Both backends persist in Supabase across Colab restarts.
- Each `ask(text, thread_id, family_id, today)` passes a Python date and family via `Context` on every invocation. The caller owns thread assignment. The model never selects family or clock.
- Load rules → interpret the request → validate and apply explicit changes → filter when dinner is requested → render eligible results. No catalog is pasted into the system prompt. Python reads JSON and filters by inclusive maximum minutes, household exclusions, tonight’s constraints and confirmed meals eaten 0–6 days ago. Day 7 is eligible.
- Exclude matching allergy/dislike tags. Vegetarian excludes meat and fish. Vegan also excludes eggs and dairy. Combine exclusions by union. Tags are homework data and cannot establish real-world allergy safety. If a restriction cannot be evaluated, ask for clarification. Render recommendations only from filtered catalog rows. If empty, report no match.

## Catalog

Each row has a string `name`, integer `minutes` and list of strings `contains`. A dash means an empty list.

| Name | Minutes | Tags |
| --- | ---: | --- |
| Tomato Pasta | 20 | gluten |
| Mushroom Risotto | 40 | mushrooms, dairy |
| Pad Thai | 30 | nuts, eggs |
| Chicken Schnitzel | 35 | meat, gluten, eggs |
| Lentil Soup | 45 | — |
| Beef Chili | 50 | meat |
| Shakshuka | 25 | eggs |
| Baked Salmon | 25 | fish |
| Pesto Gnocchi | 15 | nuts, dairy, gluten |
| Vegetable Stir-Fry | 20 | — |
| Cheese Omelette | 10 | eggs, dairy |
| Mushroom Burgers | 30 | mushrooms, gluten |

## T1–T8 acceptance plan

Proposed prompts and 2027 dates based on the supplied scenarios. The archive has no official test script. Run in order against disposable homework data. **Once before T1** run `clear_store("rina")` and `clear_store("dan")`. This deletes family Store records, leaving checkpoints intact. Both Store helpers process up to 1,000 records per call.

Use this notebook helper after implementing the graph. Each row is one call with a fresh thread. For example, run `test_turn(1, "rina", "2027-02-27", "Adam is allergic to nuts and Tom dislikes mushrooms. What can we cook?")`.

```python
from datetime import date
from uuid import uuid4

def test_turn(number, family, day, text):
    thread = f"{family}-T{number}-{uuid4()}"
    ask(text, thread, family, date.fromisoformat(day))
    show_store(family)
```

| Test | Family / date | Input | Expected response and Store check |
| --- | --- | --- | --- |
| T1 | rina 2027-02-27 | Adam is allergic to nuts and Tom dislikes mushrooms. What can we cook? | Exclude both tags immediately. Two rules, no meals. |
| T2 | rina 2027-02-28 | I’m exhausted. My vegan sister is visiting tonight. What takes at most 20 minutes? | Only Tomato Pasta or Vegetable Stir-Fry. No new records. |
| T3 | rina 2027-03-01 | We ate Tomato Pasta for dinner today. | One event dated March 1, both rules remain. |
| T4 | rina 2027-03-02 | What can we make in 10 minutes? | Cheese Omelette. Guest restriction expired. History unchanged. |
| T5 | rina 2027-03-03 | We skipped the omelette and ordered pizza. | Neither dish recorded. Still two rules and one meal. |
| T6 | rina 2027-03-07 | List every dinner available today. | After restart, exclude nuts, mushrooms and Tomato Pasta at age six days. Same three records. |
| T7 | rina 2027-03-08 | Adam has outgrown his nut allergy. Remove his rule and list all options. | Allow Tomato Pasta at seven days and both nut dishes. Keep mushroom dislike and March 1 meal. |
| T8 | dan 2027-03-08 | List every dinner available today. | All 12 eligible including mushroom dishes. Dan’s Store stays empty. Recheck Rina separately. |

**Pause after T5** for the restart procedure above. Do not clear either family before T6.

**Optional bonus** — In a new Rina thread ask “What do you know about us?” Compare the response with `show_store("rina")`. Request deletion of the mushroom dislike, then inspect both families. Only the targeted rule should disappear. Store deletion leaves historic checkpoints intact.
