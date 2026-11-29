# Ticket 001: Security propagation from starter canonical copies

**Status:** Resolved (local propagation)
**Created:** 2026-11-29

## Summary
Propagated canonical security fixes from `biofool/starter`:

- `scripts/jev_review.py` — replaced with canonical 2026.11.29b exactly:
  fixed OpenRouter Decisions endpoint, redirect following disabled (urllib
  forwards `Authorization` cross-origin), exactly one explicit env key.
  Note: this repo's copy previously claimed to be the canonical source; the
  canonical home is now `biofool/starter/scripts/jev_review.py`.
- `.claude/hooks/post_edit_lint.py` — replaced with canonical: PATH-only ruff,
  no repo-controlled `.venv` execution.

Not applicable here: `scripts/scan_secrets.py` absent (not added per policy),
`.devin/skills/bx/SKILL.md` absent, no temp-admin wording in `AGENTS.md`,
`.claude/settings.json` has no high-risk wildcard approvals.

## Verification
- `python3 -m py_compile` on changed Python files — pass
- `python3 scripts/jev_review.py --selftest` — pass
- `git diff --check` — clean

## Remaining owner action
- Push the commit when ready (agent does not push).
- If `scripts/check_vendored_drift.py` or docs here reference this repo as the
  canonical jev_review home, update them to point at `biofool/starter`.
