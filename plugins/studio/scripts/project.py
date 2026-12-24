#!/usr/bin/env python3
"""Puts the studio templates into a project, and later brings template changes over without losing the project's own.

  project.py init --name N --pitch P --pillars FILE [--language L] [--profile game] [--profile unity]
  project.py status                 what is up to date, changed in the kit, or missing
  project.py diff FILE              what the kit changed in this file since the project took it
  project.py apply FILE...          bring the kit's change in; refuses when it clashes with the project's own edits
  project.py accept FILE...         "merged by hand" or "not wanted": stop reporting the current kit change
  project.py set [--language L] [--add-profile P] [--name N] [--pitch P] [--pillars FILE]

Run it inside the project, or pass --project DIR first. The project's answers are in .claude/studio/project.json.
.claude/studio/base/ holds the templates as the project took them; that is what makes a three-way merge possible.
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
PROFILES = ("game", "unity")  # unity implies game
CONFIG = ".claude/studio/project.json"
BASE = ".claude/studio/base"
IGNORE = ["/work/", ".claude/worktrees/", ".claude/settings.local.json"]
NEEDS_UPDATE = ("kit changed", "kit changed, edited here", "new in kit")


def load(root):
    path = root / CONFIG
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def save(root, config):
    path = root / CONFIG
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def render(text, config):
    def block(match):
        return match[2] if match[1] in config["profiles"] else ""

    text = re.sub(r"<!-- if (\w+) -->\n(.*?)<!-- end -->\n", block, text, flags=re.S)
    return re.sub(r"\{\{([A-Z]+)\}\}", lambda m: config["values"].get(m[1], m[0]), text)


def templates(config):
    """Relative path -> rendered text, for the profiles this project uses."""
    result = {}
    for part in ["core", *config["profiles"]]:
        folder = TEMPLATES / part
        for path in sorted(p for p in folder.rglob("*") if p.is_file() and p.name != ".DS_Store"):
            name = path.relative_to(folder).as_posix().replace("dot-claude/", ".claude/")
            result[name] = render(path.read_text(encoding="utf-8"), config)
    return result


def base_path(root, name):
    # ".txt" keeps Claude Code from loading a stored CLAUDE.md as instructions.
    return root / BASE / (name.replace(".claude/", "dot-claude/") + ".txt")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def read(path):
    return path.read_text(encoding="utf-8") if path.exists() else None


def state(root, name, new):
    here, base = read(root / name), read(base_path(root, name))
    if base is None:
        return "new in kit" if here is None else "own file, not from the kit"
    if new == base:
        return "deleted here" if here is None else ("up to date" if here == base else "edited here")
    if here is None:
        return "deleted here"
    return "kit changed" if here == base else "kit changed, edited here"


def states(root, config):
    return [(name, state(root, name, new)) for name, new in templates(config).items()]


def merge(here, base, new):
    with tempfile.TemporaryDirectory() as tmp:
        files = [Path(tmp) / n for n in ("here", "base", "new")]
        for path, text in zip(files, (here, base, new)):
            path.write_text(text, encoding="utf-8")
        r = subprocess.run(["git", "merge-file", "-p", *map(str, files)], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def with_unity(profiles):
    return [p for p in PROFILES if p in profiles or (p == "game" and "unity" in profiles)]


def cmd_init(root, args):
    if load(root):
        sys.exit("Already set up. Use status, apply or set.")
    config = {
        "profiles": with_unity(args.profile),
        "values": {
            "NAME": args.name,
            "PITCH": args.pitch,
            "LANGUAGE": args.language,
            "PILLARS": Path(args.pillars).read_text(encoding="utf-8").strip(),
            "NAMESPACE": re.sub(r"\W", "", args.name.title(), flags=re.A) or "Game",
        },
        "broad_paths": ["Assets"] if "unity" in args.profile else [],
    }
    for name, text in templates(config).items():
        if (root / name).exists():
            print(f"kept      {name} (already there; merge by hand, then accept)")
            continue
        write(root / name, text)
        write(base_path(root, name), text)
        print(f"created   {name}")
    save(root, config)
    ignore = read(root / ".gitignore") or ""
    missing = [line for line in IGNORE if line not in ignore.splitlines()]
    if missing:
        write(root / ".gitignore", ignore + ("\n" if ignore and not ignore.endswith("\n") else "")
              + "\n".join(missing) + "\n")
        print(f"added to  .gitignore: {', '.join(missing)}")


def cmd_status(root, config, args):
    for name, what in states(root, config):
        print(f"{what:28}{name}")


def cmd_diff(root, config, args):
    new = pick(config, args.file)
    old = read(base_path(root, args.file)) or ""
    sys.stdout.writelines(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                               "taken earlier", "kit now"))


def pick(config, name):
    known = templates(config)
    if name not in known:
        sys.exit(f"{name} is not one of the kit's files. See status.")
    return known[name]


def cmd_apply(root, config, args):
    clashes = 0
    for name in args.files:
        new, what = pick(config, name), state(root, name, pick(config, name))
        if what in ("kit changed", "new in kit"):
            result = new
        elif what == "kit changed, edited here":
            result = merge(read(root / name), read(base_path(root, name)), new)
        else:
            print(f"skipped   {name} ({what})")
            continue
        if result is None:
            print(f"CLASH     {name}: nothing written. Merge it by hand (see diff), then accept.")
            clashes += 1
            continue
        write(root / name, result)
        write(base_path(root, name), new)
        print(f"updated   {name}")
    sys.exit(1 if clashes else 0)


def cmd_accept(root, config, args):
    for name in args.files:
        write(base_path(root, name), pick(config, name))
        print(f"accepted  {name}")


def cmd_set(root, config, args):
    for key in ("name", "pitch", "language"):
        if getattr(args, key):
            config["values"][key.upper()] = getattr(args, key)
    if args.pillars:
        config["values"]["PILLARS"] = Path(args.pillars).read_text(encoding="utf-8").strip()
    if args.add_profile:
        config["profiles"] = with_unity(config["profiles"] + args.add_profile)
        if "unity" in args.add_profile and "Assets" not in config["broad_paths"]:
            config["broad_paths"].append("Assets")
    save(root, config)
    cmd_status(root, config, args)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project", default=".")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    for flag in ("--name", "--pitch", "--pillars"):
        init.add_argument(flag, required=True)
    init.add_argument("--language", default="English")
    init.add_argument("--profile", action="append", default=[], choices=PROFILES)
    sub.add_parser("status")
    sub.add_parser("diff").add_argument("file")
    sub.add_parser("apply").add_argument("files", nargs="+")
    sub.add_parser("accept").add_argument("files", nargs="+")
    change = sub.add_parser("set")
    for flag in ("--name", "--pitch", "--pillars", "--language"):
        change.add_argument(flag)
    change.add_argument("--add-profile", action="append", default=[], choices=PROFILES)
    args = parser.parse_args()

    root = Path(args.project).resolve()
    if args.command == "init":
        return cmd_init(root, args)
    config = load(root)
    if config is None:
        sys.exit("This project is not set up. Run init in the project's root folder.")
    globals()["cmd_" + args.command](root, config, args)


if __name__ == "__main__":
    main()
