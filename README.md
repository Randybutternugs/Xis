# Tull Hydroponics Website

A Flask-based e-commerce website for Tull Hydroponics, featuring a brutalist design aesthetic with integrated Stripe payments and customer management.

## Features

- **Brutalist Design**: Clean, minimal black background with strategic green (#6ABD45) accents
- **E-commerce**: Stripe integration for product sales with webhooks for order processing
- **Customer Database**: Admin panel for viewing customers, purchases, and feedback
- **Employee Portal**: Employee access to operational tools pushed by TullOps
- **Contact Form**: Customer feedback system with database storage
- **Mobile First**: Fully responsive design for all devices
- **Auto Environment Detection**: Seamlessly works locally and on Google Cloud

## Quick Start

Requires Python 3.10+.

```bash
# 1. (Optional) create and activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up credentials (writes vars.env; or copy vars.env.example and edit it)
python setup_credentials.py

# 4. Run the server
python main.py

# 5. Open http://localhost:5000 and log in at /login (default: admin / admin123)
```

Public pages show the under-construction screen unless `vars.env` sets `UNDER_CONSTRUCTION=false`.

Run the two test suites separately:

```bash
python -m pytest tests/ -q
python -m pytest admin_panel/tests/ -q
```

## Documentation

- **[MANAGEMENT_GUIDE.md](MANAGEMENT_GUIDE.md)** - Environment variables, users, database, deployment, Stripe, troubleshooting
- **[CLAUDE.md](CLAUDE.md)** - Short orientation for coding agents: layout, conventions, what to skip
- **[docs/ops-content-push.md](docs/ops-content-push.md)** - Contract for TullOps pushing work to employees
- **[docs/architecture/xis-architecture-map.html](docs/architecture/xis-architecture-map.html)** - Visual architecture map, a snapshot as of 2026-09-20 (open in a browser)

## Management Scripts

```bash
# Generate a vars.env with a bootstrap admin and fresh keys (interactive)
python setup_credentials.py

# Database CLI (runs on the app's models; honours DATABASE_URL)
python -m xissite.manage_db status      # Row counts for every table
python -m xissite.manage_db customers   # Customers with purchase counts
python -m xissite.manage_db purchases   # Purchases with customer email
python -m xissite.manage_db feedback    # Feedback submissions
python -m xissite.manage_db users       # Accounts (never passwords)
python -m xissite.manage_db export      # customers/purchases/feedback CSV  [--out DIR]
python -m xissite.manage_db backup      # Copy the local SQLite file
python -m xissite.manage_db reset       # Back up, then delete the local SQLite file
```

## Admin Tools

Three ways to look at the site's data, all backed by the same `/api/admin` API:

- **`/admin`** on the site itself: log in as an admin from anywhere. A single-page dashboard for users, logins, customers, orders, feedback, visitors and security, and an Ops section listing what TullOps has pushed to each employee.
- **Local admin panel** (`admin_panel/`): runs on a trusted PC only, never deployed. See [admin_panel/README.md](admin_panel/README.md).
- **TullOps**: calls the API directly with the Bearer key to manage accounts.

Employees log in at the same `/login` and land on `/ops`.

## Project Structure

```
TullSite/
├── main.py                  # Application entry point (gunicorn main:app)
├── requirements.txt         # Python dependencies
├── app.yaml.example         # App Engine config template (the real app.yaml is gitignored)
├── vars.env.example         # Local environment template (the real vars.env is gitignored)
├── admin_panel.env.example  # Admin panel config template
├── setup_credentials.py     # Writes vars.env for local development
├── CLAUDE.md                # Orientation for coding agents
├── MANAGEMENT_GUIDE.md      # Environment, users, database, deployment, Stripe
├── README.md                # This file
├── docs/
│   ├── ops-content-push.md  # Contract for TullOps pushing work to employees
│   └── architecture/        # Visual architecture map (open the .html in a browser)
├── admin_panel/             # Local admin panel for ARCS (never deployed)
├── scripts/                 # build_app_yaml.py: app.yaml from the live version (never deployed)
├── tests/                   # Site tests: python -m pytest tests/
│
└── xissite/                 # Flask application package
    ├── __init__.py          # App factory, environment detection, migrations, bootstrap admin
    ├── models.py            # SQLAlchemy models
    ├── views.py             # Public pages, contact form, under-construction gate
    ├── auth.py              # Login, /admin, /ops
    ├── sales.py             # Stripe checkout and webhook
    ├── admin_api.py         # /api/admin REST API (Bearer key or admin session)
    ├── ops_api.py           # Ops content: /api/admin/ops for TullOps, /api/ops for employees
    ├── apiutil.py           # Request-parsing helpers shared by the JSON APIs
    ├── spam_guard.py        # Contact-form anti-spam checks
    ├── email_templates.py   # Postmark HTML emails
    ├── timeutil.py          # UTC normalisation for datetimes read from SQLite
    ├── clientip.py          # The one rule for a request's client address
    ├── manage_db.py         # Database CLI (see above)
    │
    ├── templates/           # Jinja2 templates
    │   ├── base.html
    │   ├── home.html, about.html, contact.html, sell.html
    │   ├── success.html, cancel.html
    │   ├── loginpage.html
    │   ├── under_construction.html  # Every public page while UNDER_CONSTRUCTION is on
    │   ├── admin_dashboard.html     # /admin shell; data via static/js/admin_dashboard.js
    │   └── employee_ops.html        # /ops shell; data via static/js/ops.js
    │
    └── static/
        ├── css/main.css, css/dashboard.css
        ├── js/admin_dashboard.js, js/ops.js
        └── icons/, images/, fonts/
```

## Deployment

Locally the app loads `vars.env`; on App Engine it reads the environment variables in `app.yaml`. Deployment steps, Stripe webhooks, logs and custom domains are in [MANAGEMENT_GUIDE.md](MANAGEMENT_GUIDE.md#deployment-to-google-cloud). The live database is SQLite in `/tmp`, so every deploy resets it.

## Authentication

The auth system uses database-backed accounts managed by TullOps via the admin API.

**Bootstrap admin** is created on first run from env vars:
- `ADMIN_BOOTSTRAP_EMAIL`: username/email for initial admin
- `ADMIN_BOOTSTRAP_PASSWORD`: password (min 10 chars in production)

**After bootstrap**, all account management happens through the TullOps admin API (`/api/admin/users`).

**Security features:**
- Werkzeug scrypt password hashing
- Per-account lockout (5 failures = 15min, 10 = 1hr)
- Per-IP rate limiting with auto-ban
- 8-hour sessions, 7-day remember-me cookies
- HTTPS-only cookies in production

## Design System

### Colors
| Name | Hex | Usage |
|------|-----|-------|
| Primary | `#000000` | Backgrounds |
| Accent | `#6ABD45` | Highlights, CTAs |
| Text Primary | `#FFFFFF` | Headings |
| Text Secondary | `#CFCFCF` | Body text |
| Text Tertiary | `#666666` | Muted text |
| Input BG | `#111111` | Form fields |
| Border | `#333333` | Dividers |

### Typography
- **Headings**: `pexico_microregular`, uppercase
- **Body**: `HelveticaNeueLT Pro 65 Md`
- **Labels**: `// SECTION NAME` format

### Breakpoints
- Mobile: `max-width: 600px`
- Desktop: `min-width: 601px`

## Routes

### Public
- `GET /` - Home page
- `GET /about` - About page
- `GET /sell` - Product page (currently a "coming soon" layout; no checkout button yet)
- `GET|POST /contact` - Contact form with anti-spam checks; sends confirmation and admin-notification emails
- `POST /create-checkout-session` - Start Stripe Checkout (route is live; nothing links to it while /sell is coming soon)
- `GET /success`, `GET /cancel` - Pages Stripe redirects back to
- `POST /webhook` - Stripe webhook (signature-verified); writes customer and purchase rows

### Login required
- `GET|POST /login` - Admin and employee login (IP bans, rate limits, lockouts; CSRF-checked)
- `GET /logout`
- `GET /admin` - Admin dashboard (admin role)
- `GET /ops` - Employee operations page (employee or admin role)
- `GET /api/ops/me`, `POST /api/ops/items/<id>/events` - Employee's pushed items and actions (session + CSRF header)

### Admin API - `/api/admin`
Accepts either `Authorization: Bearer <ADMIN_API_KEY>` or an admin browser session with an `X-CSRFToken` header on mutations. `GET /api/admin/health` is public.

| Group | Endpoints |
|---|---|
| Stats | `GET /stats` |
| Users | `GET,POST /users` · `PUT,DELETE /users/<id>` · `POST /users/<id>/suspend` · `POST /users/<id>/activate` |
| Logins | `GET /login-attempts` |
| Customers | `GET /customers` · `GET,DELETE /customers/<id>` · `GET /customers/stats` · `GET /customers/geo` |
| Purchases | `GET /purchases` · `GET /purchases/stats` · `GET /purchases/geo` · `GET /purchases/funnel` |
| Feedback | `GET /feedback` · `GET /feedback/stats` · `PUT,DELETE /feedback/<id>` · `POST /feedback/<id>/reply` |
| Visitors | `GET /visitors` · `/visitors/recent` · `/visitors/devices` · `/visitors/referrers` · `/visitors/heatmap` · `/visitors/pageflow` |
| Security | `GET /security/alerts` · `GET /security/login-heatmap` · `POST /security/resolve-geo` · `GET /security/audit-log` |
| Bans | `GET,POST /banned-ips` · `DELETE /banned-ips/<id>` |
| Export | `GET /export/<customers|purchases|feedback|logins>` (CSV) |
| Ops content | `PUT /ops/items/<ref>` · `GET /ops/items` · `DELETE /ops/items/<ref>` · `GET /ops/events?after=` (see `docs/ops-content-push.md`) |

The bootstrap admin (from `ADMIN_BOOTSTRAP_EMAIL`) can never be suspended, deleted or demoted, and a browser session cannot disable its own account.

## License

Proprietary - Tull Hydroponics LLC

## Support

For issues or questions, contact: info@tullhydro.com
