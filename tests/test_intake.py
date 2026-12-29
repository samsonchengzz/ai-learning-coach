"""Exercise interview prompts and persisted phase changes using fresh project copies."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta

SCRIPT = Path(".agents/skills/active-learning-coach/scripts/coach.py")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str((ROOT / SCRIPT).parent))
import coach


class Interview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="coach-interview-")
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "学习进度.md"
        self.today = date(2026, 12, 29)
        self.name = "统计学"

    def show(self):
        return coach.view(coach.read(self.path)[0], self.name, self.today)

    def save(self, **fields):
        patch = {"版本": self.show()["版本"], "主题": self.name, **fields}
        coach.save(self.path, patch, self.today)
        return self.show()

    def next_field(self):
        q = self.show()["引导建议"]
        self.assertEqual(set(q), {"title", "options", "字段"})
        self.assertEqual(q["title"].count("？"), 1)
        self.assertTrue(q["title"].startswith("第1阶段｜了解背景"))
        self.assertTrue(2 <= len(q["options"]) <= 5)
        self.assertNotIn("其他", q["options"])
        return q["字段"]

    def test_school_one_question_at_a_time(self):
        self.assertEqual(self.next_field(), "场景")
        self.assertFalse(self.path.exists())
        self.save(阶段=1, 背景={"场景":"学校课程", "用途":"同步课堂"})
        for field, value in [("大纲","没有"), ("教材","有教科书，稍后发"), ("资料","课堂笔记"),
                             ("基础","刚入门"), ("时间","20分钟"), ("目标","能独立做一道题")]:
            self.assertEqual(self.next_field(), field)
            self.save(背景={field:value})
        info = self.show()
        self.assertTrue(info["可结束访谈"])
        self.assertIsNone(info["上次作答"])
        self.assertEqual(info["考点"], [])
        self.assertEqual(info["到期数"], 0)
        self.assertNotIn("引导建议", self.save(阶段=2, 待答="第一题"))

    def test_exam_known_material_and_free_text(self):
        self.save(阶段=1, 背景={"场景":"考试复习", "教材":"自填《统计》第四版", "时间":"37分钟"},
                  考试={"范围":"第三章", "日期":"下周（待确认）"})
        self.assertEqual(self.next_field(), "资料")
        self.save(背景={"资料":"不清楚"})
        self.assertEqual(self.next_field(), "考试.题型")
        self.save(考试={"题型":"暂未公布"})
        self.assertEqual(self.next_field(), "基础")
        self.assertEqual(self.show()["背景"]["时间"], "37分钟")

    def test_self_study_and_practical_branches(self):
        self.save(阶段=1, 背景={"场景":"自主学习"})
        self.assertEqual(self.next_field(), "资料")
        self.assertIn("网课", str(self.show()["引导建议"]))
        self.name = "做表"
        self.save(阶段=1, 背景={"场景":"实际任务"})
        self.assertIn("参考成品", str(self.show()["引导建议"]))
        self.save(阶段=2, 待答="先试一次")
        self.assertNotIn("引导建议", self.show())

    def test_wait_upload_and_return(self):
        self.save(阶段=1, 背景={"场景":"学校课程","大纲":"有，尚未发"}, 待答="请发大纲，或稍后再发")
        self.assertNotIn("引导建议", self.show())
        self.assertIn("请发大纲", self.show()["先接哪一题"])
        self.save(背景={"大纲":"已核对", "教材":"大纲第1页指定教材"}, 待答="")
        self.assertEqual(self.next_field(), "资料")

    def test_transition_backward_and_validation(self):
        for n in (1, 2, 3, 4, 5, 2):
            self.assertEqual(self.save(阶段=n)["阶段名"], coach.PHASES[n-1])
        saved = self.path.read_bytes()
        for n in (0, 6, True, "3"):
            with self.assertRaises(ValueError):
                self.save(阶段=n)
        self.assertEqual(self.path.read_bytes(), saved)
        self.name = "英语"
        self.assertEqual(self.show()["阶段"], 1)

    def test_interruption_and_recovery(self):
        self.save(阶段=3, 待答="解释原理", 作答={"考点":"均值", "题目":"甲",
                  "依据":"加总后除个数", "环节":"尝试", "表现":"独立", "复习题":"乙"})
        self.today += timedelta(days=1)
        self.assertEqual(coach.resume(coach.read(self.path)[0], self.today)["阶段"], 4)
        self.assertEqual(self.save(复习待答="乙", 复习考点="均值")["阶段"], 4)
        self.assertEqual(self.save(复习阶段=2)["阶段"], 2)
        self.assertEqual(self.save(复习待答="")["阶段"], 3)
        self.assertEqual(self.save(模考={"操作":"开考","卷名":"A","规则":"闭卷"})["阶段"], 4)
        self.assertEqual(self.save(模考={"操作":"交卷"})["阶段"], 5)
        info = self.save(批卷={"总结":"交白卷", "记录":[]})
        self.assertEqual((info["阶段"], info["待答"]), (3, "解释原理"))

    def test_short_context_cli_and_existing_archive(self):
        self.save(知识点={f"未测{i}":{} for i in range(150)}, 路线="从读表开始")
        before = self.path.read_bytes()
        script = self.path.parent / SCRIPT
        script.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / SCRIPT, script)
        raw = subprocess.check_output([sys.executable, "-B", str(script), "show", "--brief"])
        out = json.loads(raw)
        self.assertEqual(out["考点数"], 150)
        self.assertNotIn("能力", out)
        self.assertEqual(out["阶段"], 2)
        self.assertEqual(out["路线"], "从读表开始")
        self.assertLess(len(raw), len(json.dumps(self.show()).encode()) // 5)
        self.assertEqual(self.path.read_bytes(), before)
