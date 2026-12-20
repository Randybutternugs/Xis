import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT_GLOBS = ["*.md", "docs/**/*.md", "admin_panel/*.md",
              "xissite/**/*.py", "admin_panel/**/*.py", "tests/*.py"]
# Written as git-show syntax (<rev>^:path), a path points into history on purpose.
DOC_PATH = re.compile(r"(?<![:\w/])docs/[\w./-]+\.(?:md|html)")


def test_docs_paths_named_in_the_repo_exist():
    """Every docs/ file named in code or Markdown is still in the tree, so a
    reader following a pointer never lands on a deleted file."""
    missing = sorted({
        f"{p.relative_to(ROOT).as_posix()}: {m}"
        for g in TEXT_GLOBS for p in ROOT.glob(g)
        for m in DOC_PATH.findall(p.read_text(encoding="utf-8", errors="ignore"))
        if not (ROOT / m).exists()
    })
    assert missing == []
