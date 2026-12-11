# RetailPulse Implementation Progress — persisted checkpoint

> Tracking for a coding agent. This file is intentionally separate from the student-facing README. **A coding session started on 2026-12-08.** Original handoff evidence is retained below; latest checkpoints supersede its initial status.

## Handoff metadata
- Repository: `ENG0Abdulrahman0Ali/FCI-ZU-RetailPulse` (**Private**)
- Main branch last observed: `9e4b39956c655015bfbc927daae6306daac51744` (2026-12-07, before this checkpoint commit)
- Suggested work branch: `codex/retailpulse-v2-audit`
- Scope: [CODEX_WORK_ORDER.md](CODEX_WORK_ORDER.md) and root [AGENTS.md](../AGENTS.md)
- Dataset: `RetailPulseDB.dbo.Sales`, 541,909 original records were verified by the user; **DO NOT reimport**
- Tool execution: active Codex coding session; GitHub connector and isolated local Python tests available.
- Last checkpoint author: ChatGPT (handoff preparation), 2026-12-07 Africa/Cairo

## Checklist
- [x] H0 — Confirm repository is Private and accessible through connected GitHub integration.
- [x] H1 — Review latest app/auth/analytics code, README and CI history enough to prepare the brief.
- [x] H2 — Record requirements, safety gates, acceptance checks, and resumable process.
- [x] M0 — Codex audit of code, lectures (if accessible), risks and prioritized plan.
- [x] M1 — Baseline tests and reproducible smoke-test harness.
- [x] M2 — Login/role checks with negative tests and usability review.
- [x] M3 — Course-aligned data pipeline clarity and data quality/EDA accuracy.
- [!] M4 — Dashboard/charts correctness, performance and manual-sales flow.
- [x] M5 — README polish / Windows startup / privacy notes.
- [!] M6 — automated verification passed and draft PR opened; owner review and real SQL acceptance pending.

## Known risks to verify during M0
- CI checks 9 **unit tests** + syntax only; not a complete local SQL Server/Streamlit smoke test.
- Auth is **local app-level**; SQL Server permissions are from the Windows account, not per-role database users.
- The complete dataset has 541,909 rows; assess memory/rendering performance.
- Source workbook and manual test records must never be silently deleted/changed.
- The viewer counter in the README is not a verified unique visitor metric.

## Current status
- **OWNER_REVIEW_PENDING** — Draft PR #2 remains open. The prior 33-test validation is recorded below. M3 course alignment has now been checked against LEC1–LEC7 and documented. M6 remains incomplete pending owner acceptance. Real SQL persistence and browser visual/accessibility review are UNVERIFIED.
- Next action: owner reviews draft PR #2, runs the three-role checklist and completes browser visual review. If Codex is to perform any live SQL insert/update test, obtain explicit approval and a backup first.
- Permissions: none granted for destructive changes, merge, deploy or private-account changes.
- Remaining environment limits: connected GitHub API works, but Git CLI cannot authenticate to the private repository in this session. No local SQL connection was attempted. Earlier loopback HTTP verification timed out; browser visual/accessibility review remains pending.

## Agent checkpoint log (append, never replace prior evidence)
| Time (Africa/Cairo) | Milestone | State | Commit / Test | Evidence / Next action |
|---|---|---|---|---|
| 2026-12-07 | H0-H2 | DONE | handoff-prep commits | Instructions and checkpoint prepared; separate agent launch still required |

### Template for next checkpoint
```text
Time:
Milestone:
Status: PENDING / IN_PROGRESS / DONE / BLOCKED
Branch:
Changed files:
Tests run and exact results:
Blocker / permission needed:
Next smallest action:
Commit / PR:
```

### 2026-12-08 Africa/Cairo — M0 IN_PROGRESS
- Coding session started; read AGENTS.md and CODEX_WORK_ORDER.md from the work branch.
- Git clone failed: could not resolve github.com. Connected GitHub file access works; continuing safe audit through that connection.
- No SQL commands, imports, schema changes or data writes executed.
- Next: inspect source, tests, CI and available local environment before proposing changes.

