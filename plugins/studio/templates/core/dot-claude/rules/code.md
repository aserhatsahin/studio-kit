# Code rules

For new and changed code. The formatter, linter and conventions this project already uses win over this file.

## Clean code

- A name says what a thing is or does, in the project's own words. One idea has one name everywhere.
- A function does one thing. If explaining it needs an "and", or it nests more than three levels deep, split it.
- A file has one subject, and its name says which. Past about 300 lines, check whether it holds two.
- The same rule or number lives in one place. Share code when the reason is the same, not because it looks alike.
- Build what the task needs. No options, layers or helpers for a future nobody decided.
- Delete dead code, commented-out code and leftover debug output; git remembers them.
- A comment says why, not what. If it has to say what, improve the name or split the code.
- Never swallow an error. Handle it, or let it reach someone who can.

## Files and folders

- Group by subject, so what changes together sits together. No `Utils`, `Helpers` or `Misc` that collects leftovers.
- Look for the right existing folder first. A new top-level folder gets a line in `CLAUDE.md` under "Where things are".
- Follow one naming style for files and folders: the one already there.
- Tests are easy to find from the code they test. Generated files are kept apart and never edited by hand.
- Dependencies point one way: display and tools use the core, the core knows neither. No circles.

## Tidying

- Leave the code you touch tidier, but only within your package. Bigger clean-ups are a roadmap item of their own.
- A clean-up changes nothing for the user, is its own commit, and has passing tests before and after.
