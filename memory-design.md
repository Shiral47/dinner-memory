# What’s for Dinner? — memory design

Designed before implementation. Updated for the March 2027 tests. The model proposes structured actions. The tools node executes them using runtime context.

**NO RAG, NO embeddings, NO documents, NO search by meaning.** Read structured records by exact family namespace and key. Page through all relevant records.

## Rina over several evenings

Rina cooks for herself, Tom, Adam (8) and Lily (5). Their names identify rule owners where needed. Ages, family size and tonight’s 10, 15 or 20 minute budget are conversation details. Dan is a neighbor with an independent family namespace. The assistant can suggest dinner but cannot order groceries.

### Implementation revision after T3

The reported Store contained the correct three records, yet a pizza order led to a clarification instead of a ten-minute recommendation. The original plan did not isolate an irrelevant order from a valid request. Python now separates standalone takeout reports before interpreting the turn and routes simple time-only questions directly to the filter. The original message stays in the checkpoint. Neither the key design nor the stored fields change.

Rina says Adam is allergic to nuts and Tom dislikes mushrooms. Adam’s allergy excludes Pad Thai and Pesto Gnocchi. Tom’s dislike excludes Mushroom Risotto and Mushroom Burgers. Both constraints should follow her into a fresh conversation. On March 3 she is exhausted and reports ordering pizza instead of making the suggested omelette. On March 4 her vegan sister visits. Ask for a time limit if needed and apply the guest restriction for this dinner only. A suggestion of Vegetable Stir-Fry leaves history empty. On March 5 she confirms making stir-fry yesterday, so March 4 becomes its dinner date.

On March 2 she confirms they ate Tomato Pasta on March 1. On March 7 it is still excluded. On March 8 it is eligible again. If she later explicitly says Adam has outgrown his nut allergy, remove that restriction while retaining the mushroom dislike and dinner history. Dan starts with his own empty memory.

## 1. Current household rules

- Namespace `(family_id, "rules")`. Deterministic key `<member>:<kind>:<tag>`, e.g. `adam:allergy:nuts`. Value has exactly `{"member":"adam","kind":"allergy","tag":"nuts","updated_on":"2027-03-01"}`.
- Use a trimmed, case-folded member name without colons, or reserved `@family` for a household-wide statement. Resolve ambiguous names before writing. Tom’s key is `tom:dislike:mushrooms`. Apply the union of all active rules. Updates change current rules directly and require no third memory type.
- Kinds are `allergy`, `dislike` and `diet`. Tags for the first two are catalog ingredient tags. Diet tags initially support `vegan` and `vegetarian`. Dates are ISO strings from context. Ask about unclear or unsupported restrictions before recommending.
- The model calls a rule tool only for an explicit ongoing household statement. Python validates member, kind and tag, derives family and date, then upserts. A repeat replaces the same value. Separate reasons can exclude the same ingredient.
- An explicit retraction deletes the exact key. For a replacement write the new key and remove the superseded one before filtering. Delete only Adam’s key when he outgrows the allergy. Another member’s nut restriction still applies. Ask if the affected member is ambiguous. Never infer removal from a meal.
- A graph node loads current rules every turn. The recipe tool reads them again after any writes so a new restriction applies immediately.

## 2. Confirmed dinner events

- Namespace `(family_id, "meals")`. Key `<YYYY-MM-DD>:<canonical recipe name>`, e.g. `2027-03-01:Tomato Pasta`. Value has exactly `{"dish":"Tomato Pasta","eaten_on":"2027-03-01"}`.
- The model calls the meal tool only for confirmed consumption of a catalog dinner at home. Treat “we made” as confirmation in these homework scenarios. Resolve “yesterday” relative to context. Ask if dish or date is ambiguous. Python checks exact catalog membership and rejects future dates. Ordering, planning, accepting a suggestion and takeout do not qualify.
- Each new date/dish pair appends an event. Repeating a confirmation overwrites the identical pair, preventing duplicates on retry. Keep older events. On explicit correction validate the replacement, write it and remove the mistaken key if different.
- The recipe tool reads history on each recommendation. Exclude a dish if **any** event has `0 <= (today - eaten_on).days < 7`. A memory review also reads history. Ordinary chat needs no history scan.

## Outside long-term memory

Fatigue expires with the evening. A visiting sister’s vegan diet applies only to that occasion. “Maybe we dislike eggs” needs confirmation. Suggestions and pizza orders provide no evidence of an eaten catalog dinner. These statements can remain in thread checkpoints. Scope temporary constraints to the dinner date and never promote them automatically.

## Rejected alternative

Random keys for each rule statement would leave an old nut restriction alongside its retraction. A filter scanning all rules could still block nuts. One stable key per member, reason and tag makes removal precise without losing an independent dislike. Never accept a family namespace from model arguments.

## Interpretation update after the live tests

A single model decision sometimes saved a meal but missed a simultaneous question. Python now composes explicit meal reports, rule changes, time limits and history questions before dispatching the tools. Unrecognized phrasing uses the structured model fallback. The parser receives no test ID. Only the catalog filter selects dishes. This leaves the two Store schemas unchanged.
