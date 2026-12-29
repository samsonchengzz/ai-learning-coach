"""学习进度和复习安排。只用 Python 标准库，数据随 Markdown 文件迁移。"""
import argparse
from collections import defaultdict
from datetime import date, timedelta
from html import escape
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[4]
FILE = ROOT / "学习进度.md"
GAPS = (1, 3, 7, 14, 30)
SOLO = ("独立", "轻松")
WEAK = ("提示后", "猜对", "答错", "仍不会")
STAGES = ("尝试", "变式", "追问", "考核", "诊断", "复习", "反教", "迁移", "模考")
PROFILE = ("用途", "基础", "时间", "目标", "场景", "大纲", "教材", "资料")
FIELDS = ("路线", "下一步", "待答", "复习待答", "提示题")
START = '\n```json\n'
END = '\n```\n\n</details>\n\n## 我的笔记\n'
NOTES = "\n可以在这里自由补充。上方由教练更新。\n"


PHASES = ("了解背景", "先试再帮", "追问理解", "独立考核", "复盘错因")
PATHS = ("学校课程", "考试复习", "自主学习", "实际任务", "暂不确定")


def prompt(field, title, *options):
    # Free text is built into the picker. Never add a fake "other" option.
    return {"字段": field, "title": "第1阶段｜了解背景 · " + title, "options": list(options)}


def intake(t):
    """One suggested question at a time. The coach incorporates new facts before asking."""
    p = t["背景"]
    path = p.get("场景")
    exam = t.get("考试", {})
    if not path:
        return prompt("场景", "这次学习最接近哪种情况？",
                      "跟着学校课程学", "准备一场考试", "自己学一门新知识", "解决一个实际问题", "还没想好")
    course = path in ("学校课程", "考试复习")
    if course and "大纲" not in p and not exam.get("范围"):
        return prompt("大纲", "这门课有教学大纲或老师划定的范围吗？",
                      "有，现在能发", "有，晚点再发", "没有", "还不清楚")
    if course and "教材" not in p:
        return prompt("教材", "学校或老师指定了哪类教材？",
                      "指定了教材，我有书或目录", "指定了，暂时拿不到", "只用老师的讲义", "没指定教材", "还不清楚")
    if "资料" not in p:
        if course:
            return prompt("资料", "还可以优先参考哪份资料？",
                          "老师的课件或讲义", "作业或练习题", "课堂笔记或录音", "暂时没有补充资料")
        if path == "实际任务":
            return prompt("资料", "手边有什么可以直接拿来练？",
                          "正在做的任务", "参考成品", "一段失败的尝试", "先用你出的例子")
        return prompt("资料", "你想跟着什么学？",
                      "一本书或目录", "一门网课或教程", "自己的笔记", "没有资料，从例子开始")
    if path != "考试复习" and not (p.get("用途") or p.get("目标")):
        return prompt("用途", "你最想把这门知识用在哪儿？",
                      "跟上课程", "通过考试", "完成实际任务", "弄懂自己感兴趣的问题")
    if path == "考试复习":
        if not exam.get("日期"):
            return prompt("考试.日期", "离考试还有多久？",
                          "今天就考", "还有一到三天", "还有四到七天", "超过一周", "还不确定")
        if not exam.get("题型"):
            return prompt("考试.题型", "这次考试已知会考哪类题？",
                          "选择或判断", "计算或推导", "简答或论述", "多种题型", "暂时不清楚")
    if "基础" not in p:
        return prompt("基础", "你现在学到哪一步了？",
                      "第一次接触", "听过但自己做不出", "能独立做基础题", "复杂情境容易卡住", "用一道小题看看")
    if "时间" not in p:
        return prompt("时间", "这次能用多长时间？",
                      "不到十分钟", "十到三十分钟", "半小时到一小时", "一小时以上", "时间灵活")
    if "目标" not in p:
        return prompt("目标", "做到哪一步，就算这次学得值得？",
                      "能用自己的话解释", "能独立做一道新题", "能解决手头的问题", "能在规定时间内完成")
    return None


