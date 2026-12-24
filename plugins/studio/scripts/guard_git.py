#!/usr/bin/env python3
"""PreToolUse hook for Bash: blocks git commands that would sweep files into a commit.

Exit code 2 blocks the call; the message on stderr goes back to Claude.
A project can name more folders that are too broad to stage whole: "broad_paths" in .claude/studio/project.json.
"""
import json
import os
import re
import shlex
import sys

BROAD_ADD = {"-A", "--all", ".", "*", ":/", "-u", "--update"}


def split_commands(text):
    """Split on ; & | and newlines, but not inside quotes, so a commit message is never read as a command."""
    parts, current, quote, i = [], "", None, 0
    while i < len(text):
        c = text[i]
        if c == "\\" and quote != "'" and i + 1 < len(text):
            current += text[i:i + 2]
            i += 2
            continue
        if quote:
            quote = None if c == quote else quote
        elif c in "'\"":
            quote = c
        elif c in ";&|\n":
            parts.append(current)
            current, i = "", i + 1
            continue
        current += c
        i += 1
    return parts + [current]


def broad_paths():
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    try:
        with open(os.path.join(root, ".claude/studio/project.json"), encoding="utf-8") as f:
            return {p.rstrip("/") for p in json.load(f).get("broad_paths", [])}
    except Exception:
        return set()


def problem(command):
    for part in split_commands(command):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        if len(words) < 2 or words[0] != "git":
            continue
        i = 1  # skip global options such as "git -C path add"
        while i < len(words) and words[i].startswith("-"):
            i += 2 if words[i] in ("-C", "-c") else 1
        if i >= len(words):
            continue
        sub, args = words[i], words[i + 1:]
        if sub == "add":
            too_broad = BROAD_ADD | broad_paths()
            broad = [a for a in args if a in too_broad or (a.rstrip("/") or a) in too_broad]
            if broad:
                return f"'git add {' '.join(broad)}' stages too much."
        elif sub == "commit":
            # In a group of short flags, everything after one of m F C c t u S is that flag's value.
            if any(a == "--all" or re.match(r"-[^-mFCctuS]*a", a) for a in args):
                return "'git commit -a' commits every modified file."
    return None


if __name__ == "__main__":
    try:
        command = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    except Exception:
        sys.exit(0)
    reason = problem(command)
    if reason:
        print(f"Blocked by the studio plugin's git guard: {reason} Stage explicit paths instead.", file=sys.stderr)
        sys.exit(2)
