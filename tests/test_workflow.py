"""在独立临时目录验证续学，不触碰项目中的真实进度。"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path(".agents/skills/active-learning-coach/scripts/coach.py")
sys.path.insert(0, str(ROOT / SCRIPT.parent))
import coach


class Lessons(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="study-test-")
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "学习进度.md"
        self.day = date(2026, 12, 31)
        self.topic = "生活数学"
        self.version = 0

    def write(self, **fields):
        patch = {"版本": self.version, "主题": self.topic, **fields}
        saved = coach.save(self.path, patch, self.day)
        self.version = saved["版本"]
        return saved["主题"][self.topic]

    def attempt(self, grade, question="一件80元的衣服打八折要付多少钱？",
                review="一双鞋120元，降价25%后要付多少钱？", stage="尝试",
                skill="折扣", evidence="练习记录", **fields):
        return self.write(作答={"环节": stage, "表现": grade, "考点": skill,
                              "题目": question, "依据": evidence, "卡点": "比例和金额混用",
                              "复习题": review}, **fields)

    def resume(self, errors=False):
        data, _ = coach.read(self.path)
        return coach.view(data, self.topic, self.day, errors)

    def test_return_after_interruption(self):
        self.write(背景={"用途":"购物","时间":"十分钟"}, 待答="你平时怎么算？")
        self.attempt("答错", evidence="用80减0.2", 待答="怎么改原式？")
        main = "一台风扇降价两次后还能直接相加吗？"
        self.attempt("独立", question="标价150元，降15%要付多少？", stage="变式", 待答=main)
        self.assertEqual(self.resume()["先接哪一题"], main)
        self.day += timedelta(days=1)
        q = self.resume()["先接哪一题"]
        self.assertIn("120", q)
        self.write(复习待答=q)
        self.assertEqual(self.resume()["待答"], main)
        self.attempt("轻松", question=q, review="200元降价30%付多少？", stage="复习")
        self.assertEqual(self.resume()["先接哪一题"], main)
        self.assertEqual(self.resume()["下次复习日"], "2027-01-04")

    def test_no_credit_for_assisted_retry_even_after_restart(self):
        q = "如何列式？"
        self.write(提示题=q, 待答=q)
        self.assertEqual(self.attempt("轻松", q)["作答"][-1]["表现"], "提示后")
        self.assertEqual(self.attempt("独立", q)["作答"][-1]["表现"], "提示后")
        self.assertEqual(self.attempt("独立", "另一道题", stage="变式")["作答"][-1]["表现"], "独立")

    def test_recall_only_extends_on_due_dates(self):
        self.attempt("独立")
        for i, gap in enumerate([1, 3, 7, 14, 30, 30]):
            self.assertEqual(self.resume()["下次复习日"], (self.day + timedelta(days=gap)).isoformat())
            self.attempt("轻松", f"提前{i}", stage="复习")
            self.assertEqual(self.resume()["下次复习日"], (self.day + timedelta(days=gap)).isoformat())
            self.day += timedelta(days=gap)
            self.attempt("轻松", f"到期{i}", stage="复习")
        self.day += timedelta(days=32)
        self.attempt("独立", "想了很久", stage="复习")
        self.assertEqual(self.resume()["下次复习日"], (self.day + timedelta(days=30)).isoformat())
        for result in coach.WEAK:
            self.day += timedelta(days=30)
            self.attempt(result, result, stage="复习")
            self.assertEqual(self.resume()["下次复习日"], (self.day + timedelta(days=1)).isoformat())

    def test_weak_first_and_cross_question_evidence(self):
        self.attempt("独立", skill="心算")
        self.attempt("答错", evidence="直接减去比例")
        self.attempt("猜对", "利润怎么算？", "怎么算提成？", skill="利润率", evidence="猜的")
        self.day += timedelta(days=1)
        self.assertEqual(self.resume()["首个到期考点"], "折扣")
        self.assertEqual(self.resume()["到期数"], 3)
        wrongs = self.resume(True)["待核查的困难"]["比例和金额混用"]
        self.assertEqual([e["考点"] for e in wrongs], ["折扣", "利润率"])

    def test_separate_subjects_and_manual_notes(self):
        self.attempt("答错")
        with self.path.open("a", encoding="utf-8") as f:
            f.write("给自己留的笔记\n")
        self.day += timedelta(days=2)
        self.topic = "Python"
        self.write(背景={"目标": "自己去重"}, 待答="你试了什么？")
        self.assertEqual(self.resume()["到期数"], 0)
        self.assertEqual(self.resume()["先接哪一题"], "你试了什么？")
        self.topic = "生活数学"
        self.assertEqual(self.resume()["到期数"], 1)
        self.assertIn("给自己留的笔记", self.path.read_text(encoding="utf-8"))

    def test_stale_input_and_unexpected_edits_preserved(self):
        self.write(待答="试一下")
        initial = self.path.read_bytes()
        with self.assertRaises(ValueError):
            self.attempt("独立", question="一样", review="一样")
        with self.assertRaises(ValueError):
            self.attempt("差不多")
        with self.assertRaises(ValueError):
            coach.save(self.path, {"版本": 0, "主题": "过期内容"}, self.day)
        self.assertEqual(self.path.read_bytes(), initial)
        edited = initial.replace("试一下".encode(), "手动修改".encode(), 1)
        self.path.write_bytes(edited)
        with self.assertRaises(ValueError):
            self.write(待答="继续")
        self.assertEqual(self.path.read_bytes(), edited)

    def test_review_relearning_keeps_its_own_topic(self):
        self.attempt("答错", skill="折扣", 待答="主线")
        self.attempt("答错", skill="利润率")
        self.day += timedelta(days=1)
        self.write(复习待答="第一题", 复习考点="折扣")
        self.attempt("仍不会", "第一题", stage="复习", 复习待答="补练", 复习考点="折扣")
        info = self.resume()
        self.assertEqual(info["首个到期考点"], "利润率")
        self.assertEqual(info["复习考点"], "折扣")
        self.assertEqual(info["先接哪一题"], "补练")
        self.assertEqual(info["待答"], "主线")
        with self.assertRaises(ValueError):
            self.attempt("轻松", "补练", skill="利润率", stage="复习")
        self.attempt("独立", "补练", stage="复习")
        self.assertEqual(self.resume()["到期数"], 1)
        self.assertEqual(self.resume()["复习待答"], "")

    def test_discount_schedule_can_be_customized(self):
        self.attempt("独立")
        self.day += timedelta(days=1)
        original = coach.GAPS
        try:
            coach.GAPS = (1, 4, 8)
            self.attempt("轻松", "第二天", stage="复习")
            self.assertEqual(self.resume()["下次复习日"], "2027-01-05")
        finally:
            coach.GAPS = original
        self.assertEqual(self.resume()["下次复习日"], "2027-01-05")

    def test_review_of_another_problem_cannot_clear_pending_question(self):
        self.attempt("答错", 待答="主线问题")
        self.day += timedelta(days=1)
        q = self.resume()["先接哪一题"]
        self.write(复习待答=q, 复习考点="折扣")
        before = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "复习待答"):
            self.attempt("轻松", "另一道折扣题", "新的复习练习", stage="复习")
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.resume()["先接哪一题"], q)
        self.assertEqual(self.resume()["待答"], "主线问题")
        self.attempt("轻松", q, "新的复习练习", stage="复习")
        self.assertEqual(self.resume()["先接哪一题"], "主线问题")
        self.assertEqual(self.resume()["下次复习日"], "2027-01-04")

    def test_review_hint_survives_restart(self):
        self.attempt("答错", 待答="还没做完的变式")
        self.day += timedelta(days=1)
        q = self.resume()["先接哪一题"]
        self.write(复习待答=q, 复习考点="折扣", 提示题=q)
        self.day += timedelta(days=1)
        self.assertEqual(self.resume()["复习待答"], q)
        self.attempt("轻松", q, "另一道折扣题", stage="复习")
        status = self.resume()
        self.assertEqual(status["上次作答"]["表现"], "提示后")
        self.assertEqual(status["先接哪一题"], "还没做完的变式")
        self.assertEqual(status["下次复习日"], "2027-01-03")

    def test_independent_processes_and_portable_md(self):
        def cli(folder, action, patch=None):
            script = self.path.parent / folder / SCRIPT
            if not script.exists():
                script.parent.mkdir(parents=True)
                shutil.copyfile(ROOT / SCRIPT, script)
            output = subprocess.check_output([sys.executable, "-B", str(script), action],
                                             input=json.dumps(patch).encode("utf-8"))
            return json.loads(output)
        self.assertEqual(cli("A", "show")["版本"], 0)
        cli("A", "save", {"版本": 0, "主题": "英语", "待答": "你读到哪儿了？"})
        cli("B 有空格", "show")
        for folder in ("A", "B 有空格"):
            self.assertTrue((self.path.parent / folder / SCRIPT).is_file())
        shutil.copyfile(self.path.parent / "A" / self.path.name, self.path.parent / "B 有空格" / self.path.name)
        self.assertEqual(cli("B 有空格", "show")["先接哪一题"], "你读到哪儿了？")


if __name__ == "__main__":
    unittest.main()
