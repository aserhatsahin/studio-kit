---
name: playtest-log
description: "Turn playtest feedback (the user's own test, friends' comments, screenshots, recordings) into a report in docs/playtests/ with findings, severity and the user's decisions. Use when the user shares what testers said or noticed while playing."
argument-hint: "[build] [testers]"
---

# Playtest log

1. **Collect** who, device, build and what happened. Ask one short question if device or build is missing. Quote
   testers in their own language. Don't write down surnames or contact details.
2. **Write** `docs/playtests/YYYY-MM-DD-<build>.md` from `docs/templates/playtest.md`. Findings are observations
   ("died 4 times at the first gap"), not fixes. Link any earlier decision they touch.
3. **Watch for** failures that felt unfair, input that did something other than meant, moments of smiling or stopping,
   and whether they started another run unasked.
4. **Decide:** propose an order, blockers first. The user decides; only their answers go into the Decisions table. The
   producer carries them over to `docs/decisions.md`.