### 2026-12-08 Africa/Cairo — M0 audit findings (before code changes)
- Evidence: read all seven root Python modules, requirements, launcher, README, SQL schema, tests and CI configuration on work branch. Latest main CI run 47922168027: success; job 146987818370 reports syntax and unit steps successful. This is not SQL/Streamlit end-to-end evidence.
- P1: app.py renders raw connection exceptions to all authenticated roles; suppress database details.
- P1: auth.load_users raises on malformed/unreadable JSON; sign-in should fail closed with useful setup guidance. Unknown roles currently receive Dashboard from allowed_pages.
- P1: manual sales validation truncates fractional quantities; accepts nonfinite price until driver failure; omits CustomerID length and update text length checks. Validate before connecting, and test denied actors and historical updates with mocked connections.
- P2: prepare(empty) has no derived schema; null/invalid dates and numeric fields are not reported in quality counts. Add edge-case coverage and explicit diagnostics, preserving raw input.
- P2: missing product descriptions can become non-string plot labels; constant heatmap columns give undefined correlations. Add chart empty/constant/null tests.
- P2: repeated positive-view copies and date-to-object conversion add dashboard cost; optimize narrowly, retain existing 90-second cache.
- P2: manual edit widgets retain prior values when selected SaleID changes; key edit form by selected ID. Manual fetch exceptions are unhandled; immediate rerun discards save confirmation.
- P2: README needs test commands, scope of filters/sampling, restart persistence checklist and troubleshooting. Existing visitor badge already accurately disclaims unique visitor counts.
- Protected: update SQL already includes Source='manual'; no schema/import/data modification needed.
- Limits: lecture PDFs absent from repository docs; stated seven-lecture outline reviewed, exact lecture alignment UNVERIFIED. Referenced G: project path unavailable.
- Baseline: Python 3.11 compileall passed. Unit discovery failed at import with ModuleNotFoundError: pandas; all declared runtime libraries absent. Installation consent requested per Streamlit skill. No SQL connection attempted.
- Plan: M1 reproducible regression harness; M2 fail-closed auth and write validation; M3 data edge cases; M4 chart/page state; M5 startup/docs; M6 test results and PR only after passing checks.
- Session-start checkpoint commit: 248bd346a43b3ed6f08a8773645cb1d080cca9b9.

### 2026-12-08 Africa/Cairo — M1 harness prepared; execution IN_PROGRESS
- Added tests/test_boundaries.py: input preservation, empty/null/date cases, constant scaling, denied actor writes, historical update rollback and parameterized manual inserts, chart canvas rendering.
- All DB operations mocked; no local SQL access. Reviewed prior CI logs: 9 tests passed in 0.157s.
- Owner authorized isolated requirements installation; download running. Full suite pending installation. Independent stdlib auth regression checks: 4 passed locally (M2 edits not yet committed).
- Next: finish installation, run full baseline and Streamlit AppTest; then record M2 changes and results.

### 2026-12-08 Africa/Cairo — M1 DONE; M2 code/tests DONE (live SQL UNVERIFIED)
- Isolated .venv installation succeeded after explicit owner consent. Python 3.11; Streamlit 1.68.0; Pandas 2.3.3.
- Command: .venv/Scripts/python.exe -m unittest discover -s tests -v — 27 tests passed in 36.688s. Includes login gate, wrong password, successful login/logout, all role pages, deleted-user rejection, safe SQL error display and empty dashboard filters.
- auth.py fails closed on unreadable/malformed account files and unknown roles. database.py validates whole-number quantities, finite positive rounded prices, SQL bounds, identifiers, text lengths and local datetime before opening a connection; parameterized writes and historical protection retained.
- app.py hides driver errors, handles manual list failures, persists save notices and isolates edit form by SaleID. tests/test_auth.py, tests/test_app.py and tests/test_boundaries.py cover regressions with mocked DB access.
- Existing setup_users.py already creates exactly one account per role with salted PBKDF2 and explicit replacement confirmation; no accounts created in this session.
- Warnings observed: existing use_container_width deprecation; seaborn/matplotlib boxplot deprecation; expected AppTest bare-mode warnings. Address UI warnings in M4.
- Git clone still unavailable (DNS) despite granted network; changes saved through connected GitHub API. Source snapshots in work/RetailPulse are not a Git checkout.
- Next: M3 quality diagnostics and schema consistency, then M4 chart and filter checks. Lecture PDFs and real SQL save/restart test remain unverified.

### 2026-12-08 Africa/Cairo — M3 code/tests DONE; exact lecture alignment UNVERIFIED
- analysis.py preserves derived column schema for empty inputs, parses mixed date values, reports invalid dates/nonfinite numbers, excludes nonfinite values from positive sales and scaling/IQR only. Original input frames and SQL data remain unchanged.
- .venv/Scripts/python.exe -m unittest discover -s tests -p test_boundaries.py -v: 11 tests passed in 2.210s, including new empty-schema and invalid-quality regressions.
- Existing stages, descriptive statistics, grouping and invoice-level empirical probabilities retained. Missing Country is filled with Unknown in the in-memory analytical copy; other optional NULLs retained. No ML or prediction added.
- M2 commit: b1e25b657a8f942e47fae975afe4a44ee58fb863. Next: chart degeneracy, display warnings, filter performance and manual UI tests (M4).