def phase(t):
    if "模考" in t:
        return 4
    if "待批卷" in t:
        return 5
    if t["复习待答"]:
        return t.get("复习阶段", 4)
    if "阶段" in t:
        return t["阶段"]
    # Preserve the stored v1/v2 text. These defaults are only for display.
    if t["作答"]:
        return {"考核": 4, "追问": 3, "诊断": 5, "模考": 5, "复习": 4,
                "迁移": 4, "反教": 3}.get(t["作答"][-1]["环节"], 2)
    return 2 if t["待答"] or t["路线"] else 1


def brief(out):
    """Keep the current turn small. Full evidence stays available through show."""
    result = {k: v for k, v in out.items() if k not in ("能力", "考点", "未完提示", "已有主题")}
    if "能力" not in out:
        return result
    recent = out.get("上次作答") or {}
    keys = {out.get("复习考点"), out.get("首个到期考点"), recent.get("考点")}
    result["当前能力"] = {k: v for k, v in out["能力"].items() if k in keys}
    result["考点数"] = len(out["能力"])
    if not out.get("主题"):
        result["已有主题"] = out.get("已有主题", [])
    for field in ("待答", "复习待答", "提示题"):
        q = normalize(out.get(field, ""))
        if q in out["未完提示"]:
            result.setdefault("未完提示", {})[q] = out["未完提示"][q]
    return result


def check(condition, message):
    if not condition:
        raise ValueError(message)


def clean(value, empty=False):
    check(isinstance(value, str), "文本字段请用字符串")
    value = " ".join(value.split())
    check(empty or value, "缺少必要内容")
    return value


def show_text(value):
    return escape(value, quote=False).replace("|", "&#124;").replace("[", "&#91;")


def blank():
    return {"背景": {}, "作答": [], "卡片": {}, "复习考点": "", **dict.fromkeys(FIELDS, "")}


# A question can be pending in the main lesson while another is under review.
LEVELS = ("提醒", "定位", "思路", "示范", "答案")
EXAM = ("日期", "范围", "题型", "时长", "允许资料", "依据", "复习页标识")
EXTRA = ("来源", "题型", "难度", "提示级别", "失分步骤", "关联基础", "得分", "复测自", "题号")
STATES = {
    "尚未验证": "先用一道短题确认起点",
    "需要帮助": "定位最先卡住的一步，再撤掉提示换题",
    "帮助后仍不会": "单测前置知识",
    "独立做过": "换情境验证能否迁移",
    "独立完成新题": "隔天无提示复测",
    "延迟复习通过": "提高一个难点或回到真实任务",
    "迁移通过": "回到实际任务或请学员教一次",
}


def normalize(text):
    # Retain signs, case and word boundaries. A similar task still needs human review.
    return " ".join(text.split()).strip("。？? ")


def history(t):
    index = defaultdict(list)
    for a in t["作答"]:
        index[normalize(a["题目"])].append(a)
    return index


def hints(t):
    result = dict(t.get("提示历史", {}))
    if t.get("提示题"):
        result.setdefault(normalize(t["提示题"]), "未分级")
    return result


