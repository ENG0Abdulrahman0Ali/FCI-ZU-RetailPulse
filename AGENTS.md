# AGENTS.md — RetailPulse coding-agent contract

This repository is a **private, local university Data Analysis project**.
Read `docs/CODEX_WORK_ORDER.md` and `docs/IMPLEMENTATION_PROGRESS.md` first.

## Non-negotiable rules
1. **Think/audit before coding.** Inspect source, available course lecture material, tests, SQL schema and README. Log findings first. Do not infer that the latest GitHub CI validates an actual local SQL Server/Streamlit run.
2. **Update `docs/IMPLEMENTATION_PROGRESS.md`** after finishing EACH milestone, with status, files changed, commit SHA, tests, blockers and next action. No claimed progress without evidence. A partially completed task stays IN_PROGRESS or BLOCKED, not DONE.
3. Create a feature branch `codex/retailpulse-v2-audit` (reuse if present); use small reviewable commits. **Do not force push, delete data, reset hard, merge to main, expose the repository, or deploy publicly.** Open a PR only when tests pass and ask for owner approval before merge.
4. Preserve **541,909 original rows** in `RetailPulseDB.dbo.Sales`, including returns, missing CustomerIDs and negative prices. No reimport on the user's machine; no alteration of `Source='dataset'` raw rows. No breaking SQL migrations. All DB actions that can write, delete or change schema require explicit user approval and backups.
5. Never commit `.env`, database passwords, `config/users.json`, logs containing secrets, real personally identifiable customer data exports, or local `.venv`. Keep repository **Private**; do not add collaborators. Avoid adding external tracking beyond the preexisting README badge.
6. Stay **within the seven FCI-ZU Data Analysis lectures** and the practical rubric: real dataset, full dashboard, new transactions saved and reflected in results. Do not add ML, cloud deployment, SaaS/auth provider, complex ERP, paid services or unrelated features.
7. Implement three local roles (Admin / Analyst / Viewer) with role-restricted pages; make the limits of Streamlit app-level authentication clear. Any security-sensitive changes require negative tests. Never hardcode demo credentials.
8. Prefer Python 3.11, Pandas, Matplotlib, Seaborn, Streamlit, SQL Server Express/pyodbc. Local Windows path is `G:\FCI ZU\FCI - ZU 4\FCI - ZU .4,1\M4 - Data Analytics\SEC\RetailPulse`. Do not assume access to the user's Windows machine.
9. Screenshots, UI/UX improvements and README content must describe **implemented and tested** functionality accurately; no fake screenshots, false visitor counts, or invented user/team names.
10. If blocked by missing permissions, missing private files, runtime credentials, tool support or an ambiguous destructive action: write `BLOCKED` with exact request and stop only that task. Keep doing independent safe tasks when feasible. **Never bypass prompts or grant permissions yourself.**
11. Before declaring done: syntax checks, unit tests, smoke tests for authentication/pages/charts, no-secret Git audit and (when local Windows + SQL Server available) end-to-end save/reload test. Report anything untested explicitly.

## Required progress protocol
At start: mark M0 IN_PROGRESS. After each meaningful action update the progress file and commit. Use:
`[ ]` pending, `[x]` confirmed completed, `[!]` blocked with rationale.
Record concise timestamp with timezone, branch, relevant commits, exact command + test result, next milestone.
Finish with owner-facing summary and a PR; **never self-approve**.
