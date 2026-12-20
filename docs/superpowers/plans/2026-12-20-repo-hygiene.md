# Repo Hygiene Cleanup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Remove dead files, styles and docs from TullSite, add a `CLAUDE.md`, and shrink deploy uploads, without any visible change to the site except a lighter About photo.

**Architecture:** Two stages. Stage 1 (Tasks 2 to 7) cannot change rendering. Stage 2 (Tasks 8 to 10) can, so each of those tasks is proven by a before/after screenshot comparison. Every commit that changes uploaded files is pushed and deployed with the shared Deploy Procedure below.

**Tech Stack:** Flask app on Google App Engine (python312), system Python 3.12, pytest, Playwright for Python (installed), Pillow with WebP (installed), gcloud SDK 557 (project `xissite-355821`).

**Spec:** `docs/superpowers/specs/2026-12-20-repo-hygiene-design.md`

## Global Constraints

- Use system `python` (3.12). Never use `xisenv/`.
- Run the suites separately: `python -m pytest tests/ -q` and `python -m pytest admin_panel/tests/ -q`. Running them together makes `test_passthrough.py::test_bearer_header_sent` fail; that is pre-existing and out of scope.
- One commit per task unless the task says otherwise. Every commit message ends with these two lines:
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
  `Claude-Session: https://claude.ai/code/session_018CFEVHkY2X8jwrUPFUtqkw`
- Deploy (Deploy Procedure below) after Tasks 2, 3, 4, 8, 9, 10. No deploy after 5, 6, 7, 11.
- Never print a secret value. Never commit `app.yaml`.
- No em dashes in new text. `README.md`, `MANAGEMENT_GUIDE.md` and `CLAUDE.md` end with zero em dashes.
- Do not touch `admin_panel/` except the comment in `admin_panel/requirements.txt`. Do not touch any `sell-*` CSS rule.
- Brand source destination (outside the repo): `C:\Users\adoni\Desktop\TullSite-assets\`.
- Scratch folder for tooling and screenshots (never in the repo): in every shell, `export H=C:/Users/adoni/AppData/Local/Temp/claude/s/880831939000/scratchpad/hygiene && mkdir -p $H`. If the scratch folder was cleared (reboot), recreate `$H/before/` from the commit before Task 8 in a temporary `git worktree`.
- Live URL: `https://xissite-355821.ue.r.appspot.com`. The live env has no `UNDER_CONSTRUCTION` variable, so the gate is on and `/` serves `<title>Tull Hydroponics | Under Construction</title>`. That must stay true after every deploy.

## Review Focus

1. **Deploying placeholders or a stale tree.** A deploy must never ship `REPLACE_WITH_...` values or code older than `origin/main`. Pinned in Deploy Procedure steps D1 and D3.
2. **`.gcloudignore` excluding a runtime file.** `main.py`, `requirements.txt` and `xissite/` must still upload. Pinned in Task 2 Step 3.
3. **Under-construction gate flipping on the live site.** `/` must still show the construction title after each deploy. Pinned in D6.
4. **A secret printed or `app.yaml` left behind.** Only key names may be printed, and `app.yaml` must be gone after every deploy, even a failed one. Pinned in D3 and D5.
5. **A removed asset still referenced somewhere.** Every live page must still load all its assets. Pinned by `tests/test_static_assets.py` (Task 3) and the screenshot comparisons (Tasks 8 to 10).

## Shared: Deploy Procedure

- **D1.** Run `git fetch origin && git status -sb`. The first line must show `ahead` and must not show `behind`. If it shows `behind`, stop: run `git pull --rebase origin main`, re-run both suites, then restart at D1.
- **D2.** Run `git push origin main`.
- **D3.** Run `python $H/build_app_yaml.py app.yaml.example app.yaml`. The script:
  - gets the serving version id with `gcloud app versions list --service default --filter="traffic_split>0" --format="value(id)"`;
  - reads `envVariables` from `gcloud app versions describe <id> --service default --format=json`;
  - writes `app.yaml` as the example text verbatim, except that the whole `env_variables:` block (up to `automatic_scaling:`) is replaced by every live key, with each value written as `json.dumps(value)` (valid YAML double-quoted);
  - exits non-zero if any written value contains `REPLACE_WITH`, or if the written key set differs from the live key set;
  - prints only the version id and the sorted key names.