def mastery(t):
    rows = {k: dict(v) for k, v in t.get("知识点", {}).items()}
    seen = set()
    for a in t["作答"]:
        k, grade = a["考点"], a["表现"]
        r = rows.setdefault(k, {})
        q = normalize(a["题目"])
        fresh = q not in seen
        seen.add(q)
        if fresh:
            r["首答次数"] = r.get("首答次数", 0) + 1
            if grade in SOLO:
                r["首次独立"] = r.get("首次独立", 0) + 1
        if grade in WEAK:
            r["连续独立新题"] = 0
            r["状态"] = "帮助后仍不会" if grade == "仍不会" else "需要帮助"
            r["最近困难"] = a.get("卡点", a.get("失分步骤", grade))
            r["最近提示"] = a.get("提示级别", "")
        elif fresh and grade in SOLO:
            streak = r.get("连续独立新题", 0) + 1
            r["连续独立新题"] = streak
            r["状态"] = "独立做过" if streak == 1 else "独立完成新题"
            if a["环节"] == "迁移":
                r["状态"] = "迁移通过"
            elif a.get("到期复习"):
                r["状态"] = "延迟复习通过"
        if grade != "旧题回忆":
            r["最近证据"] = a["依据"]
            r["难度"] = a.get("难度", "未分级")
    for k, r in rows.items():
        r.setdefault("状态", "尚未验证")
        r.setdefault("首次独立", 0)
        r.setdefault("首答次数", 0)
        r["建议"] = STATES[r["状态"]]
        if r["状态"] == "帮助后仍不会" and r.get("前置"):
            r["建议"] += " · " + "、".join(r["前置"])
        if k in t["卡片"]:
            r["下次复习"] = t["卡片"][k]["到期"]
    return rows


def update_map(t, points):
    check(isinstance(points, dict), "知识点应为按考点名整理的对象")
    graph = t.setdefault("知识点", {})
    for k, meta in points.items():
        check(clean(k) == k and isinstance(meta, dict) and
              set(meta) <= {"前置", "易错", "验收", "权重", "来源"}, "请检查知识点字段")
        item = graph.setdefault(k, {})
        for field, value in meta.items():
            if field == "前置":
                check(isinstance(value, list), "前置需用列表")
                item[field] = list(dict.fromkeys(clean(p) for p in value))
                for p in item[field]:
                    graph.setdefault(p, {})
            else:
                item[field] = clean(value)
    done, stack = set(), set()

    def visit(k):
        check(k not in stack, "知识点前置关系不能循环")
        if k not in done:
            stack.add(k)
            for p in graph[k].get("前置", []):
                visit(p)
            stack.remove(k)
            done.add(k)
    for k in graph:
        visit(k)


def update_hints(t, patch):
    if "提示级别" in patch:
        check(patch.get("提示题") and patch["提示级别"] in LEVELS, "提示级别需与题面一起提供")
    pending = hints(t)
    if patch.get("提示题"):
        q = normalize(clean(patch["提示题"]))
        level = patch.get("提示级别", "未分级")
        order = ("未分级",) + LEVELS
        pending[q] = max(pending.get(q, "未分级"), level, key=order.index)
    if pending:
        t["提示历史"] = pending
    t["提示题"] = next(reversed(pending), "")


def due_cards(t, today):
    cards = sorted(t["卡片"].items(), key=lambda p: (p[1]["到期"], p[1]["表现"] in SOLO))
    return [(k, v) for k, v in cards if v["到期"] <= today.isoformat()]


def reviews(data, today):
    queue = []
    for name, t in data["主题"].items():
        if "模考" in t or "待批卷" in t:
            continue
        pending = t["复习考点"]
        due = due_cards(t, today)
        if pending:
            due = [(pending, t["卡片"][pending])] + [(k, c) for k, c in due if k != pending]
        for k, c in due:
            queue.append((k != pending, c["到期"], c["表现"] in SOLO, name, k))
    return sorted(queue)


def resume(data, today):
    queue = reviews(data, today)
    main = data["最近"]
    current = data["主题"].get(main, {})
    name = main if current.get("模考") or current.get("待批卷") or not queue else queue[0][3]
    out = view(data, name, today)
    if out.get("到期数") and not out.get("复习待答"):
        out.update({"阶段": 4, "阶段名": PHASES[3]})
        out.pop("引导建议", None)
        out.pop("可结束访谈", None)
    out.update({"接回主题": main, "全局待复习数": len(queue)})
    return out


