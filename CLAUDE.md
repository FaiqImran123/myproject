# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

The virtual environment is `.venv/` (Windows layout). There is no build step and no linter configured.

```bash
.venv/Scripts/python.exe -m pip install -r requirements.txt   # install
.venv/Scripts/python.exe app.py                               # dev server, debug mode, http://127.0.0.1:5001
.venv/Scripts/python.exe -m pytest                            # all tests
.venv/Scripts/python.exe -m pytest tests/test_x.py::test_name # single test
```

No tests exist yet. `pytest` and `pytest-flask` are in `requirements.txt`; `pytest-flask` needs an `app` fixture, which has to be written.

## Project stage

Spendly is a Flask expense tracker (amounts in ₹) that students build in numbered steps. Much of it is intentionally a stub, so implement a stub only when asked to:

- `database/db.py` contains only comments. Step 1 adds `get_db()` (SQLite connection with `row_factory` and foreign keys enabled), `init_db()` (`CREATE TABLE IF NOT EXISTS`) and `seed_db()` (development sample data). The database file `expense_tracker.db` is gitignored.
- Routes under "Placeholder routes" in `app.py` return plain strings naming the step that will implement them.
- The login and register forms send `POST`, but their routes accept only `GET`, so submitting returns 405. The templates already render an `error` variable.

## Frontend

All pages extend `templates/base.html`, which owns the navbar and footer and exposes the `title`, `head`, `content` and `scripts` blocks. A footer change therefore belongs in `base.html`, not in a page template.

CSS is split two ways:

- `static/css/style.css` is loaded on every page. It defines the theme variables (colours, fonts, radii) and the shared, auth and legal-page (`legal-*`) styles.
- `static/css/landing.css` is loaded only by `landing.html` and styles its hero and video modal (`lp-*` classes). The features and CTA sections below the hero are still styled by `style.css`, which also retains unused rules from the previous hero (`.hero*`, `.mock-*`).

JavaScript is vanilla, with no libraries or frameworks. Page-specific script goes in the `scripts` block (see the video modal in `landing.html`); `static/js/main.js` loads on every page and is currently empty.

Under 600px, `style.css` hides every navbar link except "Get started", including "Sign in".
