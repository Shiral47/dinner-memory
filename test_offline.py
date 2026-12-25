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
        intent(20, [adam, tom]), intent(dish="the tomato pasta", request="ack"),
        intent(dish="the tomato pasta", request="ack"),
        intent(20, tonight=["vegan"]), intent(20, dish="the stir-fry"),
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
        elif src.startswith("graph ="):
            scope["graph"] = build_graph(scope["Context"], store, saver, load_recipes(), model)
        elif src.startswith(('"""Colab dinner chat', "examples =")):
            exec(src, scope)
    _, person, day, selector, status, transcript, message, buttons, memory = scope["chat"].children
    send, new, show = buttons.children
    expected = ["Tomato Pasta", "Cheese Omelette", "Cheese Omelette", "Vegetable Stir-Fry",
                "Cheese Omelette", "Pesto Gnocchi", "2027-03-04", "don’t know"]
    threads = set()
    for i, answer in enumerate(expected, 1):
        selector.value = i
        assert message.value and not transcript.value and not memory.value
        assert person.value == ("dan" if i == 8 else "rina")
        send.click()
        assert answer in transcript.value, (status.value, transcript.value)
        assert len(store.search((person.value,))) == [2,3,3,3,4,3,3,0][i-1]
        if i == 2:
            new.click()
            message.value = "“We made the tomato pasta last night. I only have 10 minutes today, what can I make"
            send.click()
            assert transcript.value.endswith("Cheese Omelette (10 min)</div>")
            assert store_meals(store) == [{"dish": "Tomato Pasta", "eaten_on": "2027-03-01"}]
            print("T2 incomplete quote and update-only plan passed")
        if i == 3:
            before = {r.key: r.value for r in store.search(("rina",))}
            original = "“I'm exhausted. In the end we ordered pizza last night. 10 minutes again, any idea?”"
            for pasted in (original, original.replace("ordered pizza", "ordered\npizza").replace("any idea", "any\nidea")):
                new.click()
                for _ in range(2):
                    message.value = pasted
                    send.click()
                    assert transcript.value.endswith("Cheese Omelette (10 min)</div>"), status.value
                    assert {r.key: r.value for r in store.search(("rina",))} == before
            print("Quoted T3 and same-thread retries passed")
        threads.add(status.value.split()[-1])
        print(f"T{i} passed")
        if i == 5:
            scope["graph"] = build_graph(scope["Context"], store, saver, load_recipes(), model)
    assert len(threads) == 8 and "adam" not in memory.value
    person.value = "rina"
    assert not transcript.value
    message.value = "What do you know about us?"
    send.click()
    assert "Tomato Pasta" in transcript.value
    thread = status.value.split()[-1]
    model.invoke.side_effect = [intent(rules=[dict(tom, action="remove")], request="ack")]
    message.value = "Forget Tom's mushroom dislike"
    send.click()
    assert thread in status.value and len(store.search(("rina",))) == 2
    new.click()
    assert not transcript.value
    message.value = "I’m exhausted. We ordered pizza last night. What can we make in at most 10 minutes?"
    send.click()
    assert "Cheese Omelette" in transcript.value
    day.value = scope["date"](2027, 3, 7)
    assert not transcript.value
    for day in (7, 8):
        rows = eligible(load_recipes(), [], store_meals(store), scope["date"](2027, 3, day), 20, [])
        assert ("Tomato Pasta" in {r["name"] for r in rows}) == (day == 8)


def store_meals(store):
    return [item.value for item in store.search(("rina", "meals"))]


if __name__ == "__main__":
    test_notebook()
