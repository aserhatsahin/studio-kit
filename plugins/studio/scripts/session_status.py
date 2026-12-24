#!/usr/bin/env python3
"""SessionStart hook: a short status, so every chat starts knowing where the project is."""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import project

root = project.find_root(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())


def git(*args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


try:
    config = project.load(root)
except ValueError as error:
    print(f"Studio: {error}")
    sys.exit(0)
if config is None:
    print("The studio plugin is on, but this project is not set up yet. Run /studio:setup.")
    sys.exit(0)

changed = len(git("status", "--porcelain").splitlines())
print(f"{config['values']['NAME']}: branch {git('symbolic-ref', '--short', 'HEAD') or '?'}, {changed} uncommitted "
      f"paths, last commit: {git('log', '-1', '--format=%h %s') or 'none yet'}.")
print("Work list: docs/roadmap.md. Decided, proposed and open points: docs/decisions.md. "
      "Planning chats start with /studio:producer.")
waiting = [name for name, state in project.states(root, config) if state in project.NEEDS_UPDATE]
if waiting:
    print(f"The studio templates changed since this project took them ({', '.join(waiting)}). "
          "Mention once that /studio:update shows the differences.")
