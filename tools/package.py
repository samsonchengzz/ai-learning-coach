"""Build a public ZIP from an explicit file list. Never enumerate learner data."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
NAME = "ai-learning-coach"
SKILL = ".agents/skills/active-learning-coach/"
VENDOR = SKILL + "vendor/study-guide/"
FILES = sorted([
    "README.md", "AGENTS.md", "CLAUDE.md", ".gitignore", ".codex/config.toml",
    "tools/package.py",
    *(".codex/agents/" + name + ".toml" for name in
      ("course_analyst", "assessment_designer", "error_diagnostician")),
    *(SKILL + path for path in
      ("SKILL.md", "agents/openai.yaml", "scripts/coach.py", "scripts/report.py")),
    *(SKILL + "references/" + name + ".md" for name in
      ("assessment", "exam", "intake", "progress", "team")),
    *(VENDOR + path for path in (
        "LICENSE", "assets/engine.js", "assets/page.css",
        "references/content-standard.md", "references/data-format.md", "references/question-bank.md",
        "scripts/build.py", "scripts/count_exam.py", "scripts/extract_pptx.py")),
    *(VENDOR + "examples/demo/" + path for path in (
        "course.json", "mock.json", "practice.json", "short.json", "sections/00-hero.html",
        "sections/10-l1.html", "sections/20-l2.html", "sections/30-l3.html", "sections/90-traps.html")),
    *("tests/test_" + name + ".py" for name in
      ("intake", "team", "workflow", "upgrade", "portable")),
])
PRIVATE = re.compile(
    r"(?i)(?:[/\\](?:users|home)[/\\][^/\\\s]+|[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}"
    r"|sk-[a-z0-9_-]{22,}|gh[pousr]_[a-z0-9]{26,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)


def build(root=ROOT):
    root = root.resolve()
    data = {}
    for path in FILES:
        p = root / path
        if path in data or p.resolve() != p or not p.is_file():
            raise ValueError(f"Unexpected, missing or linked file: {path}")
        content = p.read_bytes()
        if PRIVATE.search(content.decode("utf-8")):
            raise ValueError(f"Review possible private content in {path}")
        data[path] = content
    dest = root / "dist"
    archive = dest / (NAME + ".zip")
    checksum = dest / "SHA256SUMS.txt"
    for target in (dest, archive, checksum):
        if target.is_symlink():
            raise ValueError(f"Refusing a linked destination: {target.name}")
    dest.mkdir(exist_ok=True)
    with ZipFile(archive, "w") as out:
        for path, content in data.items():
            entry = ZipInfo(f"{NAME}/{path}")
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            out.writestr(entry, content, compress_type=ZIP_DEFLATED, compresslevel=9)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksum.write_bytes(f"{digest}  {archive.name}\n".encode())
    return archive


if __name__ == "__main__":
    print(build())