def difficulties(data, names):
    groups = defaultdict(list)
    for name in names:
        t = data["主题"].get(name, blank())
        for a in t["作答"]:
            if a["表现"] in WEAK:
                key = a.get("关联基础") or a.get("卡点") or a.get("失分步骤", "未归类")
                groups[key].append({"主题": name, **a})
    return dict(sorted(groups.items(), key=lambda p: -len(p[1])))


def mock_patch(t, change):
    check(isinstance(change, dict), "检查模考操作")
    action = change.get("操作")
    paper = t.get("模考")
    if action == "开考":
        check(not paper and set(change) == {"操作", "卷名", "规则"}, "请先处理未交的试卷")
        t["模考"] = {"卷名": clean(change["卷名"]), "规则": clean(change["规则"]), "答卷": {}}
    elif action == "出题":
        check(paper and set(change) == {"操作", "题号", "题目"}, "请提供模考题号和无答案的题面")
        num, question = clean(change["题号"]), clean(change["题目"])
        questions = paper.setdefault("试题", {})
        check(num not in questions and normalize(question) not in history(t)
              and normalize(question) not in hints(t)
              and normalize(question) not in (normalize(t["待答"]), normalize(t["复习待答"]))
              and normalize(question) not in map(normalize, questions.values()), "模考请使用独立新题和新题号")
        questions[num] = question
    elif action == "作答":
        check(paper and set(change) == {"操作", "题号", "作答"}, "请只记录本题作答")
        num = clean(change["题号"])
        check(num in paper.get("试题", {}), "请核对模考题号")
        paper["答卷"][num] = clean(change["作答"])
    elif action in ("交卷", "取消"):
        check(paper and set(change) == {"操作"}, "请核对模考状态")
        del t["模考"]
        if action == "交卷":
            t["待批卷"] = paper
    else:
        raise ValueError("无效模考操作")


def render(data, notes):
    rows = ["# 学习进度", "", "最近学习 **" + show_text(data["最近"]) + "**", ""]
    for name, t in data["主题"].items():
        rows += ["## " + show_text(name), ""]
        if "阶段" in t or "复习阶段" in t:
            n = phase(t)
            rows.append(f"- **阶段**　第{n}阶段｜{PHASES[n - 1]}")
        for key in PROFILE + FIELDS[:-1]:
            value = t["背景"].get(key) or t.get(key)
            if value:
                rows.append(f"- **{key}**　{show_text(value)}")
        if data.get("格式") == 2:
            for key, value in t.get("考试", {}).items():
                rows.append(f"- **考试 · {key}**　{show_text(value)}")
            if "模考" in t or "待批卷" in t:
                rows.append("- **模考**　" + ("进行中" if "模考" in t else "已交卷，待批改"))
            if t.get("上次模考"):
                rows.append("- **上次模考**　" + show_text(t["上次模考"]))
            abilities = mastery(t)
            if abilities:
                rows += ["", "| 能力 | 目前证据 | 首次独立 / 新题 | 下一步 |", "| --- | --- | --- | --- |"]
                for k, r in abilities.items():
                    rows.append(f'| {show_text(k)} | {r["状态"]} | {r["首次独立"]} / {r["首答次数"]} | {show_text(r["建议"])} |')
        if t["卡片"]:
            rows += ["", "| 下次复习 | 考点 | 最近表现 | 间隔 |", "| --- | --- | --- | --- |"]
            for label, c in sorted(t["卡片"].items(), key=lambda i: i[1]["到期"]):
                rows.append(f'| {c["到期"]} | {show_text(label)} | {c["表现"]} | {c["天数"]} 天 |')
            rows += ["", "<details><summary>作答与错因</summary>", ""]
            for a in reversed(t["作答"]):
                rows.append("- " + " · ".join(show_text(a[k]) for k in
                            ("日期", "环节", "考点", "表现", "题目", "依据", "卡点", *EXTRA) if a.get(k)))
            rows += ["", "</details>"]
        rows.append("")
    rows += ["<details><summary>续学数据 · 请一并保留</summary>", ""]
    # Keep the machine-readable section in the same portable document.
    payload = json.dumps(data, ensure_ascii=False, indent=1)
    return "\n".join(rows) + START + payload + END + notes


