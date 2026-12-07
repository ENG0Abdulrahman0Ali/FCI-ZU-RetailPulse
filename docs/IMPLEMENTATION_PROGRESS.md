# RetailPulse Implementation Progress — persisted checkpoint

> Tracking for a coding agent. This file is intentionally separate from the student-facing README. **The coding-agent session has NOT been launched from this ChatGPT turn.** The checkpoint is a prepared handoff, not an asynchronous completion claim.

## Handoff metadata
- Repository: `ENG0Abdulrahman0Ali/FCI-ZU-RetailPulse` (**Private**)
- Main branch last observed: `9e4b39956c655015bfbc927daae6306daac51744` (2026-12-07, before this checkpoint commit)
- Suggested work branch: `codex/retailpulse-v2-audit`
- Scope: [CODEX_WORK_ORDER.md](CODEX_WORK_ORDER.md) and root [AGENTS.md](../AGENTS.md)
- Dataset: `RetailPulseDB.dbo.Sales`, 541,909 original records were verified by the user; **DO NOT reimport**
- Tool execution: No independent Codex/Astra runner connected to this chat; **NOT STARTED**
- Last checkpoint author: ChatGPT (handoff preparation), 2026-12-07 Africa/Cairo

## Checklist
- [x] H0 — Confirm repository is Private and accessible through connected GitHub integration.
- [x] H1 — Review latest app/auth/analytics code, README and CI history enough to prepare the brief.
- [x] H2 — Record requirements, safety gates, acceptance checks, and resumable process.
- [ ] M0 — Codex audit of code, lectures (if accessible), risks and prioritized plan.
- [ ] M1 — Baseline tests and reproducible smoke-test harness.
- [ ] M2 — Login/role checks with negative tests and usability review.
- [ ] M3 — Course-aligned data pipeline clarity and data quality/EDA accuracy.
- [ ] M4 — Dashboard/charts correctness, performance and manual-sales flow.
- [ ] M5 — README polish / Windows startup / privacy notes.
- [ ] M6 — CI + local verification (if possible) + owner-reviewed PR.

## Known risks to verify during M0
- CI checks 9 **unit tests** + syntax only; not a complete local SQL Server/Streamlit smoke test.
- Auth is **local app-level**; SQL Server permissions are from the Windows account, not per-role database users.
- The complete dataset has 541,909 rows; assess memory/rendering performance.
- Source workbook and manual test records must never be silently deleted/changed.
- The viewer counter in the README is not a verified unique visitor metric.

## Current status
- **AWAITING_AGENT_LAUNCH** — handoff documents prepared; no Codex/Astra work has started. Do not count milestones M0-M6 as done.
- Next action: open this private repo in an available Codex coding session, request to follow root `AGENTS.md`, read `docs/CODEX_WORK_ORDER.md`, and update this file after EVERY milestone.
- Permissions: none granted for destructive changes, merge, deploy or private-account changes.
- Blocker if running from here: no direct Codex/Astra task-launch capability in the connected tools.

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
