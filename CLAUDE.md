# TullSite

Flask site for Tull Hydroponics on Google App Engine (project `xissite-355821`): public pages (behind an under-construction gate for now), an employee portal at `/ops`, and `/api/admin`, which TullOps and the local admin panel call.

## Layout

- `main.py`: entry point (`gunicorn main:app`).
- `xissite/`: the Flask app package. The name is legacy and kept on purpose (App Engine project id, every import). Do not rename it.
- `xissite/templates/`, `xissite/static/`: only `base.html` loads `main.css`; `/admin` and `/ops` use `dashboard.css`.
- `admin_panel/`: standalone admin UI that runs on ARCS (LAN only, no auth, never deployed).
- `tests/` (site) and `admin_panel/tests/` (panel).
- `docs/ops-content-push.md`: the contract TullOps codes against. Update it when `/api/admin/ops` changes.
- `README.md`: setup, layout, routes. `MANAGEMENT_GUIDE.md`: env vars, users, database, deployment, Stripe.

## Two admin UIs, both current

`/admin` on the site (login, reachable anywhere) and `admin_panel/` (ARCS LAN) both read `/api/admin`. `tests/test_panel_contract.py` pins every field the `admin_panel/` templates read to what the API sends, but for `/admin` and `/ops` it pins only the ops item shape their scripts read. When an API response changes, update both UIs and check `/admin` by hand.

## Running

- Local: `python main.py` (loads `vars.env`; set `UNDER_CONSTRUCTION=false` there to see the real pages).
- Tests, run as two separate commands (run together, one panel test fails):
  `python -m pytest tests/ -q` and `python -m pytest admin_panel/tests/ -q`
- `tests/test_static_assets.py` fails when a file in `xissite/static/` is not referenced anywhere. Delete unused assets instead of keeping them.

## Deploying

- `app.yaml` is gitignored; only `app.yaml.example` is tracked. Never deploy the example's placeholders and never print live values. Without an `app.yaml`, run `python scripts/build_app_yaml.py app.yaml.example app.yaml` (copies the serving version's variables, prints key names only), deploy, then delete `app.yaml`.
- Production uses SQLite in `/tmp`: every deploy resets the live database (only the bootstrap admin comes back; TullOps has to recreate employee accounts and pushed items).
- Push to GitHub before deploying, so another machine never deploys older code over it.
- `.gcloudignore` keeps tests, docs, Markdown and `admin_panel/` out of the upload.

## Skip when reading

- `docs/architecture/xis-architecture-map.html`: a 76 KB human-facing snapshot as of 2026-09-20.
- `xissite/static/fonts/` and `xissite/static/images/`: binaries.

## Conventions

- No em dashes in site-facing text.
- One commit per change.
- Specs and plans under `docs/superpowers/` are deleted once the work ships; git history keeps them.

## Removed in the 2026-12 cleanup

Recover any file with `git show <hash>^:<path>`.

- `836d855`: unused static assets (Flickity carousel, unused font formats and icons, `white.svg`, `fill SS.png`, a duplicate root `Rhombus sprout.svg`). The brand sources `Tull.PNG`, `Schematic.png` and `HelveticaNeueLTPro-Md.otf` were moved to `C:\Users\adoni\Desktop\TullSite-assets\` on the owner's PC.
- `3c1f732`: `seed_users.py` (one-time script that wiped all users).
- `ccec08a`: finished specs and plans from 2026-03 and 2026-09.
- `169d919`: `main.css` sections for the deleted database pages, and the carousel rules.
- `decb70f`: the 4.4 MB About PNG (now `TullTower_Electronics_running_2.webp`).
- This cleanup's own design and plan (`docs/superpowers/*/2026-12-20-repo-hygiene*`): find the commit with `git log --diff-filter=D --oneline -- docs/superpowers`.
