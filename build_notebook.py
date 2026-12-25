"""Regenerate the standalone Colab notebook from the reviewed source files."""
import json
from pathlib import Path

cells = []


def read(name):
    return Path(name).read_text(encoding="utf-8").strip()


def cell(source, kind="code"):
    item = dict(cell_type=kind, metadata={}, id=f"step-{len(cells):02}",
                source=source.strip().splitlines(True))
    if kind == "code":
        item.update(outputs=[], execution_count=None)
    cells.append(item)


def md(text):
    cell(text, "markdown")


md("""# What's for Dinner? · Shir Alkalay
**Run section 1, then section 2 once. Stop after T5.** Use a dedicated homework database.
In Colab Secrets enable notebook access to OPENAI_API_KEY and SUPABASE_DB_URI
(Supabase Session pooler). Never paste credentials into cells or outputs.

## 1 · Setup and graph
The next cells embed the reviewed catalog, starter and agent so no repository checkout is needed.
The starter uses the dinner_homework schema for thread checkpoints and family memory.
No RAG, embeddings, documents, semantic search or post-conversation reflect step.""")
cell('%pip install -q graphviz "langgraph>=1,<2" "langchain-openai>=1,<2" langgraph-checkpoint-postgres "psycopg[binary,pool]"')
cell("%%writefile recipes.json\n" + read("recipes.json"))
md("### Supabase and helpers · starter.py\nEach ask supplies the family and date. Use unique threads across families.")
cell(read("starter.py"))
md("""### Agent · dinner_agent.py
The chatbot interprets intent, dates, guest scope and confirmations. Python validates actions,
writes member-specific rules and dated meals, then filters the catalog before rendering.
The Store uses (family_id, rules) and (family_id, meals).""")
cell(read("dinner_agent.py"))
cell("""graph = build_graph(Context, store, checkpointer, load_recipes())
from IPython.display import display
from graphviz import Digraph
diagram = Digraph(graph_attr={"rankdir": "LR"})
for edge in graph.get_graph().edges:
    diagram.edge(edge.source, edge.target)
display(diagram)""")
md("### Test helpers · run again after restart\nRead the printed response and Store after each call. Assertions check both.")
cell('''from uuid import uuid4

adam = "adam:allergy:nuts"
tom = "tom:dislike:mushrooms"
pasta = "2027-03-01:Tomato Pasta"
stir = "2027-03-04:Vegetable Stir-Fry"

def check_store(family, expected):
    facts = store.search((family,), limit=1000)
    assert {x.key for x in facts} == set(expected), facts
    for item in facts:
        v = item.value
        if item.namespace == (family, "meals"):
            assert item.key == v["eaten_on"] + ":" + v["dish"]
        else:
            assert item.namespace == (family, "rules")
            assert item.key == ":".join([v["member"], v["kind"], v["tag"]])
            assert v["updated_on"] == "2027-03-01"

def test_turn(number, day, text, expected, options=None):
    family = "dan" if number == 8 else "rina"
    thread = f"{family}-T{number}-{uuid4()}"
    ask(text, thread, family, date(2027, 3, day))
    show_store(family)
    check_store(family, expected)
    snapshot = graph.get_state({"configurable": {"thread_id": thread}})
    answer = snapshot.values["messages"][-1].text
    if options:
        assert answer == ", ".join(options), answer
    elif number == 7:
        assert answer.splitlines() == [key.replace(":", " — ") for key in (pasta, stir)]
    elif number == 8:
        assert answer == "I don’t know your household allergies yet."
    print(f"T{number} passed")''')
md("""## 2 · Fresh run only
**This deletes the test families' Store entries.** Skip this entire section after restart.
Use a disposable homework project. Thread checkpoints remain.""")
cell('clear_store("rina")\nclear_store("dan")')
tests = [
("Mon", 1, "We’re a family of four: me, Tom, Adam (8) and Lily (5). Adam is allergic to nuts and Tom dislikes mushrooms. What can we make in 20 minutes or less?", "adam, tom", ["Tomato Pasta (20 min)", "Vegetable Stir-Fry (20 min)", "Cheese Omelette (10 min)"]),
("Tue", 2, "We made Tomato Pasta last night. What can we make in 10 minutes or less?", "adam, tom, pasta", ["Cheese Omelette (10 min)"]),
("Wed", 3, "I’m exhausted. We ordered pizza last night. What can we make in at most 10 minutes?", "adam, tom, pasta", ["Cheese Omelette (10 min)"]),
("Thu", 4, "My sister is visiting tonight and she’s vegan. What can we make in at most 20 minutes?", "adam, tom, pasta", ["Vegetable Stir-Fry (20 min)"]),
("Fri", 5, "We made stir-fry yesterday. What can we make in at most 20 minutes?", "adam, tom, pasta, stir", ["Cheese Omelette (10 min)"]),
("Mon", 8, "The doctor says Adam is no longer allergic to nuts. What can we cook in 15 minutes or less?", "tom, pasta, stir", ["Pesto Gnocchi (15 min)", "Cheese Omelette (10 min)"]),
("Mon", 8, "What did we have for dinner last week?", "tom, pasta, stir", None),
("Mon", 8, "Do we have any allergies at home?", "", None)]
for i, (weekday, day, text, keys, options) in enumerate(tests, 1):
    if i == 6:
        md("""## STOP · Runtime > Restart session
Rerun **section 1 only**, including test helpers. **Do not call clear_store.**
Resume here to verify persistence before the next write.

## 3 · After restart""")
        cell('''check_store("rina", [adam, tom, pasta, stir])
assert not globals().get("restart_required"), "Restart session and rerun section 1 only"''')
    family = "dan" if i == 8 else "rina"
    md(f"### T{i} · {weekday}, March {day}, 2027 · {family}\n" + (
        "Expected: " + ", ".join(options) if options else
        ("March 1 pasta and March 4 stir-fry only." if i == 7 else "Unknown allergies. No Rina data.")))
    cell(f'test_turn({i}, {day}, {text!r},\n          [{keys}], {options!r})')
    if i == 5:
        cells[-1]["source"].append("\nrestart_required = True")
md("""## Submission checklist
1. Capture the Supabase dinner_homework.store table after T8, before optional deletions. Crop private details.
2. Reconcile memory-design.md with any changes. Clear all outputs and inspect code, metadata and Git diff for secrets.
3. Optional review below. To test removal after capturing evidence, ask “Forget Tom’s mushroom dislike” and inspect the Store. Deleting Store items leaves earlier thread checkpoints intact.""")
cell('ask("What do you know about us?", str(uuid4()), "rina", date(2027, 3, 8))\nshow_store("rina")')
book = dict(nbformat=4, nbformat_minor=5, cells=cells,
            metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
Path("whats_for_dinner.ipynb").write_text(json.dumps(book, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