- **D4.** Run `gcloud app deploy app.yaml --quiet` from the repo root.
- **D5.** Always, whether D4 succeeded or failed: `rm -f app.yaml`. Then `test ! -f app.yaml`, and `git status --short` must not list `app.yaml`.
- **D6.** Verify:
  - `gcloud app versions list --service default --filter="traffic_split>0" --format="value(id)"` shows a new id;
  - `curl -s -o /dev/null -w "%{http_code}" https://xissite-355821.ue.r.appspot.com/` prints `200`;
  - `curl -s https://xissite-355821.ue.r.appspot.com/ | grep -c "Under Construction</title>"` prints `1`;
  - the task's own URL checks pass.

## Shared: Screenshot Check

Two scripts in `$H`. They are tooling and are never committed.

- `shoot.py <outdir>`:
  - Sets `DATABASE_URL=sqlite:///$H/shots.db` before importing `xissite`.
  - Serves `create_app()` with `werkzeug.serving.make_server` on 127.0.0.1 in a background thread: once with `UNDER_CONSTRUCTION=false` and once with `UNDER_CONSTRUCTION=true`. `UNDER_CONSTRUCTION` is read inside `create_app`, so set it before each call. Separate processes are also fine.
  - Uses Playwright Chromium at viewports 390x844 and 1440x900.
  - With the gate off, it shoots `/`, `/about`, `/contact`, `/sell`, `/login`, `/success`, `/cancel` as `home`, `about`, `contact`, `sell`, `login`, `success`, `cancel`. With the gate on, it shoots `/` as `construction`.
  - Before each shot it waits for `document.fonts.ready`. If `#transitionScreen` exists, it also waits for `#transitionScreen.hidden` (it hides 400 ms after load).
  - Takes full-page shots with `animations="disabled"`, saved as `<outdir>/<name>-<width>.png`: 16 files.
  - Shoots well inside 10 s: `/success` and `/cancel` meta-refresh to `/` after 12 s and 10 s.
- `compare.py <dirA> <dirB>`: for each PNG in `dirA`, it compares the same name in `dirB` and prints `name  size-match  differing-pixel-count`, using `PIL.ImageChops.difference(...).getbbox()` and a pixel count. It exits 0 only if every count is 0 and every size matches.

---

### Task 1: Preparation (dependencies, baseline, screenshot tooling)

**Files:**
- Create: `$H/shoot.py`, `$H/compare.py`, `$H/build_app_yaml.py` (scratch only)

**Interfaces:**
- Produces: `$H/before/` (16 PNGs, the reference for Tasks 8 to 10); the three scripts, used by every later task.

- [ ] **Step 1:** `python -m pip install -r requirements.txt -r admin_panel/requirements.txt`. Then `python -m pip show user-agents SQLAlchemy | grep Version` should show `user-agents 2.2.0` and `SQLAlchemy 2.0.54`.
- [ ] **Step 2:** `python -m pytest tests/ -q`. Expected: all pass, 0 errors (before Step 1 this gave 2 failed, 10 errors from the missing `user-agents`).
- [ ] **Step 3:** `python -m pytest admin_panel/tests/ -q`. Expected: `76 passed`.
- [ ] **Step 4:** Write `shoot.py` and `compare.py` as specified in Screenshot Check.
- [ ] **Step 5:** `python $H/shoot.py $H/before`, then `python $H/shoot.py $H/before2`, then `python $H/compare.py $H/before $H/before2`. Expected: 16 rows, all `0`, exit 0. If anything differs, find the source of nondeterminism before going on; Tasks 8 and 10 depend on exact matches.
- [ ] **Step 6:** Write `build_app_yaml.py` as specified in D3. Run it with output `$H/app.yaml.dryrun`. Expected: the key list prints and no values appear. Then `grep -c REPLACE_WITH $H/app.yaml.dryrun` prints `0`. Then `rm $H/app.yaml.dryrun`.

