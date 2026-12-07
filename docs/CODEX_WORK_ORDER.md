# CODEX WORK ORDER — RetailPulse V2 quality pass

**Goal:** Turn the existing working *local* RetailPulse project into a coherent, professional, reliable **course-scoped** Data Analytics practical. Start by auditing carefully; make the smallest changes that satisfy the scope. Do not rebuild from scratch.

## Current situation, confirmed before handoff (2026-12-07)
- Private repository: `ENG0Abdulrahman0Ali/FCI-ZU-RetailPulse` — main branch.
- User works in VS Code on Windows, Python 3.11, SQL Server Express `localhost\\SQLEXPRESS` and `RetailPulseDB`.
- The original UCI Online Retail workbook was fully imported: **541,909 records**, verified in SQL Server, without sampling. All negative/return rows and missing optional values preserved.
- SQL import script `seed_data.py` is resumable and `sql/schema.sql` upgrades safely; do **not** run import again just because you are validating.
- Recent code added `auth.py`, `setup_users.py`, `charts.py`, `run.bat`, extra analysis functions and a refreshed `README.md`. These changes passed GitHub Actions' syntax checks and **9 unit tests** but have not been fully smoke-tested on the user's Windows/SQL environment.
- Authentication is local and role-scoped, not a hardened internet-auth system; the actual SQL privileges still come from the Windows user running the app.
- Repo must remain Private, with no added collaborators. User wants their own approval before code merges; do not assume branch protection enforcement on private personal repositories.
- Original user request: 3 accounts with different access (Admin writes; Analyst analyzes; Viewer sees dashboard), clear **collection → understanding → cleaning → transformation → EDA → visualization → aggregation → probability → dashboard** stages, more lecture-appropriate charts, polished README like their other repos including a small visitor badge, simple one-click Windows startup.
- User explicitly asks **no unnecessarily advanced features, no ML or cloud**, and wants a sidecar checkpoint file after every task. Avoid adding AI-attribution copy to the README (don't misrepresent authorship if asked directly).

## Why this work needs a fresh audit first
Recent work was built rapidly via repository API, not proven end-to-end against Windows + 541,909 SQL rows. In particular inspect:
- `database.load_sales()` data types: DECIMAL, DATETIME, memory footprint; SQL Server `pd.read_sql_query` / pyodbc warning compatibility.
- `analysis.prepare()` when rows are empty, unusual data types, NaN, duplicates; `data_quality()`, `outlier_summary()` and `scaled_preview()` edge cases.
- `app.py` login session validation, whether role checks are effective, Streamlit widget APIs under installed version; avoid leaking SQL error information to unauthorized users.
- `charts.py` performance, validity, plotting empty/short samples; country pie readability; chart sampling honest and reversible.
- Historical dataset must remain immutable from UI, manual entries added/edited with parameters and refreshed in dashboard. Session cached data should clear when Admin edits.
- Test risk: 541,909 rows being reloaded on each page; investigate low-complexity caching/paginated display instead of engineering a large data warehouse.
- `README.md` badge and privacy note: third-party counter on Private repos is not an accurate unique-view statistic.
- `run.bat` works only if local venv exists; show helpful errors and add troubleshooting.

## Milestones and acceptance

### M0 — Audit and plan (DO FIRST)
- Read all current source, README, tests and recent Actions logs; inspect lecture files if available. List confirmed bugs, missing coverage, performance issues and proposed minimal edits.
- Write audit findings to `docs/IMPLEMENTATION_PROGRESS.md` first, prioritize P0/P1/P2. No destructive operations.

### M1 — Reproducible baseline and tests
- Check syntax, run `python -m unittest discover -s tests -v`, run a Streamlit smoke test if feasible. Add focused tests for empty DataFrame, null values, permissions, chart failures and historical row edit rejection.
- No database access secrets in source/test logs.

### M2 — Authentication & roles
- Ensure first-time local setup creates only 3 accounts and uses password hashing.
- Require login before showing pages/data, support logout, page filtering and Admin-only writes; display useful errors.
- Negative tests for Viewer/Analyst writes; do not claim backend SQL least privilege if not configured.

### M3 — Data Analytics pipeline, reflecting actual lectures
- Label and demonstrate: 1) data loading & understanding, 2) data quality and cleaning policy, 3) transformation, 4) EDA & distribution, 5) visualization, 6) group-by aggregation, 7) empirical probability.
- Missing values, duplicates and outliers: show diagnostics and clearly explain whether flagged, filled, or intentionally retained. Preserve raw dataset.
- Include appropriate central tendency / dispersion / IQR / skewness / excess kurtosis; keep code simple.
- Do not claim future prediction or profit when only gross sales exists.

### M4 — Charts and dashboard
- Check charts for monthly trend, grouped bar, distribution histogram, outlier box, scatter, pie share, correlation heatmap and optional area (as appropriate); add labels and empty-state behavior.
- Avoid rendering redundant charts on every rerun. Filters should apply in coherent way.
- Re-check Data Management: persist one manual sale and reflect updated KPIs. Historical entries remain read-only.

### M5 — README, local start-up and presentation
- Improve professional README: goal, features, stages, limitations, roles, setup, screenshots only if real, data-source citation, contributors only if confirmed.
- Keep visitor badge from existing README but label it as third-party image requests, not unique GitHub visitors; do not add external tracker.
- Windows one-click runner and exact `git pull`, `setup_users.py` commands; no mandatory online installation beyond existing packages.
- Note restricted VS Code mode -> Trust only if user trusts their own project folder.

### M6 — End-to-end QA and delivery
- CI green, tests with logs, summary of changes, no secrets in diff; if user's local SQL Server unavailable, mark local integration **UNVERIFIED**, provide short exact verification steps.
- Provide a simple 3-role acceptance checklist and proof a manual sale persists after app restart.
- Open PR for owner review, do not merge. Complete `docs/IMPLEMENTATION_PROGRESS.md` with honest statuses.

## Approval gates — stop and ask instead of doing
- Writing or deleting existing data in the user's local SQL Server (including test inserts), schema changes, reimport, anything that overwrites uploaded Excel.
- Creating external accounts, generating API credentials or changing repository visibility/collaborator permissions.
- Deploying or exposing a local port to the internet.
- Merging to main or force-pushing, destructive Git operations, deleting branches.
- Installing paid services, adding dependencies outside the syllabus, or collecting personal data.

## Agent operation
1. Use the best coding model available **in the agent's UI**; do not claim Astra was selected unless confirmed.
2. Work on a separate branch. If interrupted or permissions requested, leave the progress file updated with `BLOCKED`, exact pending approval and next command.
3. The source of truth for current state is `docs/IMPLEMENTATION_PROGRESS.md`, not chat.
4. If the execution environment cannot access the private repo, report this as BLOCKED with a GitHub connection request. Do not ask the user to expose the repo publicly.
