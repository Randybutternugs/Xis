# Repo hygiene cleanup: design

Date: 2026-12-20. Status: awaiting approval. Size: small change (all decisions made in conversation), about ten commits in two stages.

## Why

Make TullSite cheaper and less confusing for coding agents (and people) to work in. Today an agent that reads the repo pays for dead CSS, finished plans, unused vendor files and two out-of-date file trees, and has no `CLAUDE.md` telling it what matters. Two side benefits: smaller App Engine uploads and a much lighter About page.

## Goals

- Remove tracked files nothing uses: 139 tracked files down to about 112.
- Cut `xissite/static/css/main.css` from about 4,160 lines to about 2,850 by removing styles for deleted pages.
- Stop uploading `tests/`, `docs/`, Markdown and example files to App Engine.
- One accurate file tree in the docs, and a `CLAUDE.md` that tells an agent where things are and what to skip.
- Shrink the About page photo from 4.4 MB to under 400 KB.

## Non-goals

- Renaming the `xissite` package (the App Engine project id `xissite-355821` and every import use it).
- Rewriting git history to purge the old 8.5 MB `xissite/map.osm` blob.
- Regrouping `main.css` by page (option C below; possible later job).
- Touching `admin_panel/` beyond one wrong comment. The owner still uses it on ARCS.
- Removing `sell-*` styles. They stay until `/sell` is rebuilt.
- Removing other unused-looking classes outside the two dead sections (some are built dynamically; the rest are small).
- Fixing the pre-existing test isolation issue below.
- Updating `docs/architecture/xis-architecture-map.html` (kept as a snapshot as of 2026-09-20).
- Touching the local `tullhydro.db`.

## Anti-goals (failure even if it "works")

- Any visible change to a public page other than the About photo being re-encoded.
- Deploying a stale tree, or deploying the `app.yaml.example` placeholders over live secrets.
- Printing secret values anywhere (terminal output, commits, logs).
- Breaking the admin panel or the API contract test.
- Production running a commit that is not on GitHub `main` (the other machine would roll it back on its next deploy).

## Constraints

- One commit per change. Deploy after each commit that changes a file App Engine uploads. Commits are ordered so docs-only commits come after `.gcloudignore` stops uploading docs.
- Deploy procedure (this PC has no `app.yaml`): fetch and confirm local `main` equals `origin/main`; push the commit to `origin main`; build a temporary `app.yaml` from `app.yaml.example`, filling `env_variables` from the serving version (`gcloud app versions describe <serving version> --format=json`), copying every live variable including ones the example lacks such as `UNDER_CONSTRUCTION`, never printing values; `gcloud app deploy`; delete `app.yaml`; check the live site responds.
- No em dashes in any new or edited text.
- Use system Python (3.12). The `xisenv/` venv is broken.

## Approaches considered

- **A. Two stages, low risk first (picked).** Stage 1 is changes that cannot affect how the site looks. Stage 2 is changes a visitor could notice, each proven by before/after screenshots. Picked because the risky part gets evidence and the safe part moves fast.
- **B. Agent-facing changes only.** `CLAUDE.md`, skip list, docs and ignore-file fixes; no site files touched. Rejected: leaves the 23k-token CSS file with a dead third and 2.3 MB of unused assets.
- **C. A plus regrouping `main.css` by page.** Rejected for now: touches every line of the largest file, making the diff unreviewable. A already cuts the file by a third.
- Dropped early: one big sweep with a single deploy. Conflicts with the owner's commit-per-change rule and makes a bad deploy hard to trace.

## Step 0: preparation (no commit)

1. Install the pinned dependencies into system Python: `python -m pip install -r requirements.txt -r admin_panel/requirements.txt`. Today `user-agents` is missing and SQLAlchemy is 2.0.23 instead of 2.0.54, which causes 2 failures and 10 errors in `tests/`.
2. Baseline: `python -m pytest tests/ -q` and `python -m pytest admin_panel/tests/ -q`, run **separately**. Known pre-existing issue: run together, `admin_panel/tests/test_passthrough.py::test_bearer_header_sent` fails; it passes alone. Not in scope.
3. "Before" screenshots, served locally with `UNDER_CONSTRUCTION=false`: `/`, `/about`, `/contact`, `/sell`, `/login`, `/success`, `/cancel`, plus the under-construction page (default setting). Two widths: 390x844 and 1440x900. Only `base.html` loads `main.css`, so `/admin` and `/ops` are unaffected and need no screenshots.

## Stage 1: changes that cannot affect how the site looks

