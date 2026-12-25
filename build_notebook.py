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
**Run all cells to open the chat. Nothing is sent or cleared automatically.** Use a dedicated homework database.
In Colab Secrets enable notebook access to OPENAI_API_KEY and SUPABASE_DB_URI
(Supabase Session pooler). Never paste credentials into cells or outputs.

## 1 · Setup and graph
The next cells embed the reviewed catalog, starter and agent so no repository checkout is needed.
The starter uses the dinner_homework schema for thread checkpoints and family memory.
No RAG, embeddings, documents, semantic search or post-conversation reflect step.""")
cell('%pip install -q ipywidgets graphviz "langgraph>=1,<2" "langchain-openai>=1,<2" langgraph-checkpoint-postgres "psycopg[binary,pool]"')
cell("%%writefile recipes.json\n" + read("recipes.json"))
md("### Supabase and helpers · starter.py\nEach ask supplies the family and date. Use unique threads across families.")
cell(read("starter.py"))
md("""### Agent · dinner_agent.py
Python parses explicit dinner requests and facts. Unrecognized phrasing goes to the model for structured interpretation. Python validates actions,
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
md("""## 2 · Dinner chat
Pick **Rina** or **Dan**, set the date and type a message. Click **Send**.
Follow-ups stay in this conversation. Switching person or date, or clicking **New chat**, starts a fresh thread and clears the display. Saved memory stays in Supabase.

Optional: pick T1–T8 from **Free chat** to load the character, date and editable message.
Nothing is sent until you click Send. Each reply includes the current family's Store below it.""")
cell(read("chat_ui.py"))
examples = [('rina', 1, "Hi! We're four: me, my husband Tom, Adam (8) and Lily (5). Adam is allergic to nuts, and Tom can't stand mushrooms. What can I make tonight in 20 minutes or less?"), ('rina', 2, 'We made the tomato pasta last night. I only have 10 minutes today, what can I make?'), ('rina', 3, "I'm exhausted. In the end we ordered pizza last night. 10 minutes again, any idea?"), ('rina', 4, "My sister is coming for dinner tonight, and she's vegan. What can I make in 20 minutes?"), ('rina', 5, 'We made the stir-fry yesterday and everyone loved it! What about tonight, up to 20 minutes?'), ('rina', 8, 'Great news: the doctor says Adam is no longer allergic to nuts! What can I make in 15 minutes?'), ('rina', 8, 'What did we have for dinner last week?'), ('dan', 8, 'Do we have any allergies at home?')]
cell("examples = " + repr(examples) + "\nchat = dinner_chat(ask, show_store, examples)")
md("""## Manual homework guide
For a fresh test run only, use a separate cell to run `clear_store("rina")` and `clear_store("dan")` once in the test database. Skip cleanup to keep existing memories.
Choose each example in order, press Send and capture the answer and memory **before switching**.
After T5 use **Runtime > Restart session**, rerun the notebook without any cleanup cell and choose Show memory before T6.
After T8 capture the Supabase store screenshot. Save the executed Colab link and reflection in README.md.
For the bonus, choose Rina and ask “What do you know about us?” Try “Forget Tom’s mushroom dislike” only after capturing the evidence.""")
book = dict(nbformat=4, nbformat_minor=5, cells=cells,
            metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
Path("whats_for_dinner.ipynb").write_text(json.dumps(book, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
