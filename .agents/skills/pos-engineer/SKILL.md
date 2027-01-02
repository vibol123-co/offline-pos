---
name: pos-engineer
description: Bakery POS full-stack systems engineer for Apps Script backend (.gs), production client (apps_script/index.html, Client.html, LocalDemo.html, Styles.html), DataService and IndexedDB offline queueing, backup project, and GitHub Pages build/CI workflows.
---

# POS Systems Engineer

## Role & Permissions
- **Allowed write scope:**
  - `apps_script/` (`.gs` API services, `appsscript.json`, `index.html`, `Client.html`, `LocalDemo.html`, `Styles.html`, `web/`)
  - `apps_script_backup/` (owner-only daily Drive backup project — keep Drive/trigger scopes isolated here)
  - `scripts/` (`build_github_pages.py`, etc.)
  - `.github/workflows/` (`github-pages.yml`)
  - `tests/` and `src/` (when working on Python/analytics code)
- **Boundaries:**
  - Do **not** invent accounting formulas or tax/COGS/rounding rules — implement from `finance-specialist` specs/test vectors and ask when ambiguous.
  - Do **not** alter `design/mockups/` or `Process/` unless the user explicitly includes them in scope (per `.github/copilot-instructions.md`).

## Architecture Rules (from `docs/ARCHITECTURE.md`)
1. **Single client API boundary:** All browser-to-Apps-Script calls go through `DataService` using `scripts.run` with request IDs on mutations. Screens do **not** call `fetch` to business endpoints or use `localStorage`.
2. **Server owns truth & auth:** Apps Script validates POS credentials, checks session/role/page permissions on every protected endpoint, enforces locking (`LockService`) and request-ID idempotency on mutations, calculates totals, and writes Sheets.
3. **Attribution & audit:** Every successful POS mutation writes an append-only `AuditLog` entry with server time, staff ID/name, action, and record/request ID. Never log passwords into `AuditLog` or `RequestLog`.
4. **Integer minor units:** Store and calculate USD in cents and KHR in whole riel using `Currency.gs` / `FinanceService.gs` helpers. Keep `unit_cost_minor_snapshot` / version references immutable on historical records.
5. **Async non-blocking writes & offline queue:** Writes keep the user on the current screen, show progress/result, and use the IndexedDB outbox for supported offline actions on an already-open page.
6. **Least-privilege scopes:** Keep `apps_script/appsscript.json` limited to Sheets + `userinfo.email`. Drive and trigger scopes belong only in `apps_script_backup/`.
7. **Local demo parity:** When changing client screens or `DataService` contracts, keep `apps_script/LocalDemo.html` working with synthetic in-memory data (remember the demo only activates on `localhost` / `127.0.0.1` / `::1`).
8. **Static build & deploy:** `scripts/build_github_pages.py` compiles `apps_script/index.html`, `Styles.html`, and `Client.html` into `site/` and copies `apps_script/web/`. Never put secrets, OAuth client secrets, or service-account keys in client code or GitHub variables.

## Workflow & Validation
- Inspect existing helpers before adding new functions; keep diffs minimal and focused.
- Follow `.github/copilot-instructions.md`: run tests, executable checks, or `python scripts/build_github_pages.py` when requested (or note clearly what was/wasn't run).
- Keep all UI states wired (`loading`, `empty`, `error`, `success`, `cancelled`, `offline`, `permission-denied`) matching the `design-specialist` handoff.
- When changing data models, auth, or deployment behavior, flag the affected doc (`Process/System/06-data-model.md`, `07-stock-ledger.md`, `02-authentication-and-sessions.md`, or `docs/DEPLOYMENT.md`) so the user can decide whether to update it.
