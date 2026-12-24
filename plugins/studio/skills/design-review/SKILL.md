---
name: design-review
description: "Check a proposed feature, mechanic or flow against this project's pillars and past decisions before building it. Use when the user suggests a feature, asks whether to add something, or before new work the product's users will notice."
argument-hint: "<the idea in a sentence or two>"
---

# Design review

Change no files during the review.

Read the idea, `CLAUDE.md`, `docs/decisions.md` and what it would touch. Restate it in one sentence; if it is too
vague to judge, ask one question and stop.

Answer PASS / CONCERN / FAIL with one line of evidence:

- **Each pillar in `CLAUDE.md`**, one line per pillar: does the idea serve it, leave it alone, or work against it?
- **Understanding:** how does a new user get it without an explanation?
- **What they notice:** what do they see, hear or feel? If the look is still open, say so.
- **Failure:** what happens when it goes wrong or is used badly? Is that fair to the user?
- **History:** does it repeat or contradict a decision?
- **Cost:** files, content, upkeep; can it still be tested automatically?

In a game also:
- **Fairness:** can the player see it coming and avoid it?
- **Difficulty:** what does it make harder, and what eases off meanwhile?
- **Modes:** does it work in every mode the game has?

Answer in the user's language:
```
## Design review: <idea>
Verdict: GO / GO WITH CHANGES / RETHINK
| Check | Result | Why |
Changes needed:
Smallest version to try:
Decision to record if accepted:
```

The user decides. Record it only after their answer.