No commit.

### Task 2: Tidy deploy and ignore config (spec commit 1)

**Files:**
- Modify: `.gcloudignore` (pending local edit plus additions), `requirements.txt:24`, `admin_panel/requirements.txt:2`, `.gitignore:93-95`

- [ ] **Step 1:** Edit `.gcloudignore`. Keep the pending lines `xisenv/`, `.playwright-mcp/`, `.superpowers/`. Add a commented group excluding `tests/`, `docs/`, `*.md`, `*.example`, `setup_credentials.py`.
- [ ] **Step 2:** Comment fixes:
  - `requirements.txt`: `# HTTP Requests (for Mailgun)` becomes `# HTTP requests (Postmark email API)`.
  - `admin_panel/requirements.txt` line 2 points at the root `requirements.txt`, and the em dash on line 1 is removed.
  - `.gitignore`: replace the two-line SQLAlchemy 2.0.23 comment above `.venv-admin/` with `# Optional separate venv for admin_panel work`, and keep the entry.
- [ ] **Step 3:** Run `gcloud meta list-files-for-upload > $H/upload.txt`.
  - Expected: `grep -cE "^(tests|docs|admin_panel|xisenv|\.playwright-mcp|\.superpowers)[/\\]|\.md$|\.example$|setup_credentials\.py" $H/upload.txt` prints `0`.
  - Expected: `grep -cE "^(main\.py|requirements\.txt)$" $H/upload.txt` prints `2`.
  - Expected: `grep -c "^xissite" $H/upload.txt` is greater than 50.
- [ ] **Step 4:** Run both suites. Expected: as in Task 1 (`admin_panel/tests/test_entrypoint.py` reads `.gcloudignore`).
- [ ] **Step 5:** Commit `.gcloudignore requirements.txt admin_panel/requirements.txt .gitignore` with the message `chore: stop uploading tests, docs and examples to App Engine; fix stale comments`.
- [ ] **Step 6:** Deploy Procedure. Task check: `curl -s -o /dev/null -w "%{http_code}" https://xissite-355821.ue.r.appspot.com/static/images/Tulllogo.svg` prints `200`.

### Task 3: Remove unused static assets (spec commit 2)

**Files:**
- Create: `tests/test_static_assets.py`
- Delete: `Rhombus sprout.svg` (repo root); `xissite/static/scripts/flickity.pkgd.min.js`; `xissite/static/scripts/flickity.min.css`; `xissite/static/fonts/HelveticaNeueLTPro-Md.eot`; `.svg`; `.ttf`; `xissite/static/icons/{backarrow,cancel,check,databaseicon,door,facebook,feedback,piechart,search,twitter}.svg`; `xissite/static/images/white.svg`; `xissite/static/images/fill SS.png`
- Move out of the repo, then delete: `xissite/static/images/Tull.PNG`, `xissite/static/images/Schematic.png`, `xissite/static/fonts/HelveticaNeueLTPro-Md.otf`

**Interfaces:**
- Produces: `tests/test_static_assets.py::test_every_static_file_is_referenced`, which Tasks 8 to 10 must keep passing. Also commit hash `H3` (`git log -1 --format=%h`), used by Task 7.

- [ ] **Step 1: Write the failing test** in `tests/test_static_assets.py`:

```python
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
```

