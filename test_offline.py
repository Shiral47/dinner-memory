"""Exercise notebook tests with real LangGraph and scripted intent, without credentials."""
import ast
from unittest.mock import Mock
import nbformat
from langgraph.store.memory import InMemoryStore
from langgraph.checkpoint.memory import InMemorySaver
from dinner_agent import Plan, build_graph, eligible, load_recipes


def test_notebook():
    book = nbformat.read("whats_for_dinner.ipynb", as_version=4)
    nbformat.validate(book)
    store, saver = InMemoryStore(), InMemorySaver()
    scope = dict(store=store)
    model = Mock()
    adam = dict(action="save", member="Adam", kind="allergy", tag="nuts")
    tom = dict(action="save", member="Tom", kind="dislike", tag="mushrooms")

    def intent(minutes=None, rules=(), dish=None, tonight=(), request="recommend"):
        meals = [dict(action="ate", dish=dish, when="yesterday")] if dish else []
        return Plan(request=request, max_minutes=minutes, rules=list(rules),
                    meals=meals, tonight=list(tonight))

    model.invoke.side_effect = [
        intent(20, [adam, tom]), intent(10, dish="Tomato Pasta"), intent(10),
        intent(20, tonight=["vegan"]), intent(20, dish="stir-fry"),
        intent(15, [dict(adam, action="remove")]), intent(request="last_week"),
        intent(request="allergies"), intent(request="memory")]
    for cell in book.cells:
        if cell.cell_type != "code":
            continue
        src = cell.source
        assert not cell.outputs
        if src.startswith("%"):
            continue
        tree = ast.parse(src)
        if src.startswith("# %pip"):
            tree.body = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))
                         or getattr(n, "module", "") in ("datetime", "dataclasses", "langchain_core.messages")]
            exec(compile(tree, "starter.py", "exec"), scope)
        elif src.startswith(("graph =", "check_store(")):
            scope["graph"] = build_graph(scope["Context"], store, saver, load_recipes(), model)
            if src.startswith("check_store"):
                scope.pop("restart_required", None)
                exec(src, scope)
        elif not src.startswith('"""Structured'):
            exec(src, scope)
    assert model.invoke.call_count == 9
    for day in (7, 8):
        rows = eligible(load_recipes(), [], store_meals(store), scope["date"](2027, 3, day), 20, [])
        assert ("Tomato Pasta" in {r["name"] for r in rows}) == (day == 8)


def store_meals(store):
    return [item.value for item in store.search(("rina", "meals"))]


if __name__ == "__main__":
    test_notebook()
