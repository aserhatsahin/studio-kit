# studio-kit

**Run a project with Claude Code the way a small studio would.** You talk to one producer chat. It keeps the roadmap,
brings you the decisions, and starts a session for each piece of work, each with its own role. What was decided and
what is done live in files and git, so you can close any chat and carry on in the next one.

![How a change travels: you talk to the producer; a change goes through design, try, build, check and record, with a decision of yours at every step; a failed check goes back to build; decisions and state are kept in files that every chat reads first.](docs/pipeline.svg)

## Why work this way

- **You decide, once.** Decisions are written down. What is only proposed or still open is never treated as decided.
- **Nobody signs off their own work.** A fresh QA session checks every package and has to show evidence.
- **Sessions don't get in each other's way.** Each works on its own branch, on its own files.
- **The code stays tidy.** Clean code and folder rules come with every project; developer and QA both work by them.
- **Nothing leaves without you.** Merging, pushing and releasing wait for your word.

## What is in it

### `studio`, for every project

| Skill | What it does |
|---|---|
| `/studio:setup` | asks a few questions about the project and writes its starting files |
| `/studio:producer` | keeps the roadmap, splits the work, starts and tracks the sessions |
| `/studio:design-review` | weighs an idea against the project's pillars and past decisions |
| `/studio:developer` | builds one designed package on its own branch, tests it and tidies it |
| `/studio:qa` | gives a pass or fail with evidence, and fixes nothing |
| `/studio:update` | brings in newer templates and keeps the project's own edits |

Two hooks come with it. One stops git commands that sweep up every file, such as `git add .`. The other tells each new
chat where the project stands.

### `studio-game`, on top of it for games

| Skill | What it does |
|---|---|
| `/studio-game:game-designer` | rules, scoring, difficulty and progression |
| `/studio-game:level-designer` | levels, rhythm and the order of difficulty |
| `/studio-game:vfx` | effects and shaders that tell the player what just happened |
| `/studio-game:artist` | pictures, palettes, icons and UI art |
| `/studio-game:sound` | sounds, music and haptics |
| `/studio-game:vfx-check` | scores an effect frame by frame, by someone who did not make it |
| `/studio-game:playtest-log` | turns testers' comments into findings and decisions |

## Get started

You need [Claude Code](https://claude.com/claude-code), git and Python 3.

**1. Add the kit,** once per computer:

```bash
claude plugin marketplace add aserhatsahin/studio-kit
```

**2. Install it in your project's folder.** Run `git init` first if the project is new.

```bash
claude plugin install studio@studio-kit --scope project
```

For a game, also:

```bash
claude plugin install studio-game@studio-kit --scope project
```

**3. Open a new chat in that folder** and run `/studio:setup`. It asks for the name, the kind of project, the language
you want to talk in and the pillars: the few rules every change is judged against. Files you already have are never
overwritten.

**4. Commit the new files,** including `.claude/settings.json` and `.claude/studio/`. Role sessions work in git
worktrees and only see what is committed.

**5. Run `/studio:producer`** and say what you want to make.

The producer can start sessions by itself in the Claude desktop app. Elsewhere it gives you the brief to paste into a
new chat. `/studio-game:vfx-check` also needs ffmpeg.

## What a project gets

```
CLAUDE.md                    what the project is, its pillars, how work is done
docs/roadmap.md              the one list of work
docs/decisions.md            decided, proposed and open
docs/design/                 one note per larger item
docs/references.md           links, sources, licences
.claude/rules/code.md        clean code, files and folders
.claude/studio/              the kit's own notes, used for updates

docs/style-guide.md          games: look and feel
docs/playtests/              games: one report per playtest
.claude/rules/unity-*.md     Unity: C#, folder and effect rules
```

These files belong to the project. Change them as you like.

## Updates

Skills and hooks come with the plugin. Refresh the kit, then the plugin in your project:

```bash
claude plugin marketplace update studio-kit
```

```bash
claude plugin update studio@studio-kit --scope project
```

When a template has changed, the next chat in the project says so. `/studio:update` shows the difference and merges it
in after your yes. If you and the kit changed the same lines, nothing is written until you have settled it.

`.claude/studio/base/` keeps the templates as your project took them, which is what makes this merge possible. Don't
edit that folder.

## Change the kit

To work on your own copy, clone the repository and add the folder instead. Skills and hooks are then read straight from
it, so an edit is there in the next chat.

```bash
claude plugin marketplace add ./studio-kit
```

| The change | Where it goes |
|---|---|
| helps every project | here: a skill in `plugins/*/skills/` or a template in `plugins/studio/templates/` |
| is true for one project | that project's `CLAUDE.md`, `.claude/rules/` or `.claude/skills/` |

Templates come in three parts: `core`, `game` and `unity`. They may use `{{NAME}}`, `{{PITCH}}`, `{{PILLARS}}`,
`{{LANGUAGE}}`, `{{NAMESPACE}}` and `<!-- if game -->` … `<!-- end -->`. `dot-claude/` becomes `.claude/` in the
project.

Before you commit:

```bash
python3 -m unittest discover tests
```

```bash
claude plugin validate .
```

## License

[MIT](LICENSE). Some roles and checks are adapted from other MIT projects; their notices are in
[THIRD-PARTY.md](THIRD-PARTY.md).