### 2026-12-08 Africa/Cairo — M4 automated checks DONE; live SQL/visual review UNVERIFIED
- Country pie uses percentage legend instead of overlapping labels. Box plot includes all valid prices/outliers; histogram retains labeled 99th-percentile display limit. Constant correlation matrices return an empty state. Figures close in finally; supported Streamlit versions receive descriptive chart alt text.
- Date filtering uses vectorized timestamps with inclusive end day, avoiding .dt.date object conversion. Partial date ranges prompt completion. Dashboard filter scope is explicit. Removed deprecated use_container_width arguments while retaining requirements compatibility.
- .venv/Scripts/python.exe -m unittest discover -s tests -v: 33 tests passed in 35.427s. Added chart-group navigation, manual-save cache refresh/notice and selected-record form tests. All SQL mocked. Source charts were rendered to Matplotlib canvases.
- Real headless Streamlit server started on loopback 8765, but HTTP health/OpenAPI requests timed out in this environment; server stopped. Agent API/browser visual verification UNVERIFIED. AppTest page rendering passed. No credentials or database access attempted.
- Remaining performance limits: full SQL table still loaded every cache expiry; no measured real 541,909-row SQL timings. Do not claim a production benchmark.
- Next: M5 launcher/docs, M6 CI on branch plus owner review PR. No live manual insert without explicit approval and backup.

### 2026-12-08 Africa/Cairo — M5 DONE; M6 IN_PROGRESS
- README documents branch review commands, safe .env copy, filtering/cache/sampling policy, troubleshooting, test commands and exact owner-approved SQL persistence checklist. Existing badge retained with truthful caveat; no fabricated screenshots or contributors.
- run.bat checks environment, .env, accounts and dependencies; binds to loopback and returns exit 1 on failure. Temp-directory manual checks passed for missing environment, missing configuration and missing accounts. No automatic install/import/setup added.
- Syntax: .venv/Scripts/python.exe -m compileall -q app.py analysis.py auth.py charts.py database.py seed_data.py setup_users.py tests — passed.
- Changed-file secret scan found only environment-variable reads, password widget and synthetic test sentinels. No .env, users.json, workbook, SQL schema or importer changes included.
- M4 commit: 3e137416a56d20b0780b87bfd1e4b81cabbf9f3e. Next: open owner-review PR, verify fresh CI, record final commit and outstanding local acceptance.
- M3 [!] means exact original lecture PDFs unavailable; code/tests complete against supplied outline. M4 [!] means real SQL save/restart and browser visual checks unverified; automated page/chart tests pass. Type checker not installed/configured; syntax/runtime tests used, no extra dependencies introduced.

### 2026-12-08 Africa/Cairo — M6 automated delivery verified; owner acceptance PENDING
- Draft PR: https://github.com/ENG0Abdulrahman0Ali/FCI-ZU-RetailPulse/pull/2 (open, not merged).
- Implementation head: ae03328bd515a4d221ff919663bf3005024a51c5. GitHub Actions run 48075792372 / job 147510309421: SUCCESS; compileall passed; 33 tests passed in 7.660s. Local matching suite: 33 passed in 35.427s.
- Reviewed all 11 PR file paths and relevant code diffs. No changes to SQL schema, seed_data.py, requirements.txt, source workbook, .env or local account files. No secrets added; test passwords are synthetic only. No data writes, reimport, merge, public deployment, visibility or collaborator changes performed.
- CI warnings remaining: expected AppTest bare-mode ScriptRunContext notices and preexisting GitHub Actions Node deprecation. No new chart or Streamlit width deprecations in final tests.
- Resume: verify latest documentation-only checkpoint CI, then owner review. Real SQL save/restart is UNVERIFIED: environment lacks owner's G: project, local SQL configuration and credentials. Do not run schema/import scripts. Obtain backup and explicit owner authorization before any live test insert/update.
- Exact lecture alignment and browser visual/accessibility review remain UNVERIFIED. HTTP loopback health check timed out; temporary server stopped. No claim of visual certification or measured full-dataset performance.

### 2026-12-11 Africa/Cairo — M3 exact lecture-PDF alignment DONE
- Reviewed the user's seven Data Analysis PDFs. LEC1 introduces data analysis and decision support; LEC2 covers data understanding, loading, preprocessing, univariate analysis and IQR; LEC3 expands cleaning, missing/duplicate/outlier handling and transformation; LEC4 covers skewness and kurtosis; LEC5 visualization; LEC6 GroupBy/aggregation; LEC7 probability and conditional/Bayes rules.
- Compared those topics with the PR branch's app.py, analysis.py and charts.py: the UI demonstrates source understanding and quality checks, non-destructive derived fields/scaling, IQR diagnostics, descriptive distribution statistics, charts, country/product aggregates and invoice-level empirical probability.
- README.md now includes an LEC1–LEC7 coverage table. No code behavior, tests, SQL schema or data changed in this milestone.
- Documentation commit: b5c2987d6b249ab7440cf90be7a68c2f29e1c3dd. Tests were not rerun for this documentation-only update; prior 33-test result remains historical evidence, not a claim about this commit.
- No SQL connection, import, schema change or data write was performed.
- Next: owner visual review and local role acceptance. Live persistence verification remains pending; any agent-written test row requires explicit approval and backup.
