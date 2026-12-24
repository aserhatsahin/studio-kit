"""Run with: python3 -m unittest discover tests"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "plugins/studio"


class Kit(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.kit = self.tmp / "kit"  # a copy, so tests can change templates
        shutil.copytree(SOURCE, self.kit)
        self.root = self.tmp / "game"
        self.root.mkdir()
        (self.tmp / "pillars.md").write_text("1. **Fair.** Always.\n")

    def run_kit(self, *args, code=0):
        r = subprocess.run([sys.executable, self.kit / "scripts/project.py", "--project", self.root, *args],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout

    def init(self, *extra):
        return self.run_kit("init", "--name", "Tiny Boat", "--pitch", "A boat.", "--pillars",
                            str(self.tmp / "pillars.md"), *extra)

    def template(self, old, new, name="core/CLAUDE.md"):
        path = self.kit / "templates" / name
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new))

    def state(self, name):
        return next(line for line in self.run_kit("status").splitlines() if line.endswith(name))[:28].strip()

    def test_profiles_decide_the_files(self):
        self.init()
        text = (self.root / "CLAUDE.md").read_text()
        self.assertFalse((self.root / "docs/style-guide.md").exists())
        self.assertNotIn("studio-game", text)
        self.run_kit("set", "--add-profile", "unity")
        self.assertEqual(self.state("CLAUDE.md"), "kit changed")
        self.assertEqual(self.state("style-guide.md"), "new in kit")
        self.run_kit("apply", "CLAUDE.md", "docs/style-guide.md", ".claude/rules/unity-code.md")
        text = (self.root / "CLAUDE.md").read_text()
        self.assertIn("studio-game", text)
        self.assertNotIn("{{", text)
        self.assertNotIn("<!--", text)
        rules = (self.root / ".claude/rules/unity-code.md").read_text()
        self.assertIn("`TinyBoat`", rules)
        self.assertIn("`Assets/TinyBoat/`", rules)

    def test_every_project_gets_code_rules(self):
        self.init()
        self.assertIn("## Files and folders", (self.root / ".claude/rules/code.md").read_text())
        self.assertFalse((self.root / ".claude/rules/unity-code.md").exists())

    def test_project_from_before_the_code_rules_can_take_them(self):
        rules = self.kit / "templates/core/dot-claude/rules/code.md"
        text = rules.read_text()
        rules.unlink()
        self.init()
        rules.write_text(text)
        self.assertEqual(self.state(".claude/rules/code.md"), "new in kit")
        self.run_kit("apply", ".claude/rules/code.md")
        self.assertEqual((self.root / ".claude/rules/code.md").read_text(), text)

    def test_existing_files_are_kept(self):
        (self.root / "CLAUDE.md").write_text("mine\n")
        (self.root / ".gitignore").write_text("x")
        self.assertIn("kept      CLAUDE.md", self.init())
        self.assertEqual((self.root / "CLAUDE.md").read_text(), "mine\n")
        self.assertTrue((self.root / ".gitignore").read_text().startswith("x\n/work/\n"))
        self.run_kit("accept", "CLAUDE.md")
        self.assertEqual(self.state("CLAUDE.md"), "edited here")

    def test_update_merges_both_sides(self):
        self.init()
        path = self.root / "CLAUDE.md"
        path.write_text(path.read_text().replace("Nothing is built yet.", "It floats."))
        self.template("Ask before anything that makes sound", "Always ask before anything that makes sound")
        self.assertEqual(self.state("CLAUDE.md"), "kit changed, edited here")
        self.run_kit("apply", "CLAUDE.md")
        self.assertIn("It floats.", path.read_text())
        self.assertIn("Always ask before", path.read_text())
        self.assertEqual(self.state("CLAUDE.md"), "edited here")

    def test_clash_writes_nothing(self):
        self.init()
        path = self.root / "CLAUDE.md"
        path.write_text(path.read_text().replace("Nothing is built yet.", "It floats."))
        self.template("Nothing is built yet.", "Empty so far.")
        before = path.read_text()
        self.assertIn("CLASH", self.run_kit("apply", "CLAUDE.md", code=1))
        self.assertEqual(path.read_text(), before)
        self.run_kit("accept", "CLAUDE.md")
        self.assertEqual(self.state("CLAUDE.md"), "edited here")

    def test_template_removed_from_the_kit(self):
        self.init()
        (self.kit / "templates/core/docs/references.md").unlink()
        self.assertEqual(self.state("docs/references.md"), "removed from kit")
        self.run_kit("accept", "docs/references.md")
        self.assertTrue((self.root / "docs/references.md").exists())
        self.assertNotIn("references.md", self.run_kit("status"))

    def test_file_deleted_on_purpose_stays_deleted(self):
        self.init()
        (self.root / "docs/references.md").unlink()
        self.template("# References", "# Sources", "core/docs/references.md")
        self.assertEqual(self.state("docs/references.md"), "deleted here")
        self.run_kit("apply", "docs/references.md")
        self.assertFalse((self.root / "docs/references.md").exists())

    def test_unknown_name_stops_before_anything_is_written(self):
        self.init()
        self.template("# Roadmap", "# Work", "core/docs/roadmap.md")
        self.run_kit("apply", "docs/roadmap.md", "nope.md", code=1)
        self.assertEqual(self.state("docs/roadmap.md"), "kit changed")

    def test_interrupted_setup_can_be_finished(self):
        for stop_at in range(1, 6):
            with self.subTest(stop_at=stop_at):
                shutil.rmtree(self.root)
                self.root.mkdir()
                code = ("import sys, project\nwrite, left = project.write, [int(sys.argv.pop(1))]\n"
                        "def limited(*args):\n    left[0] -= 1\n    if left[0] < 0: sys.exit(9)\n    write(*args)\n"
                        "project.write = limited\nproject.main()")
                r = subprocess.run([sys.executable, "-c", code, str(stop_at), "--project", self.root, "init", "--name",
                                    "Tiny Boat", "--pitch", "A boat.", "--pillars", self.tmp / "pillars.md"],
                                   cwd=self.kit / "scripts", capture_output=True, text=True)
                self.assertEqual(r.returncode, 9, r.stderr)
                missing = [line[28:] for line in self.run_kit("status").splitlines() if line.startswith("new in kit")]
                self.run_kit("apply", *missing)
                self.assertEqual({line[:28].strip() for line in self.run_kit("status").splitlines()}, {"up to date"})

    def session_status(self, folder=None):
        return subprocess.run([sys.executable, self.kit / "scripts/session_status.py"], capture_output=True, text=True,
                              check=True, env={"CLAUDE_PROJECT_DIR": str(folder or self.root),
                                               "PATH": "/usr/bin:/bin"}).stdout

    def test_session_status(self):
        self.assertIn("/studio:setup", self.session_status())
        self.init()
        self.assertIn("Tiny Boat", self.session_status())
        self.assertNotIn("/studio:update", self.session_status())
        self.template("Nothing is built yet.", "Empty so far.")
        self.assertIn("/studio:update", self.session_status())

    def test_project_is_found_from_a_subfolder(self):
        self.init()
        inside = self.root / "src/deep"
        inside.mkdir(parents=True)
        self.assertIn("Tiny Boat", self.session_status(inside))
        other = self.root / "other"
        (other / ".git").mkdir(parents=True)
        self.assertIn("/studio:setup", self.session_status(other))

    def test_broken_project_file_is_named(self):
        self.init()
        (self.root / ".claude/studio/project.json").write_text("<<<<<<< HEAD\n{")
        self.assertIn("project.json", self.session_status())
        r = subprocess.run([sys.executable, self.kit / "scripts/project.py", "--project", self.root, "status"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)

    def test_git_guard(self):
        self.init("--profile", "unity")

        def blocked(command):
            r = subprocess.run([sys.executable, self.kit / "scripts/guard_git.py"], text=True, capture_output=True,
                               input=json.dumps({"tool_input": {"command": command}}),
                               env={"CLAUDE_PROJECT_DIR": str(self.root)})
            self.assertNotIn("Traceback", r.stderr, command)
            return r.returncode == 2

        for bad in ("git add -A", "git add .", "git add ./", "cd x && git add -u", "git -C x add --all",
                    "git add Assets/", "git commit -am 'x'", "git commit --all -m x", "echo 'a'\ngit add .",
                    "(cd x && git add -A)", "echo $(git add -A)", "if true; then git add -A; fi", "X=1 git add -A",
                    "time git add -A", "git --work-tree . add -A", "git add -fA", "git add -vu", "git add ..",
                    "git add ./*", "git add :/", "git add -- .", "git add \"$PWD\"", "git add ./Assets",
                    "git add Assets/*", "git add Assets/Art/..", "git stage -A", "git add -A>/dev/null",
                    "git \\\n add -A", "git commit -m x .", "git commit -m x -- Assets", "git commit -m x -a",
                    "git add a.txt # note\ngit add .", "cat <<'EOF' && git add .\ntext\nEOF"):
            self.assertTrue(blocked(bad), bad)
        for good in ("git add docs/roadmap.md", "git add Assets/Boat.cs Assets/Boat.cs.meta", "git status",
                     "git commit -m 'a; git add . is bad'", "git commit --amend", "git commit -mall",
                     "git commit -uall", "git commit -m \"$(cat <<'EOF'\nit's here\ngit add .\nEOF\n)\"", "ls -A",
                     "git add -n .", "git add --dry-run -A", "git commit -m -a", "git commit -m .",
                     "git commit --author 'A <a@b.c>' -m x", "git commit -m x -- docs/roadmap.md docs/design/",
                     "cat > notes.md <<'EOF'\ngit add .\nit's fine\nEOF", "git add a.md # not git add .",
                     "git add .gitignore ./docs/a.md", "echo git add .", "grep -r 'git add .' docs", "git log --all",
                     "git add 'unfinished"):
            self.assertFalse(blocked(good), good)

    def test_every_template_renders_completely(self):
        self.init("--profile", "unity")
        for path in self.root.rglob("*.md"):
            text = path.read_text()
            self.assertNotRegex(text, r"\{\{[A-Z]+\}\}|<!-- (if \w+|end) -->", path)

    def test_every_named_skill_exists(self):
        plugins = SOURCE.parent
        texts = [SOURCE.parent.parent / "README.md", *plugins.rglob("*.md"), *plugins.rglob("*.py")]
        for path in texts:
            for plugin, skill in re.findall(r"/(studio(?:-game)?):([a-z-]+)", path.read_text()):
                self.assertTrue((plugins / plugin / "skills" / skill / "SKILL.md").exists(), f"{path}: {skill}")


if __name__ == "__main__":
    unittest.main()