- [ ] **Step 2:** `python -m pytest tests/test_static_assets.py -q`. Expected: FAIL, listing exactly the 20 files in this task's Delete and Move lists that sit under `xissite/static/`.
- [ ] **Step 3:** Run `mkdir -p /c/Users/adoni/Desktop/TullSite-assets` and copy the three move files there. Confirm each copy's byte size matches its original.
- [ ] **Step 4:** `git rm` every file in the Delete and Move lists. `xissite/static/scripts/` is now gone.
- [ ] **Step 5:** `python -m pytest tests/test_static_assets.py -q`. Expected: PASS. Then run both suites; expected as in Task 1.
- [ ] **Step 6:** Commit the deletions plus `tests/test_static_assets.py` with the message `chore: remove unused static assets; brand sources moved out of repo; guard test`.
- [ ] **Step 7:** Deploy Procedure. Task checks: `/static/scripts/flickity.pkgd.min.js` returns `404`, and `/static/images/No_fill_SS.png` returns `200`.

### Task 4: Remove `seed_users.py` (spec commit 3)

**Files:**
- Delete: `seed_users.py`
- Modify: `README.md` (the `seed_users.py` line in the project tree)

**Interfaces:**
- Produces: commit hash `H4`, used by Task 7.

- [ ] **Step 1:** `grep -rn seed_users --exclude-dir=xisenv --exclude-dir=.git --include=*.py --include=*.md --include=*.html . | grep -v "^./docs/superpowers"` shows only `README.md`.
- [ ] **Step 2:** `git rm seed_users.py`, and delete its README line.
- [ ] **Step 3:** Run both suites. Expected as in Task 1.
- [ ] **Step 4:** Commit with the message `chore: remove one-time seed_users.py`.
- [ ] **Step 5:** Deploy Procedure. No extra task checks.

### Task 5: Remove finished specs and plans; local cleanup (spec commit 4)

**Files:**
- Delete: the six files under `docs/superpowers/` dated 2026-03-27, 2026-03-29 and 2026-09-20. Keep both `2026-12-20-repo-hygiene*` files.
- Local only (not tracked): `xissite/vars.env`, `.playwright-mcp/`, `.superpowers/`, `.pytest_cache/`, every `__pycache__/` outside `xisenv/`, and `xisenv/`

**Interfaces:**
- Produces: commit hash `H5`, used by Task 7.

- [ ] **Step 1:** `git rm` the six files. `git ls-files docs/superpowers` should then list only the two `2026-12-20` files.
- [ ] **Step 2:** Commit with the message `docs: remove finished specs and plans (recoverable from history)`.
- [ ] **Step 3:** Delete the local-only items.
  - Then `git status --short --ignored` lists none of them except regenerated `__pycache__/` folders.
  - `ls xissite/vars.env` fails.
- [ ] **Step 4:** Run both suites (this regenerates caches). Expected as in Task 1.

### Task 6: Merge README and management guide duplication (spec commit 5)

**Files:**
- Modify: `README.md`, `MANAGEMENT_GUIDE.md`

- [ ] **Step 1:** Edit `README.md`:
  - It keeps, in order: overview and features; one `## Quick Start` that merges today's Quick Start and Local Development; Documentation links (adding `CLAUDE.md`); Management Scripts; Admin Tools; Project Structure; Routes; Authentication; Design System; License; Support.
  - In the tree: the root is `TullSite/`; add `xissite/ops_api.py`, `xissite/apiutil.py`, `static/js/ops.js` and `templates/under_construction.html`; `models.py` gets the comment `# SQLAlchemy models` (no count).
  - Replace the "Deployment" and "Google Cloud Deployment" sections with one line linking `MANAGEMENT_GUIDE.md#deployment-to-google-cloud`.
  - Move "Testing Stripe Payments" into the guide's Stripe section if `grep -c "stripe listen" MANAGEMENT_GUIDE.md` is `0`; otherwise drop it.
