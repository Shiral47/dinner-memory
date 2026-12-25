"""Colab dinner chat. Each panel owns its active thread."""
from contextlib import redirect_stdout
from datetime import date
from html import escape
from io import StringIO
from uuid import uuid4

import ipywidgets as w
from IPython.display import display


def dinner_chat(ask, show_store, examples):
    person = w.ToggleButtons(options=[("Rina", "rina"), ("Dan", "dan")])
    day = w.DatePicker(description="Dinner date", value=date(2027, 3, 1),
                       min=date(2027, 1, 1), max=date(2027, 12, 31))
    example = w.Dropdown(options=[("Free chat", 0)] + [
        (f"T{i} · {family.title()} · March {d}", i)
        for i, (family, d, _) in enumerate(examples, 1)])
    new = w.Button(description="New chat", icon="plus")
    send = w.Button(description="Send", icon="paper-plane", button_style="success")
    inspect = w.Button(description="Show memory", icon="database")
    message = w.Textarea(placeholder="Ask about tonight’s dinner…", rows=3,
                         layout=w.Layout(width="100%"))
    transcript = w.HTML()
    memory = w.HTML()
    status = w.HTML()
    controls = [person, day, example, new, send, inspect, message]
    thread = None

    def reset(*_):
        nonlocal thread
        thread = f"{person.value}-{uuid4()}"
        message.value = memory.value = transcript.value = ""
        status.value = f"<b>{person.label}</b> · {day.value} · New conversation"
        example.value = 0

    def choose(change):
        index = change["new"]
        if index:
            family, number, prompt = examples[index - 1]
            person.value = family
            day.value = date(2027, 3, number)
            reset()
            message.value = prompt
            status.value = f"<b>T{index} · {person.label}</b> · {day.value} · Edit or send"

    def show(*_):
        output = StringIO()
        try:
            with redirect_stdout(output):
                show_store(person.value)
            facts = output.getvalue().strip() or "No saved items."
            memory.value = (f"<b>{person.label} · Saved memory</b>"
                            f"<pre style='white-space:pre-wrap'>{escape(facts)}</pre>")
        except Exception:
            memory.value = "Memory unavailable. Check the Supabase connection."

    def submit(*_):
        text = message.value.strip()
        if not text or not day.value or day.value.year != 2027:
            status.value = "Enter a message and choose a date in 2027."
            return
        for control in controls:
            control.disabled = True
        status.value = "Checking dinner options…"
        try:
            output = StringIO()
            with redirect_stdout(output):
                ask(text, thread, person.value, day.value)
            prefix = f"[{person.value}, {day.value}] {text}\n  -> "
            answer = output.getvalue().removeprefix(prefix).strip()
            for name, body, color in [(person.label, text, "#e6f1ff"),
                                      ("Dinner helper", answer, "#e4f6ed")]:
                transcript.value += (
                    f"<div style='padding:12px;margin:6px 0;border-radius:12px;"
                    f"white-space:pre-wrap;color:#162b36;background:{color}'>"
                    f"<b>{name}</b><br>{escape(body)}</div>")
            status.value = f"{person.label} · {day.value} · {thread}"
            message.value = ""
            show()
        except Exception:
            status.value = "Could not send. Check Colab Secrets and rerun setup."
        finally:
            for control in controls:
                control.disabled = False

    reset()
    person.observe(reset, names="value")
    day.observe(reset, names="value")
    example.observe(choose, names="value")
    send.on_click(submit)
    new.on_click(reset)
    inspect.on_click(show)
    panel = w.VBox([w.HTML("<h2>What’s for Dinner?</h2>"), person, day, example,
                    status, transcript, message, w.HBox([send, new, inspect]), memory],
                   layout=w.Layout(width="100%", max_width="760px"))
    display(panel)
    return panel
