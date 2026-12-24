---
name: update
description: "Bring changes of the studio templates (CLAUDE.md, rules, docs) into a project that was set up with the kit, without losing the project's own edits. Also adds the game or Unity part later. Use when the session start says the templates changed, or when the user wants to update the pipeline."
---

# Update a project from the kit

This is only about the files the kit wrote into the project. Skills and hooks come with the plugin: from a local folder
they are always current, from GitHub the user refreshes them (see the kit's README).
Kit script: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/project.py"`. Run it from the project's root folder.

1. `project.py status`. Only `kit changed`, `kit changed, edited here`, `new in kit` and `removed from kit` need
   anything.
2. `project.py diff <file>` for each. Tell the user in plain words what would change and whether it fits this project.
   A project may stay different on purpose.
3. After their yes: `project.py apply <file>...`. Their own edits stay; only the kit's change is merged in.
4. `CLASH` means both sides changed the same lines and nothing was written. Merge by hand, show the result, then
   `project.py accept <file>`.
5. A change they don't want: `project.py accept <file>`, so it is not offered again.
   `removed from kit`: the file stays and belongs to the project now; `accept` it. If the kit has the same content under
   a new name, move the project's file there instead, so its edits come along, and `accept` both names.
6. Show the diff and ask before committing. Stage by name, with `.claude/studio/`.

To add a part later, or change the name, pitch, pillars or language: `project.py set --add-profile game|unity`,
`--name`, `--pitch`, `--pillars <file>`, `--language`. Then continue from step 1.

An improvement that would help every project belongs in the kit, not here: offer to make it in the kit's own folder.
