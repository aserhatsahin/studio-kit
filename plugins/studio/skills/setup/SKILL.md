---
name: setup
description: "Set up a project to work the studio way: CLAUDE.md, roadmap, decision log, code rules and, for games, style guide, playtest log and Unity rules. Use when a project has the studio plugin but no .claude/studio/project.json, or when the user wants to start a new project with this pipeline."
argument-hint: "[project name]"
---

# Set up a project

Kit script: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/project.py"`. Run it from the project's root folder.

1. **Look first.** What is in the folder? Is it a git repository? Is there a `CLAUDE.md`, a `docs/` or a
   `.claude/studio/project.json` already? If the last one exists, use `/studio:update` instead; that also finishes
   a setup that was interrupted. If it is not a git
   repository, ask whether to run `git init`: worktrees and the whole flow need it.
2. **Ask,** in the user's language, only what the folder and the chat don't answer:
   - the name, and one or two sentences on what it is and for whom;
   - the kind: a Unity game (`--profile unity`), another game (`--profile game`), or neither;
   - the pillars: 3–6 rules every change is judged against. Help the user find them: what must never get worse? What
     would make it a different product? Suggest a draft from their own words; they decide.
   - the language they want to talk in.
3. **Show** the summary and the pillars. After their yes, write the pillars as a numbered markdown list, each with a
   bold short name and one sentence, into a temporary file outside the project and run:
   ```
   project.py init --name "<name>" --pitch "<pitch>" --pillars <file> --language <language> [--profile game|unity]
   ```
4. **Files marked `kept`** were already there and are untouched. Read `project.py diff <file>`, propose what to add to
   the project's own version, and after the user's yes add it by hand and run `project.py accept <file>`.
5. **Say it once:** the producer will commit the roadmap, decisions and design notes without asking, because role
   sessions only see what is committed. If the user doesn't want that, change that line under "Git" in `CLAUDE.md`.
6. **Games:** if skills starting with `/studio-game:` are not available, tell the user to install that plugin too:
   `claude plugin install studio-game@studio-kit --scope project`.
7. **Finish.** Fill in what is already known: the state line and role notes in `CLAUDE.md` (build and test commands).
   If there is code already, add its main folders to "Where things are" and make the rules match a layout that works;
   don't move the project's files.
   Don't write decisions the user did not make. List the new files and ask before committing; stage them by name,
   with `.claude/settings.json` and `.claude/studio/`. The next step is `/studio:producer`.
