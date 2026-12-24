# {{NAME}}

{{PITCH}}

**State:** just set up. Nothing is built yet.

## Pillars (every change is judged against these)

{{PILLARS}}

Before proposing a feature or a change of direction, read [docs/decisions.md](docs/decisions.md). It separates what
the user **decided** from what is only **proposed** or **open**. Never treat a proposal as a decision, and never push
the user to close an open point they have set aside.

## Where things are

| What | Where |
|---|---|
| Work list | `docs/roadmap.md` |
| Decisions, open points | `docs/decisions.md` |
| Links, tools, sources, licences | `docs/references.md` |
| Design notes | `docs/design/` |
| Clean code, files and folders | `.claude/rules/code.md` |
<!-- if game -->
| Look and feel | `docs/style-guide.md` |
| Playtests | `docs/playtests/` |
<!-- end -->

## How we work

The user talks to one **producer** chat (`/studio:producer`). It keeps the roadmap, gets designs decided and starts
one session per work package, each with a role. A role is a skill; the session runs it first.

| Role | Does | Active from |
|---|---|---|
| `/studio:developer` | code, performance, builds | now |
| `/studio:qa` | pass/fail with evidence | now |
<!-- if game -->
| `/studio-game:game-designer` | rules, scoring, obstacles, progression | now |
| `/studio-game:vfx` | effects, shaders | now |
| `/studio-game:level-designer` | content recipes, rhythm, difficulty order | when content grows |
| `/studio-game:artist` | pictures, palettes, UI art | when content grows |
| `/studio-game:sound` | sounds, music, haptics | when content grows |

Until a later role is active, the game designer and the developer cover it with simple placeholders.
<!-- end -->

Small jobs stay in the producer chat: every new session costs usage. Chats are disposable. State lives in `docs/` and
git, so a new producer chat continues where the last one stopped.

### Role notes for this project

What a role must know here and cannot find in its skill. Add lines as they come up, for example the test command.

- **developer:** —
- **qa:** —

## How a change is done

1. **Design.** Anything new the user will notice: `/studio:design-review` first. The user decides.
2. **Try.** If it is uncertain whether it works or feels right, try the smallest version before building it properly.
3. **Build.** One package per session, on its own branch.
4. **Check.** QA verifies with evidence, and the user tries it where it will really be used. For a small job done in
   the producer chat, the tests and the user's own try are enough.
5. **Record.** The producer writes decisions, QA verdicts and the state of the work into `docs/`. Nobody else edits
   `docs/roadmap.md` or `docs/decisions.md`.

Done means: its done-when checks are answered yes, it builds, its tests pass, its code follows `.claude/rules/`, it was
checked where it will really be used or that is stated as missing, and the decision is written down.

## Git

- Stage explicit paths. `git add -A`, `git add .` and `git commit -a` are blocked by a hook.
- Commit, merge, push and release only when the user asks. Role sessions commit on their own branch only.
- One exception: the producer commits `docs/roadmap.md`, `docs/decisions.md` and `docs/design/` without asking, only
  those files. Role sessions see nothing that is not committed.
- Commit messages: one plain sentence saying what changed for the user of the product.
<!-- if unity -->
- Unity `.meta` files are committed together with the file they belong to. Staging `Assets` whole is blocked too.
<!-- end -->

## Testing on this computer

Test runs are muted and in the background. Ask before anything that makes sound or takes focus.

## Language

Talk to the user in casual, plain {{LANGUAGE}}. Code, comments, docs and commit messages are in English.