| # | Commit | Deploy |
|---|---|---|
| 1 | **Tidy deploy and ignore config.** `.gcloudignore`: keep the pending local-folder lines (`xisenv/`, `.playwright-mcp/`, `.superpowers/`) and add `tests/`, `docs/`, `*.md`, `*.example`, `setup_credentials.py`. Comment fixes: `requirements.txt` "(for Mailgun)" becomes Postmark; `admin_panel/requirements.txt` points at the root `requirements.txt`; `.gitignore` drops the SQLAlchemy 2.0.23 claim and keeps the `.venv-admin/` entry. Verify with `gcloud meta list-files-for-upload` and run `admin_panel/tests/test_entrypoint.py`, which reads `.gcloudignore`. | Yes |
| 2 | **Remove unused static assets.** Delete: root `Rhombus sprout.svg` (duplicate); `xissite/static/scripts/` (Flickity); fonts `HelveticaNeueLTPro-Md.eot`, `.svg`, `.ttf`; icons `backarrow`, `cancel`, `check`, `databaseicon`, `door`, `facebook`, `feedback`, `piechart`, `search`, `twitter` (.svg); images `white.svg`, `fill SS.png`. Move out of the repo to `C:\Users\adoni\Desktop\TullSite-assets\`, then remove from git: `images/Tull.PNG`, `images/Schematic.png`, `fonts/HelveticaNeueLTPro-Md.otf`. | Yes |
| 3 | **Remove `seed_users.py`** (one-time March script that wipes all users) and its line in the README tree. | Yes |
| 4 | **Remove finished specs and plans:** the six files under `docs/superpowers/` dated 2026-03 and 2026-09. | No |
| 5 | **Merge README and management guide duplication.** README keeps: overview, a single Quick Start (merging today's Quick Start and Local Development), docs links (adding `CLAUDE.md`), management scripts, admin tools, the one project tree, routes, auth, design system. Its tree is corrected: root `TullSite/`, adds `ops_api.py`, `apiutil.py`, `static/js/ops.js`, `under_construction.html`, drops the model count. README's two deployment sections become one link to the guide. The guide drops its Quick Start and File Reference (linking to README) and gains README's "Testing Stripe Payments" if not already covered. | No |
| 6 | **Add `CLAUDE.md`** (about 40 lines), outline below. | No |

Local-only cleanup, no commit (all ignored by git): delete `xissite/vars.env` (stale: Stripe and Postmark values are placeholders; its two real-looking keys are March local-dev values; the app never loads it), `.playwright-mcp/`, `.superpowers/`, `.pytest_cache/`, every `__pycache__/`, and `xisenv/`.

### `CLAUDE.md` outline

- What TullSite is: Flask site on App Engine; `xissite/` is the app package (name kept for the App Engine project id); public pages, employee `/ops`, `/api/admin` used by TullOps and the panel.
- One line per top-level file and folder.
- Two admin UIs, both current: `/admin` (login, reachable anywhere) and `admin_panel/` (ARCS LAN, no auth, never deployed). `tests/test_panel_contract.py` pins both to the API: change an API field, update both.
- How to run: local server, and the two test suites run separately.
- Deploy notes: `app.yaml` is gitignored; never deploy the example; build it from the live version; push before deploying. Details in `MANAGEMENT_GUIDE.md`.
- Skip when reading: `docs/architecture/*.html` (human-facing snapshot as of 2026-09-20), `static/fonts/`, images.
- Conventions: no em dashes in site-facing text; one commit per change; finished specs and plans under `docs/superpowers/` are removed once the work ships (recover from git history).
- Removed in the 2026-12 cleanup: short list with the commit hash to recover each group from.

## Stage 2: changes a visitor could notice

Each commit: take "after" screenshots of the same pages and widths, compare with the "before" set, run both test suites, then commit and deploy.

| # | Commit | Expected screenshot result | Deploy |
|---|---|---|---|
| 7 | **Prune `main.css`.** Delete "DATABASE PAGES" mobile (about lines 957 to 1596) and "DATABASE PAGES - DESKTOP" (about lines 2957 to 3606). Delete Flickity-only rules: `.flickity-page-dots*`, `.gallery`, `.gallery-cell`, `.is-selected`. Keep all `sell-*` rules. Shared names inside the dead sections (`.header-logo`, `.arrow`, `.detail-label`, `.detail-value`, `.active`) were checked: every one is scoped under a dead parent class, so live pages are not affected. | Identical | Yes |
| 8 | **Re-encode the About photo.** `TullTower_Electronics_running_2.png` (4.4 MB, 1206x1603, fully opaque) becomes `.webp`, same dimensions, under 400 KB, visually indistinguishable at display size; update `about.html`; remove the PNG. | Same at a glance | Yes |
| 9 | **Rename `splashdemo.png` to `splashdemo.jpg`** (it is a JPEG; bytes unchanged) and update `home.html`. | Identical | Yes |
| 10 | **Remove this cleanup's own spec and plan**, per the convention in `CLAUDE.md`. | n/a | No |

After each deploy: the live site returns 200 on `/`, and a changed asset URL returns 200 (deleted asset URLs returning 404 is expected).

## Calls made without asking (owner may override)

- "Archive" means removed from the working tree, recoverable from git history; brand source files go to `C:\Users\adoni\Desktop\TullSite-assets\`.
- Delete `seed_users.py` and `xissite/vars.env` (reasons above).
- Keep `sell-*` CSS; leave `tullhydro.db` and git history alone.
- WebP for the About photo (opaque image, every current browser supports it).
- Config comment fixes ride with the `.gcloudignore` commit, to save a deploy.
- Push each commit to GitHub `main` before deploying it.

## Left to the builder

- Exact WebP quality setting (within the size and look targets).
- Screenshot tooling and comparison method.
- Wording of `CLAUDE.md`, README and guide edits, within the outlines above.
- Commit messages.