def read(path):
    if not path.exists():
        return {"版本": 0, "最近": "", "主题": {}}, NOTES
    raw = path.read_text(encoding="utf-8")
    head, sep, notes = raw.partition(END)
    check(sep and START in head, "这是手写进度或文件不完整。请直接阅读原文，保留原文件。")
    data = json.loads(head.split(START, 1)[1])
    check(raw == render(data, notes), "进度正文有人工修改。请核对并保留修改，暂停自动覆盖。")
    return data, notes


def record(t, item, today):
    keys = ("考点", "题目", "环节", "表现", "依据", "复习题")
    check(isinstance(item, dict) and set(keys) <= set(item) <= set(keys + ("卡点",) + EXTRA),
          "作答需有考点、题目、环节、表现、依据、复习题，可选卡点")
    a = {k: clean(v) for k, v in item.items()}
    name, grade, stage = a["考点"], a["表现"], a["环节"]
    check(stage in STAGES and grade in SOLO + WEAK, "请检查环节或表现")
    check("提示级别" not in a or a["提示级别"] in LEVELS, "请核对作答用过的提示级别")
    q, future = normalize(a["题目"]), normalize(a["复习题"])
    past, pending = history(t), hints(t)
    check(q and future and q != future and future not in past and future not in pending and
          future not in (normalize(t["待答"]), normalize(t["复习待答"])), "复习请另换一道未见的同考点题")
    prev = t["卡片"].get(name)
    if stage == "复习":
        check(not t["复习考点"] or t["复习考点"] == name, "请核对未完成的复习题所属考点")
        check(prev, "复习请使用已有考点的原名")
        check(not t["复习待答"] or t["复习待答"] == a["题目"],
              "作答题目与复习待答不同。请保留未答题，核对本轮作答属于哪一题。")
    stamp = today.isoformat()
    if q in pending and pending[q] in LEVELS:
        a["提示级别"] = max(a.get("提示级别", LEVELS[0]), pending[q], key=LEVELS.index)
    if grade in SOLO:
        if q in pending or "提示级别" in a or any(
                x["日期"] == stamp and x["表现"] in WEAK for x in past.get(q, [])):
            grade = a["表现"] = "提示后"
        elif q in past:
            grade = a["表现"] = "旧题回忆"
    idx = min(prev["档"], len(GAPS) - 1) if prev else 0
    due = prev["到期"] if prev else stamp
    if grade in WEAK:
        idx = 0
        due = (today + timedelta(days=GAPS[0])).isoformat()
    elif stage == "复习" and due <= stamp and grade in SOLO:
        a["到期复习"] = True
        if grade == "轻松":
            idx = min(idx + 1, len(GAPS) - 1)
        due = (today + timedelta(days=GAPS[idx])).isoformat()
    elif not prev:
        due = (today + timedelta(days=GAPS[0])).isoformat()
    # 普通新题和旧题回忆都不能静默替代一次已到期的独立复习。
    result = prev["表现"] if prev and grade == "旧题回忆" else grade
    t["卡片"][name] = {"表现": result, "档": idx, "天数": GAPS[idx], "到期": due, "复习题": a.pop("复习题")}
    a["日期"] = stamp
    t["作答"].append(a)
    if stage == "复习":
        t["复习待答"] = ""
        t["复习考点"] = ""
    elif stage != "模考" and t["待答"] == a["题目"]:
        t["待答"] = ""
    if q in pending:
        pending.pop(q)
        t["提示历史"] = pending
        t["提示题"] = ""


