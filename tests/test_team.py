"""Check role wiring offline without opening a learner archive."""
from pathlib import Path
import unittest

try:
    import tomllib
except ImportError:
    tomllib = None

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/active-learning-coach"
AGENTS = ROOT / ".codex/agents"
ROLES = ("course_analyst", "assessment_designer", "error_diagnostician")


class Team(unittest.TestCase):
    def test_coach_routes_to_three_roles(self):
        for path in (ROOT / "AGENTS.md", SKILL / "SKILL.md", SKILL / "references/team.md"):
            text = path.read_text(encoding="utf-8")
            for name in ROLES:
                self.assertIn(name, text)
            if path.name != "team.md":
                self.assertIn("references/team.md", text)
        rules = (SKILL / "references/team.md").read_text(encoding="utf-8")
        self.assertIn('fork_turns="none"', rules)
        self.assertIn("模考未交卷", rules)
        self.assertIn("模考已交卷", rules)

    def test_role_boundaries(self):
        for name in ROLES:
            text = (AGENTS / (name + ".toml")).read_text(encoding="utf-8")
            self.assertIn(f'name = "{name}"', text)
            for rule in ("只回主教练", "不向学员提问", "不再派生", "禁止写文件", "读取学习进度.md"):
                self.assertIn(rule, text)
            self.assertNotRegex(text, r"(?m)^\s*(sandbox_mode|approval_policy|model_provider)\s*=")
        design = (AGENTS / "assessment_designer.toml").read_text(encoding="utf-8")
        self.assertIn("不返回答案", design)
        self.assertIn("模考已交卷", design)

    @unittest.skipUnless(tomllib, "TOML parser requires Python 3.11+")
    def test_config(self):
        config = tomllib.loads((AGENTS.parent / "config.toml").read_text(encoding="utf-8"))
        self.assertEqual(config["agents"]["max_concurrent_threads_per_session"], 3)
        for name in ROLES:
            role = tomllib.loads((AGENTS / (name + ".toml")).read_text(encoding="utf-8"))
            self.assertEqual(role["name"], name)
            for field in ("description", "developer_instructions"):
                self.assertTrue(role[field].strip())
            self.assertFalse(role["features"]["memories"])
            self.assertFalse(role["features"]["request_permissions_tool"])
