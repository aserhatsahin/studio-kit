# studio-kit

A small-studio way of working for Claude Code, reusable in any project. You talk to one **producer** chat. It keeps
the roadmap, gets designs decided and starts one session per work package, each with a role. State lives in `docs/`
and git, so chats are disposable. A change goes: design, try, build, check, record.

| Plugin | For | Contains |
|---|---|---|
| `studio` | every project | `/studio:producer`, `developer`, `qa`, `design-review`, `setup`, `update`; git guard; status line at session start |
| `studio-game` | games, on top of `studio` | `/studio-game:game-designer`, `level-designer`, `vfx`, `artist`, `sound`, `vfx-check`, `playtest-log` |

## Once per computer

```bash
claude plugin marketplace add ~/Projects/studio-kit
```

## Start a new project

1. In the project's folder (run `git init` first if it is new):
   ```bash
   claude plugin install studio@studio-kit --scope project
   ```
   For a game also:
   ```bash
   claude plugin install studio-game@studio-kit --scope project
   ```
2. Open a new chat in that folder and run `/studio:setup`. It asks for the name, the kind of project and the pillars,
   and writes `CLAUDE.md`, the docs, the code rules (clean code, files and folders) and, for Unity, extra rules. Files
   that already exist are never overwritten.
3. Commit the new files, including `.claude/settings.json` and `.claude/studio/`. Role sessions work in git worktrees
   and only see what is committed.
4. Plan and work from `/studio:producer`.

The installation is stored on this computer. On another computer, copy or clone the kit there, then repeat the
marketplace command and the install commands.

## Updates

- **Skills and hooks** are read straight from this folder. Edit them here; every project has the change in its next
  chat.
- **Files in a project** (`CLAUDE.md`, rules, docs) belong to the project. When a template changes, the project's next
  chat says so, and `/studio:update` shows the difference and merges it in after a yes. The project's own edits stay.
  This works because `.claude/studio/base/` keeps the templates as the project took them; don't edit that folder.

## Where a change belongs

- Helps every project: here, in a skill or template.
- True for one project only: that project's `CLAUDE.md` (pillars, role notes), its `.claude/rules/` or its own skills
  in `.claude/skills/`.

## Working on the kit

```bash
python3 -m unittest discover tests
```

```bash
claude plugin validate .
```

Templates are in `plugins/studio/templates/`: `core`, `game` and `unity`. They may use `{{NAME}}`, `{{PITCH}}`,
`{{PILLARS}}`, `{{LANGUAGE}}`, `{{NAMESPACE}}` and `<!-- if game -->` … `<!-- end -->`. `dot-claude/` becomes
`.claude/` in the project.

Needs Claude Code, git and Python 3. `/studio-game:vfx-check` also needs ffmpeg. Starting role sessions by itself
works in the Claude desktop app; elsewhere the producer hands over the brief as text.

Parts are adapted from other projects; see [THIRD-PARTY.md](THIRD-PARTY.md).