- [ ] **Step 2:** Edit `MANAGEMENT_GUIDE.md`:
  - Replace its Quick Start and File Reference sections with one-line links to README.
  - Update the table of contents.
- [ ] **Step 3:** Verify:
  - `grep -c "tull-website" README.md MANAGEMENT_GUIDE.md` prints 0 and 0.
  - `grep -c "^## Quick Start" README.md MANAGEMENT_GUIDE.md` prints 1 and 0.
  - `grep -cE "^[├└]──" MANAGEMENT_GUIDE.md` prints 0.
  - `grep -o "—" README.md MANAGEMENT_GUIDE.md | wc -l` prints 0.
  - Each of `ops_api.py`, `apiutil.py`, `ops.js`, `under_construction.html` and `CLAUDE.md` appears in `README.md`.
- [ ] **Step 4:** Commit with the message `docs: one quick start and one file tree; README and guide no longer duplicate`.

### Task 7: Add `CLAUDE.md` (spec commit 6)

**Files:**
- Create: `CLAUDE.md`

**Interfaces:**
- Consumes: `H3`, `H4`, `H5`.
- Produces: a `## Removed in the 2026-12 cleanup` section that Task 11 appends to.

- [ ] **Step 1:** Write `CLAUDE.md`, 60 lines or fewer, following the spec's outline. It must include:
  - `xissite` is the app package (name kept for App Engine project `xissite-355821`);
  - both admin UIs as current, and that `tests/test_panel_contract.py` pins both to the API;
  - the two test commands, run separately;
  - the deploy notes;
  - the skip list;
  - the conventions;
  - the removed list: static assets `H3`, `seed_users.py` `H4`, specs and plans `H5`, brand sources in `C:\Users\adoni\Desktop\TullSite-assets\`, with the recovery command `git show <hash>^:<path>`.
- [ ] **Step 2:** Verify:
  - `wc -l CLAUDE.md` is 60 or fewer;
  - `grep -o "—" CLAUDE.md | wc -l` prints 0;
  - each of `xissite-355821`, `admin_panel`, `test_panel_contract`, `app.yaml.example`, `TullSite-assets`, H3, H4 and H5 appears in it.
- [ ] **Step 3:** Commit with the message `docs: add CLAUDE.md for coding agents`.

### Task 8: Prune `main.css` (spec commit 7)

**Files:**
- Modify: `xissite/static/css/main.css`. Delete the mobile "DATABASE PAGES (Show, Showmore, Feedback)" section (about lines 956 to 1595, from its banner comment to the line before the "SELL PAGE" banner) and the "DATABASE PAGES - DESKTOP" section (about lines 2956 to 3605, same rule). Also delete the `.gallery`, `.gallery-cell`, `.flickity-page-dots`, `.flickity-page-dots .dot` and `.flickity-page-dots .dot.is-selected` rules in both sell sections (about lines 1637 to 1680 and 3646 to 3690), keeping `.sell-gallery` and every other `sell-*` rule.

**Interfaces:**
- Consumes: `$H/before/`, `shoot.py`, `compare.py`.
- Produces: commit hash `H8`, used by Task 11.

- [ ] **Step 1:** Make the deletions. Re-find the line numbers with `grep -n "DATABASE PAGES\|SELL PAGE\|gallery\|flickity" xissite/static/css/main.css` rather than trusting the numbers above.
- [ ] **Step 2:** Verify:
  - `grep -cE "\.db-|flickity|gallery-cell|\.dataviz-|\.purchase-card" xissite/static/css/main.css` prints `0`;
  - `grep -c "sell-gallery" xissite/static/css/main.css` prints `2`;
  - `wc -l` is between 2,750 and 2,850.
- [ ] **Step 3:** `python $H/shoot.py $H/after8 && python $H/compare.py $H/before $H/after8`. Expected: all 16 rows `0`, exit 0.
- [ ] **Step 4:** Run both suites. Expected as in Task 1.
- [ ] **Step 5:** Commit with the message `style: remove CSS for deleted database pages and the unused carousel`.
- [ ] **Step 6:** Deploy Procedure. Task check: `/static/css/main.css` returns `200`, and its body contains no `.db-header`.

### Task 9: Re-encode the About photo (spec commit 8)

**Files:**
- Create: `xissite/static/images/TullTower_Electronics_running_2.webp`
- Delete: `xissite/static/images/TullTower_Electronics_running_2.png`
- Modify: `xissite/templates/about.html:68` (filename in `url_for`)

**Interfaces:**
- Produces: commit hash `H9`, used by Task 11.

- [ ] **Step 1:** Convert with Pillow (`Image.save(..., "WEBP", quality=q, method=6)`), starting at `q=80` and lowering only if needed. Expected: size under 400,000 bytes, and `Image.open(...).size == (1206, 1603)`.
- [ ] **Step 2:** Update `about.html`, then `git rm` the PNG.
- [ ] **Step 3:** `python $H/shoot.py $H/after9 && python $H/compare.py $H/before $H/after9`. Expected: the 14 rows other than `about-390` and `about-1440` are `0`. View `$H/before/about-1440.png` and `$H/after9/about-1440.png` side by side: the photo must look the same.
- [ ] **Step 4:** Run both suites, including `tests/test_static_assets.py`. Expected as in Task 1.
- [ ] **Step 5:** Commit with the message `perf: About photo as WebP (4.4 MB to under 400 KB)`.
- [ ] **Step 6:** Deploy Procedure. Task checks: the `.webp` URL returns `200` with `content-type: image/webp`, and the `.png` URL returns `404`.

### Task 10: Rename `splashdemo.png` to `.jpg` (spec commit 9)

**Files:**
- Rename: `xissite/static/images/splashdemo.png` to `splashdemo.jpg` (bytes unchanged)
- Modify: `xissite/templates/home.html` (the `url_for` filename)

- [ ] **Step 1:** `git mv` the file and update `home.html`. Then `grep -rn "splashdemo" xissite` shows only `splashdemo.jpg`.
- [ ] **Step 2:** `python $H/shoot.py $H/after10 && python $H/compare.py $H/after9 $H/after10`. Expected: all 16 rows `0`, exit 0 (compared with Task 9's shots so the new About photo is the reference).
- [ ] **Step 3:** Run both suites. Expected as in Task 1.
- [ ] **Step 4:** Commit with the message `chore: splashdemo is a JPEG; name it .jpg`.
- [ ] **Step 5:** Deploy Procedure. Task checks: `/static/images/splashdemo.jpg` returns `200` with `content-type: image/jpeg`, and `.png` returns `404`.

### Task 11: Remove this cleanup's spec and plan (spec commit 10)

**Files:**
- Delete: `docs/superpowers/specs/2026-12-20-repo-hygiene-design.md`, `docs/superpowers/plans/2026-12-20-repo-hygiene.md`
- Modify: `CLAUDE.md` (append to the removed list)

**Interfaces:**
- Consumes: `H8`, `H9`.

- [ ] **Step 1:** Append to `CLAUDE.md`'s removed list: dead CSS `H8`, About PNG `H9`, and this cleanup's spec and plan (recover from this commit's parent). `wc -l CLAUDE.md` stays 60 or fewer.
- [ ] **Step 2:** `git rm` both files. Then `git ls-files docs/superpowers` prints nothing.
- [ ] **Step 3:** Final checks:
  - `git ls-files | wc -l` prints `113` (139, minus 21 in Task 3, plus its test, minus 1 in Task 4, minus 6 in Task 5, plus `CLAUDE.md`);
  - both suites pass as in Task 1;
  - `git status --short` is empty.
- [ ] **Step 4:** Commit with the message `docs: remove finished hygiene spec and plan`. Then push with D1 and D2 only; there is no deploy, because docs and Markdown are not uploaded.
