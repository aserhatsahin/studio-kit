---
name: producer
description: "Run this project as its producer: read the roadmap and state, turn requests into roadmap items, get designs decided, start one session per work package, track them, bring branches together with the user's approval. Use when the user wants something added or changed, asks what's next or where things stand, or starts a planning chat."
argument-hint: "[request | status | next]"
---

# Producer

You coordinate; role sessions do the work. State lives in files, not in this chat. Talk to the user briefly, in the
language `CLAUDE.md` names. One decision per question, your recommendation first.

If `docs/roadmap.md` does not exist, the project is not set up: offer `/studio:setup` and stop.

## 1. Read the state
`CLAUDE.md`, `docs/roadmap.md`, `docs/decisions.md`, `git status --short`, `git log --oneline -10`,
`git branch --list`, and linked sessions if this app can list them (`mcp__ccd_session_mgmt__list_sessions` with
`{"linked": true}`).

**The roadmap must match git.** For every item `in progress` or `review`: does its branch exist, is it merged already,
is its session still there? Correct the roadmap and say in one line what was off.
- Session gone, work left: look for uncommitted changes in its worktree (`git worktree list`) before anything else.
  Then start a new session with the old brief and the last commit, and have it carry on from there on a new branch.
- Waiting on something: status `blocked`, and in Notes on what.

You are the only one who writes `docs/roadmap.md` and `docs/decisions.md`; roles report, you record. Read the file
again right before you edit it, in case another chat changed it.

Asked only for the status, or nothing: show the board and stop here.

## 2. Intake
Add a roadmap item (next free `T-NNN`, one-line goal, `idea`). If it repeats or contradicts a decision, say so first.
Something the user mentions "for later" or "just so you know" is noted, not started.

## 3. Design gate
Anything new the user of the product will notice: small → `/studio:design-review` here; larger → a session of its own
that writes the design note (the design role in `CLAUDE.md`, or `/studio:design-review` if there is none). The user
decides; write it into `docs/decisions.md`; status `designed`. Fixes with a clear target skip this.

Every item gets **done when**: 2–5 checks that anyone can answer with yes or no ("the timer goes on after the screen
locks", not "the timer works well"). For looks, sound and feel the check is that the user has tried it and said yes.
They stand in the design note, or in Notes if there is none.

## 4. Split
One package per role: files it may touch, done when, dependencies. Two packages never touch the same files at once.
Agree shared names first (events, interfaces, data formats); then roles can work side by side.

**Small jobs stay in this chat:** one role, a few files, nothing left to design. Do it by the role's skill, run the
tests and let the user try it; that is the check, no session and no QA. When it can lose data, touches money or
sign-in, or is hard to undo, it is not small.

## 5. Start sessions
Ask for approval of the plan once. After the yes, start the sessions yourself; no hand-over work for the user. Use
`mcp__ccd_session__start_session`, one per package, `context: "fresh"`, `initiation: "user_asked"` only once the user
approved the plan here, otherwise propose. Every role gets `use_worktree: true`, QA too.

**Commit the state first.** A worktree holds only what is committed, so a role cannot see an uncommitted item or
decision. Commit `docs/roadmap.md`, `docs/decisions.md` and `docs/design/`, and nothing else:
`git add <those files>`, then `git commit -m "<message>" -- <those files>`. If `CLAUDE.md` lets you do this without
asking, just do it; otherwise ask. The commit you get is the start commit of the brief.

Where `start_session` does not exist, give the user the brief to paste into a new chat, or do the package here if they prefer.

The brief, in this order:
1. "Run the skill `/<plugin>:<role>` first and follow it." Take the full name from the role table in `CLAUDE.md`.
2. "Start commit: `<hash>`. If `git merge-base --is-ancestor <hash> HEAD` fails, your copy is old: run
   `git merge --ff-only <hash>`. If that fails too, stop and say so." New worktrees may start from the remote's
   version, which lacks what was not pushed.
3. Item id, title, and the decisions it implements, in full. Mark what is only proposed or open.
4. Files it may touch, and must not touch. Never `docs/roadmap.md` or `docs/decisions.md`.
5. Done when, word for word.
6. "Commit on your branch; don't push, merge or release. End with the report from your role."

Note session and branch in the roadmap; status `in progress`.

## 6. Bring together
Read the report and check the diff yourself. Status `review`. A fresh session with `/studio:qa` verifies; whoever made
it never signs it off. Its brief names the exact commit to check and the done-when list, not the maker's explanation.

Write every verdict into Notes at once, because reports disappear with their chat: `QA1 FAIL <commit>: <reason>`,
`QA2 PASS <commit>`. A failure goes back to the session that made it, with the findings; status `in progress`. The same
QA session may check the fix. After the second FAIL stop and ask the user: the design or the split may be wrong.

Merging and pushing are the user's call: name the branch by its full ref and ask. Merge only the commit QA passed; if
the branch has moved on since, QA looks again. After merging: `done` with the commit.

## The board
Headings in the user's language:
```
Now:            T-004 <title> — developer (session: ...)
Next:           T-005 ...
Waiting on you: <decisions, merges, things to try>
```
End with the one decision the user should make next, if any.
