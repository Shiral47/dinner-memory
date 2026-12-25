# What’s for Dinner?

Shir Alkalay · AI Agents homework · Google Colab

Help a family choose a dinner that fits tonight’s schedule, respects each member’s restrictions and avoids repeating recently eaten meals.

Open [whats_for_dinner.ipynb](whats_for_dinner.ipynb) with Colab’s Upload tab. The notebook embeds the reviewed files. No checkout is needed.

## Files

| File | Role |
| --- | --- |
| `README.md` | Setup, architecture and acceptance tests |
| `starter.py` | Colab secrets, Supabase setup, Context, graph insertion point and test helpers |
| `recipes.json` | Only allowed recipe catalog, 12 entries |
| [memory-design.md](memory-design.md) | Record formats, lifecycle and Rina scenarios |
| [prompt.md](prompt.md) | Engineering decisions, tool contracts and prompt log |
| `whats_for_dinner.ipynb` | Run setup, build graph and demonstrate tests in Colab |
| `.gitignore` | Excludes common local secrets, caches and test output |
| `dinner_agent.py` | Structured model plan, scoped tools, recipe filters and graph |
| `chat_ui.py` | Interactive character selector, chat and memory display |
| `build_notebook.py` | Regenerate the standalone notebook after source edits |
| `test_offline.py` | Run notebook assertions with scripted intents and in-memory LangGraph backends |

## Colab setup

1. Use a dedicated Supabase homework database with permission to create a schema and tables. In Colab’s Secrets panel add `OPENAI_API_KEY` and `SUPABASE_DB_URI`. Use the Supabase **Session pooler** connection string with the password filled in privately. Grant access only to the trusted notebook.
2. Run all cells. The final panel opens in free chat. Choose Rina or Dan and a date, type a message and press Send. No test runs or deletions happen on startup.
3. Follow-ups keep the thread. New chat, a date change or a character switch starts a fresh thread. Show memory reads the selected family only.
4. Optional homework sequence: in a disposable database only, clear both test families once with the starter helpers. Remove that cleanup cell before restarting. Pick T1–T8 from the dropdown and press Send individually. Capture each answer and memory before switching. After T5 restart the session, rerun setup and chat, then check Rina’s memory before T6.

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

Each prompt opens a new UUID thread. Send calls ask and show_store. Compare the answers with the expectations below. All dates are in March 2027.

| Test | Day | Family | Expected |
| --- | --- | --- | --- |
| T1 | 1 | rina | Save Adam’s nut allergy and Tom’s mushroom dislike. Pasta, stir-fry and omelette fit 20 minutes. |
| T2 | 2 | rina | Save March 1 pasta. Omelette in 10 minutes. |
| T3 | 3 | rina | Ignore fatigue and pizza. Omelette still eligible. |
| T4 | 4 | rina | Vegan guest tonight only. Stir-fry in 20 minutes. |
| T5 | 5 | rina | Save March 4 stir-fry. Omelette only. Restart now. |
| T6 | 8 | rina | Verify persistence. Remove Adam’s allergy. Gnocchi and omelette in 15 minutes. |
| T7 | 8 | rina | Previous Monday–Sunday contains March 1 pasta and March 4 stir-fry. |
| T8 | 8 | dan | No known allergies or Rina data. Capture the Supabase Store screenshot. |

For local verification install the notebook dependencies plus nbformat and ipywidgets. Run `python build_notebook.py` then `python test_offline.py`. This checks the graph and filters with the original messages and quoted multiline copies. Live model interpretation and database persistence require the Colab run.

**Optional bonus** — In a new Rina thread ask “What do you know about us?” Compare the response with `show_store("rina")`. Request deletion of the mushroom dislike, then inspect both families. Only the targeted rule should disappear. Store deletion leaves historic checkpoints intact.

## Submission checklist

- Review [memory-design.md](memory-design.md) for the T3 change and [prompt.md](prompt.md) for the task and tool contracts.
- Upload the local notebook for this revision. The [GitHub-backed Colab link](https://colab.research.google.com/github/Shiral47/dinner-memory/blob/main/whats_for_dinner.ipynb) follows the published branch and will show older code until publication.
- Save a private executed copy with the graph, eight answers and eight Store displays. Record its viewer link here after checking permissions: **[executed Colab link]**.
- After T5, copy the printed thread ID. Restart and run section 1 only. Before T6 verify the four Store keys and optionally inspect the prior two messages with the snippet below. Use only your own T5 thread.
- After T8 attach **[cropped dinner_homework.store screenshot]** before testing deletion. Review all outputs for credentials. Keep the public source notebook output-free.

```python
thread_id = input("T5 thread ID: ").strip()
assert thread_id.startswith("rina-T5-")
previous = graph.get_state({"configurable": {"thread_id": thread_id}})
assert len(previous.values["messages"]) == 2
print("Recovered T5 conversation.")
```

## Reflection draft

T3 was the first reported failure in Colab. The Store showed the two rules and the March 1 dinner, so the failure appeared while using memory to answer the request. I found no unwanted record for fatigue, pizza or the suggested omelette. I separated the takeout report from the time constraint so the filter could answer the dinner question. In class we used [insert the actual class memory design], while this agent uses stable member-specific rule keys and dated meal keys so a changed allergy can be removed without erasing dinner history.
