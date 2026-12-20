from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "xissite" / "static"
SOURCE_GLOBS = ["xissite/templates/**/*.html", "xissite/static/css/*.css",
                "xissite/static/js/*.js", "xissite/*.py"]


def test_every_static_file_is_referenced():
    """Every file under xissite/static is named by a template, stylesheet,
    script or module other than itself. Keeps dead assets from piling up."""
    sources = {p: p.read_text(encoding="utf-8", errors="ignore")
               for g in SOURCE_GLOBS for p in ROOT.glob(g)}
    unreferenced = sorted(
        f.relative_to(STATIC).as_posix()
        for f in STATIC.rglob("*")
        if f.is_file() and not any(f.name in text for p, text in sources.items() if p != f)
    )
    assert unreferenced == []
