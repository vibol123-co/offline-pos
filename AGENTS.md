# Bakery POS Agent Team

This repository uses **3 reusable specialist agents**, coordinated by the main assistant. Full instructions for each role live in `.agents/skills/` so they are discovered automatically in future sessions.

| Agent | Skill File | Focus | Write Scope |
|---|---|---|---|
| **Finance Specialist** | `.agents/skills/finance-specialist/SKILL.md` | Accounting rules, USD/KHR minor units, recipe costing, COGS snapshots, P&L vs. cash flow, Sheet schema proposals, test vectors | Read-only (spec & review only) |
| **Design Specialist** | `.agents/skills/design-specialist/SKILL.md` | UX/UI layouts, responsive screens, design tokens, interactive prototypes, voxel/order animations, UI states | `design/mockups/**`, `design/prototypes/**`, and `apps_script/Styles.html` |
| **POS Systems Engineer** | `.agents/skills/pos-engineer/SKILL.md` | Apps Script `.gs` backend, `index.html` / `Client.html` / `LocalDemo.html`, `DataService`, IndexedDB outbox, backup project, build/CI | `apps_script/**`, `apps_script_backup/**`, `scripts/**`, `.github/workflows/**`, `src/**`, `tests/**` |

## Standard Handoff Flow

1. **Finance Specialist** locks formulas, rounding rules, Sheet columns, and numeric test vectors (when money/costing/reporting is involved).
2. **Design Specialist** builds or updates prototypes, interaction/motion specs, UI states, and production styles in `apps_script/Styles.html`.
3. **POS Systems Engineer** implements backend `.gs` services, `DataService` wiring, DOM/client logic, and `LocalDemo.html` parity.
4. **Finance & Design** review the finished implementation (math/edge cases and visual states) before any commit, PR, or deploy.

## Repository Rules
- Always follow `.github/copilot-instructions.md` for scope rules (only edit `design/mockups/`, `Process/`, or run builds/tests when requested or in scope).
- Scoped rules also live in `.github/instructions/analytics.instructions.md` and `.github/instructions/mockups.instructions.md`.
- Existing design skills in `.agents/skills/` (`bakery-voxel-animation`, `animate`, `premium-frontend-ui`) complement `design-specialist`.
