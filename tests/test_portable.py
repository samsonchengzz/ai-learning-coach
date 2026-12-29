"""Exercise the distribution in fresh folders. Never look at any real learner notes."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from package import FILES, NAME, SKILL, build


class Portable(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="coach 空白 ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in FILES:
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, p)

    def test_video_and_local_entries(self):
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("""https://github.com/samsonchengzz/ai-learning-coach
请完整下载到当前空目录，保留 .agents 和 .codex。
读取 AGENTS.md 和 active-learning-coach 的 SKILL.md。
启动学习教练，先问我想学什么，每次只问一个问题。""", readme)
        for tool in ("Codex", "Claude Code", "Cursor", "WorkBuddy"):
            self.assertGreaterEqual(readme.count(tool), 2)
        self.assertEqual((self.root / "CLAUDE.md").read_text().strip(), "@AGENTS.md")
        self.assertIn(SKILL + "SKILL.md", (self.root / "AGENTS.md").read_text(encoding="utf-8"))

    def test_instructions_without_codex_or_python(self):
        # Only the linked Markdown is available to a local reader.
        docs = {n for n in FILES if n.endswith(".md") and "/vendor/" not in n
                and n not in {"README.md", "CLAUDE.md"}}
        for n in docs:
            p = self.root / n
            for href in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
                if not href.startswith("https://"):
                    target = (p.parent / href).resolve().relative_to(self.root.resolve())
                    self.assertIn(target.as_posix(), {x for x in FILES if x.endswith(".md")})
        def rule(name):
            return (self.root / SKILL / "references" / (name + ".md")).read_text(encoding="utf-8")
        self.assertIn("单助手模式", rule("team"))
        self.assertIn("A/B/C", rule("intake"))
        self.assertIn("续学卡", rule("progress"))
        self.assertIn("手动续学", rule("progress"))
        self.assertIn("只读", rule("progress"))

    def test_archive_excludes_private_files_and_runs_without_codex(self):
        marker = uuid4().hex
        for n in ("学习进度.md", "学习素材/a.txt", "课程复习/b.txt", ".env", ".tmp/x",
                  ".codex/extra.toml", SKILL + "references/private.md", "我的方法/notes.md"):
            path = self.root / n
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(marker, encoding="utf-8")
        with ZipFile(build(self.root)) as z:
            self.assertEqual(z.namelist(), [NAME + "/" + f for f in FILES])
            self.assertIsNone(z.testzip())
            for entry in z.namelist():
                self.assertNotIn(marker.encode(), z.read(entry))
                if "/.codex/" not in entry:
                    z.extract(entry, self.root / "unpacked")
        work = self.root / "unpacked" / NAME
        self.assertFalse((work / ".codex").exists())
        def run(command, patch=None):
            return json.loads(subprocess.check_output(
                [sys.executable, "-B", SKILL + "scripts/coach.py", command, "--brief"],
                cwd=work, input=json.dumps(patch).encode("utf-8")))
        self.assertEqual(run("show")["版本"], 0)
        self.assertFalse((work / "学习进度.md").exists())
        run("save", {"主题":"Statistics", "版本":0, "阶段":2, "待答":"Find the mean"})
        with (work / "学习进度.md").open("a", encoding="utf-8") as out:
            out.write("\n手动续学 · 统计学 · 待答题已尝试\n")
        state = run("resume")
        self.assertIn("检查笔记", state)
        self.assertEqual(state["先接哪一题"], "Find the mean")

    def test_package_rejects_linked_input(self):
        target = self.root / "README.md"
        other = target.rename(self.root / "other.md")
        try:
            target.symlink_to(other)
        except OSError:
            self.skipTest("Creating symlinks is not supported here")
        with self.assertRaises(ValueError):
            build(self.root)
