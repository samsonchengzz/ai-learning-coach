"""Regression cases use only isolated, synthetic data."""
from datetime import date, timedelta
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / ".agents/skills/active-learning-coach"
sys.path.insert(0, str(SKILL / "scripts"))
import coach
from report import summarize


class Upgrade(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="study-v2-")
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "学习进度.md"
        self.day = date(2026, 12, 31)
        self.name = "代数 · 期末"
        self.ver = 0

    def read(self):
        return coach.read(self.file)[0]

    def view(self):
        return coach.view(self.read(), self.name, self.day)

    def save(self, **fields):
        obj = {"版本": self.ver, "主题": self.name, **fields}
        self.ver = coach.save(self.file, obj, self.day)["版本"]

    def answer(self, q, future, grade="独立", stage="变式", **extras):
        return dict(题目=q, 考点="去括号", 环节=stage, 表现=grade, 复习题=future, 依据="测试证据", **extras)

    def test_two_hints_survive_restart(self):
        self.save(作答=self.answer("甲", "乙", "答错"), 待答="主线", 提示题="主线", 提示级别="定位")
        self.day += timedelta(days=1)
        self.save(复习待答="乙", 复习考点="去括号", 提示题="乙", 提示级别="示范")
        self.save(提示题="乙", 提示级别="提醒")
        self.save(作答=self.answer("乙", "丙", "轻松", "复习"))
        self.assertEqual(self.view()["上次作答"]["提示级别"], "示范")
        self.assertEqual(self.view()["未完提示"], {"主线": "定位"})
        self.save(作答=self.answer("主线", "丁"))
        self.assertEqual(self.view()["上次作答"]["表现"], "提示后")
        self.assertEqual(self.view()["未完提示"], {})

    def test_prior_question_and_due_are_protected(self):
        self.save(作答=self.answer("旧题？", "新题", "提示后"))
        self.day += timedelta(days=1)
        with self.assertRaises(ValueError):
            self.save(作答=self.answer("换题", "旧题"))
        self.save(作答=self.answer("旧题", "新题", "轻松", "复习"))
        self.assertEqual(self.view()["上次作答"]["表现"], "旧题回忆")
        self.assertEqual(self.view()["到期数"], 1)
        self.save(作答=self.answer("另外的练习", "下一题"))
        self.assertEqual(self.view()["到期数"], 1)
        self.save(作答=self.answer("下一题", "以后练", "轻松", "复习"))
        self.assertEqual(self.view()["下次复习日"], "2027-01-04")
        self.assertEqual(self.view()["能力"]["去括号"]["状态"], "延迟复习通过")

    def test_across_topics_and_resume(self):
        main = "英语"
        original = self.name
        self.save(作答=self.answer("甲", "乙", "答错", 关联基础="范围"))
        self.name = main
        self.save(待答="读第二段")
        self.day += timedelta(days=1)
        info = coach.resume(self.read(), self.day)
        self.assertEqual((info["主题"], info["先接哪一题"], info["接回主题"]), (original, "乙", main))
        self.name = original
        self.save(插入复习=True, 复习待答="乙", 复习考点="去括号")
        self.assertEqual(coach.resume(self.read(), self.day)["复习待答"], "乙")
        self.save(插入复习=True, 作答=self.answer("乙", "丙", "独立", "复习"))
        self.assertEqual(coach.resume(self.read(), self.day)["先接哪一题"], "读第二段")
        self.name = main
        self.save(作答=self.answer("段落", "标题", "答错", 关联基础="范围", 卡点="句义"))
        data = self.read()
        self.assertEqual(len(coach.difficulties(data, data["主题"])["范围"]), 2)
        self.assertEqual(len(coach.difficulties(data, [main])["范围"]), 1)

    def test_map_and_regression(self):
        self.save(考试={"范围": "第一讲"}, 知识点={"去括号":{"前置":["分配律"],"来源":"讲义 p.2"}})
        self.assertEqual(self.view()["能力"]["分配律"]["状态"], "尚未验证")
        with self.assertRaises(ValueError):
            self.save(知识点={"分配律":{"前置":["去括号"]}})
        for i, result in enumerate(["猜对","答错","仍不会","提示后","独立"]):
            self.save(作答=self.answer(f"新题{i}", "明天", result))
        r = self.view()["能力"]["去括号"]
        self.assertEqual((r["首次独立"],r["首答次数"],r["状态"]), (1,5,"独立做过"))
        self.save(作答=self.answer("真实任务", "下次", stage="迁移"))
        self.assertEqual(self.view()["能力"]["去括号"]["状态"], "迁移通过")
        self.save(作答=self.answer("综合任务", "再核验", "仍不会"))
        self.assertIn("分配律", self.view()["能力"]["去括号"]["建议"])

    def test_mock_mode_and_transaction(self):
        self.save(待答="原主线", 作答=self.answer("练习", "复习"))
        self.save(模考={"操作":"开考","卷名":"A","规则":"10分钟"})
        self.day += timedelta(days=1)
        with self.assertRaises(ValueError):
            self.save(模考={"操作":"出题","题号":"1","题目":"练习"})
        for i in ("1", "2"):
            self.save(模考={"操作":"出题","题号":i,"题目":"新情境"+i})
            self.save(模考={"操作":"作答","题号":i,"作答":"B"})
        self.save(模考={"操作":"作答","题号":"1","作答":"A"})
        self.assertEqual(coach.resume(self.read(), self.day)["模考"]["答卷"]["1"], "A")
        self.assertNotIn("能力", self.view())
        with self.assertRaises(ValueError):
            self.save(作答=self.answer("新情境1","某题"))
        rows = [self.answer("新情境"+i,"另测"+i,"答错","模考",题号=i,失分步骤="符号") for i in ("1","2")]
        with self.assertRaises(ValueError):
            self.save(批卷={"总结":"0/2","记录":rows})
        self.save(模考={"操作":"交卷"})
        before = self.file.read_bytes()
        with self.assertRaises(ValueError):
            self.save(批卷={"总结":"0/2","记录":rows[:1]})
        self.assertEqual(self.file.read_bytes(), before)
        self.save(批卷={"总结":"0/2","记录":rows})
        self.assertEqual(self.view()["上次模考"], "A · 0/2")
        self.assertEqual(self.view()["待答"], "原主线")
        self.assertEqual(len(self.read()["主题"][self.name]["作答"]), 3)

    def test_cancel_ungraded(self):
        self.save(模考={"操作":"开考","卷名":"B","规则":"闭卷"})
        self.save(模考={"操作":"取消"})
        self.assertIsNone(self.view()["上次作答"])

    def test_old_format(self):
        t = coach.blank()
        t.update(提示题="旧提示", 待答="旧提示")
        obj = {"版本":4, "最近":self.name, "主题":{self.name:t}}
        self.file.write_text(coach.render(obj, "旧笔记"), encoding="utf-8")
        self.ver = 4
        self.save(作答=self.answer("旧提示", "新问题"))
        self.assertTrue(self.file.read_text(encoding="utf-8").endswith("旧笔记"))
        self.assertEqual(self.view()["上次作答"]["表现"], "提示后")

    def test_export_without_writing(self):
        obj = {"kind":"study-guide-report","key":"class-a","v":1,
               "practice":{"byLecture":{"L1":{"answered":2,"firstScore":1.5},"L2":{"answered":0,"firstScore":0}},
                           "missed":[{"id":"q","lec":"L1","redoneRight":True}]},
               "shortAnswer":[{"id":"s","missedSteps":[2]}],
               "mock":{"last":{"wrong":[{"id":"m"}],"flaggedButRight":["n"]}}}
        with self.assertRaises(ValueError):
            summarize(obj, "class-b")
        r = summarize({"report":obj}, "class-a")
        self.assertEqual(r["分讲"]["L1"]["首答得分率"], .75)
        self.assertIsNone(r["分讲"]["L2"]["首答得分率"])
        self.assertEqual(r["不确定但答对"], ["n"])
        self.assertEqual(r["简答失分"], {"s":[2]})
        self.assertFalse(self.file.exists())

    def test_bundled_builder(self):
        script = SKILL / "vendor/study-guide/scripts/build.py"
        dest = self.file.parent / "示例"
        for args in (["--init", str(dest)], [str(dest), "--strict"]):
            subprocess.run([sys.executable, "-B", str(script), *args], capture_output=True, check=True)
        self.assertTrue((dest / "review.html").is_file())
        self.assertFalse(self.file.exists())