def update(data, patch, today):
    allowed = {"版本", "主题", "背景", "作答", "复习考点", "提示级别", "考试", "知识点",
               "插入复习", "模考", "批卷", "阶段", "复习阶段", *FIELDS}
    check(isinstance(patch, dict) and set(patch) <= allowed, "请检查保存字段")
    check(patch.get("版本") == data["版本"], "进度已变化。请重新 show 并核对，勿重复记录。")
    name = clean(patch.get("主题", ""))
    t = data["主题"].setdefault(name, blank())
    profile = patch.get("背景", {})
    check(isinstance(profile, dict) and set(profile) <= set(PROFILE), "请检查背景字段")
    if "场景" in profile:
        check(profile["场景"] in PATHS, "请核对学习场景")
    for field in ("阶段", "复习阶段"):
        if field in patch:
            n = patch[field]
            check(type(n) is int and 1 <= n <= len(PHASES), "阶段须为 1 至 5 的整数")
            t[field] = n
    t["背景"].update({k: clean(v) for k, v in profile.items()})
    if "考试" in patch:
        exam = patch["考试"]
        check(isinstance(exam, dict) and set(exam) <= set(EXAM), "请检查考试字段")
        t.setdefault("考试", {}).update({k: clean(v) for k, v in exam.items()})
    if "知识点" in patch:
        update_map(t, patch["知识点"])
    if "模考" in t or "模考" in patch:
        check(set(patch) == {"版本", "主题", "模考"} and "待批卷" not in t, "模考期间仅收答卷，交卷后再讲评")
        mock_patch(t, patch["模考"])
    elif "待批卷" in t or "批卷" in patch:
        check(set(patch) == {"版本", "主题", "批卷"}, "请先批改已交试卷")
        report = patch["批卷"]
        paper = t.get("待批卷")
        check(paper and isinstance(report, dict) and set(report) == {"总结", "记录"} and
              isinstance(report["记录"], list) and "作答" not in patch, "请先交卷，再一次录入批改结果")
        ids = set()
        for a in report["记录"]:
            check(isinstance(a, dict) and a.get("环节") == "模考" and a.get("题号") in paper["答卷"]
                  and a["题号"] not in ids, "模考记录需对应唯一的已答题号")
            check(a.get("题目") == paper["试题"][a["题号"]], "题面与已交试卷不符")
            ids.add(a["题号"])
            record(t, a, today)
        check(ids == set(paper["答卷"]), "须核对全部已答题号，未作答不计入学习证据")
        t["上次模考"] = paper["卷名"] + " · " + clean(report["总结"])
        del t["待批卷"]
    elif "作答" in patch:
        check(isinstance(patch["作答"], dict) and patch["作答"].get("环节") != "模考", "模考作答通过批卷录入")
        record(t, patch["作答"], today)
    update_hints(t, patch)
    if patch.get("复习待答") and patch["复习待答"] != t["复习待答"]:
        candidate = normalize(clean(patch["复习待答"]))
        check(candidate not in history(t) and candidate != normalize(t["待答"]), "复习请出未见过的新题")
    if patch.get("复习待答"):
        candidates = [k for k, v in t["卡片"].items() if v["复习题"] == patch["复习待答"]]
        key = patch.get("复习考点") or (candidates[0] if len(candidates) == 1 else t["复习考点"])
        check(key in t["卡片"], "新编的复习待答题请带上已有复习考点名")
        t["复习考点"] = key
    elif "复习待答" in patch:
        t["复习考点"] = ""
    elif "复习考点" in patch:
        raise ValueError("复习考点请与复习待答一并提供")
    for key in FIELDS:
        if key in patch and key != "提示题":
            t[key] = clean(patch[key], empty=True)
    if not t["复习待答"]:
        check("复习阶段" not in patch, "复习阶段仅用于未完成的复习")
        t.pop("复习阶段", None)
    elif "复习阶段" not in patch and patch.get("复习待答"):
        t["复习阶段"] = 4
    data["格式"] = 2
    if patch.get("插入复习"):
        check(data["最近"] and (t["复习待答"] or patch.get("作答", {}).get("环节") == "复习"),
              "跨主题插入时需有复习待答或复习作答")
    else:
        data["最近"] = name
    data["版本"] += 1


