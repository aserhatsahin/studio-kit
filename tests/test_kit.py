"""Run with: python3 -m unittest discover tests"""
import json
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

    def test_session_status(self):
        def status():
            return subprocess.run([sys.executable, self.kit / "scripts/session_status.py"], capture_output=True,
                                  text=True, check=True, env={"CLAUDE_PROJECT_DIR": str(self.root),
                                                              "PATH": "/usr/bin:/bin"}).stdout
        self.assertIn("/studio:setup", status())
        self.init()
        self.assertIn("Tiny Boat", status())
        self.assertNotIn("/studio:update", status())
        self.template("Nothing is built yet.", "Empty so far.")
        self.assertIn("/studio:update", status())

    def test_git_guard(self):
        self.init("--profile", "unity")

        def blocked(command):
            r = subprocess.run([sys.executable, self.kit / "scripts/guard_git.py"], text=True, capture_output=True,
                               input=json.dumps({"tool_input": {"command": command}}),
                               env={"CLAUDE_PROJECT_DIR": str(self.root)})
            return r.returncode == 2

        for bad in ("git add -A", "git add .", "git add ./", "cd x && git add -u", "git -C x add --all",
                    "git add Assets/", "git commit -am 'x'", "git commit --all -m x", "echo 'a'\ngit add ."):
            self.assertTrue(blocked(bad), bad)
        for good in ("git add docs/roadmap.md", "git add Assets/Boat.cs Assets/Boat.cs.meta", "git status",
                     "git commit -m 'a; git add . is bad'", "git commit --amend", "git commit -mall",
                     "git commit -uall", "git commit -m \"$(cat <<'EOF'\nit's here\ngit add .\nEOF\n)\"", "ls -A"):
            self.assertFalse(blocked(good), good)


if __name__ == "__main__":
    unittest.main()
