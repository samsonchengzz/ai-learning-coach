"""Read an exported study-guide v1 summary without changing chat progress."""
import argparse
import json
from pathlib import Path


def summarize(export, key):
    data = export.get("report", export)
    if data.get("kind") != "study-guide-report" or data.get("v") != 1:
        raise ValueError("需要 study-guide v1 报告")
    if not key or data.get("key") != key:
        raise ValueError("课程或考试标识不符")
    practice = data.get("practice") or {}
    lectures = {}
    for unit, row in practice.get("byLecture", {}).items():
        n, s = row["answered"], row["firstScore"]
        if not 0 <= s <= n:
            raise ValueError("首答分数超出范围")
        lectures[unit] = {"已答": n, "首答得分": s, "首答得分率": round(s/n, 4) if n else None}
    mock = data.get("mock") or {}
    last = mock.get("last") or {}
    return {"标识": key, "分讲": lectures,
            "首次错题": [{"题号": x["id"], "讲次": x.get("lec"), "已改对": x.get("redoneRight")}
                       for x in practice.get("missed", [])],
            "简答失分": {x["id"]: x["missedSteps"] for x in data.get("shortAnswer", [])
                         if x.get("missedSteps")},
            "模考错题": [x["id"] for x in last.get("wrong", [])],
            "不确定但答对": last.get("flaggedButRight", [])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--key", required=True)
    args = parser.parse_args()
    try:
        source = json.loads(args.file.read_text(encoding="utf-8-sig"))
        print(json.dumps(summarize(source, args.key), ensure_ascii=False, indent=2))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        parser.error("无法核对报告，请保留原文件。" + str(exc))