def view(data, name, today, errors=False):
    name = name or data["最近"]
    t = data["主题"].get(name, blank())
    out = {"版本": data["版本"], "今天": today.isoformat(), "已有主题": list(data["主题"]),
           "主题": name}
    if errors:
        out["待核查的困难"] = difficulties(data, [name])
        return out
    n = phase(t)
    out.update({"阶段": n, "阶段名": PHASES[n - 1]})
    if t.get("模考"):
        return {**out, "模考": t["模考"], "先接哪一题": "", "状态": "仅收答卷"}
    if t.get("待批卷"):
        return {**out, "待批卷": t["待批卷"], "先接哪一题": "", "状态": "交卷后批改"}
    if n == 1 and not t["复习待答"] and not t["待答"]:
        question = intake(t)
        if question:
            out["引导建议"] = question
        else:
            out["可结束访谈"] = True
    out.update({"考试": t.get("考试", {}), "能力": mastery(t), "未完提示": hints(t),
                "上次模考": t.get("上次模考", "")})
    out.update({k: t[k] for k in ("背景", "复习考点", *FIELDS)})
    out["上次作答"] = t["作答"][-1] if t["作答"] else None
    out["考点"] = list(t["卡片"])
    cards = sorted(t["卡片"].items(), key=lambda p: (p[1]["到期"], p[1]["表现"] in SOLO))
    due = [(n, c) for n, c in cards if c["到期"] <= today.isoformat()]
    out["到期数"] = len(due)
    if cards:
        out["下次复习日"] = cards[0][1]["到期"]
    if due:
        out["首个到期考点"] = due[0][0]
    out["先接哪一题"] = t["复习待答"] or (due[0][1]["复习题"] if due else "") or t["待答"]
    if due and not t["复习待答"]:
        key = normalize(out["先接哪一题"])
        if key in history(t) or key in hints(t) or key == normalize(t["待答"]):
            out["先接哪一题"] = ""
            out["需换新题"] = due[0][0]
    return out


def save(path, patch, today):
    # Serialize writers on POSIX, then replace the whole document atomically.
    fd = None
    try:
        if os.name == "posix":
            import fcntl
            fd = os.open(str(path.parent), os.O_RDONLY)
            fcntl.flock(fd, fcntl.LOCK_EX)
        data, notes = read(path)
        update(data, patch, today)
        content = render(data, notes)
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                prefix=path.name + ".", delete=False) as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(f.name, path)
        return data
    finally:
        if fd is not None:
            os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("show", "resume", "errors", "save"), nargs="?", default="show")
    parser.add_argument("topic", nargs="?")
    parser.add_argument("--all", action="store_true", help="仅 errors，跨主题排查")
    parser.add_argument("--brief", action="store_true", help="只返回当前接续所需的考点与提示")
    args = parser.parse_args()
    check(not (args.brief and args.action == "errors"), "复盘请用 errors，不加 --brief")
    check(not args.all or (args.action == "errors" and not args.topic), "--all 仅用于 errors 且不带主题")
    check(args.action != "resume" or not args.topic, "指定主题请用 show")
    today = date.today()
    if args.action == "save":
        check(not args.topic, "保存时主题放在 JSON 内")
        data = save(FILE, json.loads(sys.stdin.buffer.read().decode("utf-8")), today)
    else:
        data, _ = read(FILE)
    if args.action == "resume":
        result = resume(data, today)
    elif args.all:
        result = {"版本": data["版本"], "待核查的困难": difficulties(data, data["主题"])}
    else:
        result = view(data, args.topic, today, args.action == "errors")
    if FILE.exists() and "手动续学" in FILE.read_text(encoding="utf-8").partition(END)[2]:
        result["检查笔记"] = "先查看文末的手动续学记录是否已接续"
    if args.brief:
        result = brief(result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, IndexError) as exc:
        sys.exit("未能读写学习进度，请保留原文件并检查。" + str(exc))
