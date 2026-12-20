from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_GLOBS = ["xissite/templates/**/*.html", "xissite/static/css/*.css",
              "xissite/static/js/*.js", "xissite/*.py"]
EM_DASHES = ("\u2014", "&mdash;", "&#8212;", "\\u2014", "\\2014")


def test_site_text_has_no_em_dashes():
    """The owner does not want em dashes anywhere on the site, including
    CSS content, scripts and the HTML emails built in email_templates.py."""
    hits = sorted(
        f"{p.relative_to(ROOT).as_posix()}:{n}"
        for g in SITE_GLOBS for p in ROOT.glob(g)
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1)
        if any(d in line for d in EM_DASHES)
    )
    assert hits == []
