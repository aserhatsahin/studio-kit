#!/usr/bin/env python3
"""PreToolUse hook for Bash: blocks git commands that would sweep files into a commit.

It catches slips, it is not a security boundary: a command hidden in "bash -c", a script or double quotes gets through.
When in doubt it lets the command pass.

Exit code 2 blocks the call; the message on stderr goes back to Claude.
A project can name more folders that are too broad to stage whole: "broad_paths" in .claude/studio/project.json.
"""
import json
import os
import posixpath
import re
import shlex
import sys

HEREDOC = re.compile(r"(?<!<)<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n(?:.*?\n)??[ \t]*\2(?=\s|\)|$)", re.S)
QUOTED_OR_COMMENT = re.compile(r"(\"(?:\\.|[^\"\\])*\"|'[^']*'|\\.)|(?<![^\s;&|()])#[^\n]*", re.S)
SEPARATORS = ";&|()<>`\n"
BEFORE_A_COMMAND = {"if", "then", "else", "elif", "do", "while", "until", "!", "{", "$",
                    "time", "command", "builtin", "nohup"}
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
COMMIT_OPTIONS_WITH_VALUE = {"--message", "--file", "--author", "--date", "--template", "--reuse-message",
                             "--reedit-message", "--fixup", "--squash", "--cleanup", "--trailer"}


def commands(text):
    """The simple commands in a shell text, as lists of words. Heredoc bodies and comments are text, not commands."""
    text = HEREDOC.sub(r"\3\n", text.replace("\\\n", " "))
    text = QUOTED_OR_COMMENT.sub(lambda m: m[1] or "", text)
    lexer = shlex.shlex(text, posix=True, punctuation_chars=SEPARATORS)
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    result = [[]]
    for word in lexer:
        if word and set(word) <= set(SEPARATORS):
            result.append([])
        else:
            result[-1].append(word)
    return result


def git_call(words):
    """The git subcommand and its arguments, or None."""
    words = list(words)
    while words and (words[0] in BEFORE_A_COMMAND or re.match(r"\w+=", words[0])):
        words.pop(0)
    if not words or words.pop(0) != "git":
        return None
    while words and words[0].startswith("-"):
        if words.pop(0) in GIT_OPTIONS_WITH_VALUE and words:
            words.pop(0)
    return (words[0], words[1:]) if words else None


def too_broad(path, broad_paths):
    if path in ("$PWD", ":", ":/", ":(top)"):
        return True
    path = posixpath.normpath(re.sub(r"(^|/)\*+$", "", path) or ".")
    return set(path.split("/")) <= {".", ".."} or path in broad_paths


def add_problem(args, broad_paths):
    options = args[:args.index("--")] if "--" in args else args
    short = "".join(a[1:] for a in options if re.fullmatch(r"-[a-zA-Z]+", a))
    if "n" in short or "--dry-run" in options:
        return None
    broad = [a for a in options if a in ("--all", "--update") or re.fullmatch(r"-[a-zA-Z]*[Au][a-zA-Z]*", a)]
    broad += [a for a in args if not a.startswith("-") and too_broad(a, broad_paths)]
    return f"'git add {' '.join(broad)}' stages too much." if broad else None


def commit_problem(args, broad_paths):
    args = list(args)
    while args:
        arg = args.pop(0)
        if arg == "--all":
            return "'git commit -a' commits every modified file."
        if arg in COMMIT_OPTIONS_WITH_VALUE:
            args = args[1:]
        elif re.match(r"-[^-]", arg):
            # In a group of short flags, everything after one of m F C c t u S is that flag's value.
            flags, takes_value, value = re.match(r"-([^mFCctuS]*)([mFCctuS]?)(.*)", arg, re.S).groups()
            if "a" in flags:
                return "'git commit -a' commits every modified file."
            if takes_value and takes_value in "mFCct" and not value:
                args = args[1:]
        elif not arg.startswith("-") and too_broad(arg, broad_paths):
            return f"'git commit {arg}' commits everything in that folder."
    return None


def problem(command, broad_paths=()):
    try:
        calls = [git_call(words) for words in commands(command)]
    except ValueError:  # unbalanced quotes
        return None
    for sub, args in filter(None, calls):
        found = (add_problem(args, broad_paths) if sub in ("add", "stage")
                 else commit_problem(args, broad_paths) if sub == "commit" else None)
        if found:
            return found
    return None


def project_broad_paths():
    import project
    try:
        root = project.find_root(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
        return {p.rstrip("/") for p in (project.load(root) or {}).get("broad_paths", [])}
    except (OSError, ValueError):
        return set()


if __name__ == "__main__":
    try:
        command = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    except ValueError:
        sys.exit(0)
    reason = problem(command, project_broad_paths()) if "git" in command else None
    if reason:
        print(f"Blocked by the studio plugin's git guard: {reason} Stage explicit paths instead.", file=sys.stderr)
        sys.exit(2)
