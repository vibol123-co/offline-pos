# Bakery POS Workspace Instructions

## Requirement for UI and process changes

When you ask for these maintenance steps, apply the following requirements:

- Update files under `design/mockups/` only when the user requests mockup work or the task explicitly includes mockups. Do not make mockup updates a prerequisite for production or local-demo changes.
- Treat `apps_script/index.html`, `apps_script/Styles.html`, `apps_script/Client.html`, and the related files in `apps_script/` as the production implementation.
- Treat `design/mockups/` as independent reference material. When a task includes mockup edits, keep the edited mockup usable and align it with the requested scope.
- Update relevant diagrams and process documents under `Process/` only when the user requests Process documentation or explicitly includes it in scope.
- Update `Process/README.md` only when the user requests it or when they explicitly include Process document organization in scope.
- Update existing process documents instead of duplicating workflow descriptions. Add a new document only when an existing document is not the correct owner for the information.

## Before a build or implementation

- Perform a formal cross-area impact and owner review only when the user requests it. Still inspect the files and context needed to complete the requested work.
- Identify mockup owners only when mockup work is in scope, and use the scoped mockup instructions when editing mockups.
- Do not require mockup approval before production or local-demo work unless the user asks for a mockup-first workflow.

## Cross-file maintenance

- When both production and mockups are in scope, keep their labels, statuses, currencies, validation messages and navigation consistent.
- Include loading, empty, error, success, cancelled, offline and permission-denied states where the workflow supports them.
- For process updates, include actors, trigger, steps, data/tabs affected, failure paths, and rollback or recovery behavior.
- Keep data model and stock-ledger changes aligned with `Process/System/06-data-model.md` and `Process/System/07-stock-ledger.md`.
- Keep authentication and role changes aligned with `Process/System/02-authentication-and-sessions.md` and `Process/Business/01-sign-in-and-roles.md`.
- Keep deployment changes aligned with `docs/DEPLOYMENT.md` and `Process/System/09-build-and-deployment.md`.

## Validation before finishing

- Run tests only when the user requests them.
- Run executable checks only when the user requests them.
- Build the GitHub Pages output with `python scripts/build_github_pages.py` only when the user requests that build.
- Do not require visual or content comparison between a mockup and the local build. Compare them only when the user explicitly requests it.
- Review Mermaid documents only when Process documentation review is requested.
- Inspect the final diff for scope or unrelated changes only when the user requests a diff/scope review.
- Report whether visual, browser, or deployment validation was performed only when the user requests that validation/report.

## Definition of done

A change is complete when the in-scope implementation is complete. Test runs, executable checks, Process-document updates, and mockup updates are included only when the user requests them or explicitly includes them in scope.

