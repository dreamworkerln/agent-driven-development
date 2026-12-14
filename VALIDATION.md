# Validation of the template and its adoption

## Status and scope

P1 integrates policies/templates; the target tools are not yet implemented.
Distinguish historical starter 0.1 results, documentation smoke checks on
the current snapshot, new-tool unit/integration tests, and practical pilot
acceptance. Record actual revision, commands, results, environment and
limitations. A successful mechanical checker is not product acceptance.

## Existing checker (0.1 compatibility)

Until P2, the available checker and regression tests are:

```sh
python3 starter/tools/check_docs.py --root starter
python3 -m unittest discover -s tests -v
```

This checker is Python 3.9+ stdlib, read-only. It checks root entry points,
local Markdown link targets, reachability of docs/, unique numeric ADR IDs,
ADR status/replacement and structured L2/L3 fields; warns for large AGENTS.
Scope: inline Markdown links/reference definitions, excluding fences/inline
code, relative paths/URL escapes. It does not check heading fragments,
raw HTML, GitHub-specific slug rules, arbitrary extensions or external URL
availability. Linked directories with README.md route to it. Only root
entry points and docs/**/*.md are scanned. Index README exempt from
architecture metadata. It does not implement TODO/REVIEW/evidence schemas.
Preserve existing seven regression tests when renaming/extending.

## Target mechanical checks (after P2–P5 implementation)

From methodology root:

```sh
python3 starter/tools/docs.py --root starter check
python3 starter/tools/tasks.py --root starter check
python3 starter/tools/reviews.py --root starter check
python3 -m unittest discover -s tests -v
```

In a migrated project, use tools/docs.py check, tools/tasks.py check,
tools/reviews.py check from root. index commands intentionally write
generated inventory, never run automatically as part of read-only check.
Review not activated and no references -> INFO; real broken references
remain ERROR. External evidence availability/integrity explicitly
requested for selected records, not all storage. Diagnostics ERROR,
WARNING, INFO, SKIPPED; exit 0 formal integrity only, 1 violation,
2 usage/config/unavailable explicit check.

## Required verification matrix

| Area | Scenarios |
| --- | --- |
| Documentation | Existing regressions, local links/anchors, fences/examples, root boundaries, reachability, managed records |
| Shared JSON | duplicate keys, unknown fields, dates, types, NaN, malformed sections |
| IDs | active/archive, wrong directory ID, missing main file, duplicates, retired/reservations, concurrent creation |
| TODO | state combinations, dependencies/cycles, scheduling, aggregate gates, closure, historical reopened dependency |
| REVIEW | target/dirty snapshot, finding schema, status/verdict, triage/backlinks, history/reassessment, invalidated verdict, historical import |
| Inventories | deterministic output, empty activation, stale repair, manual bytes/CRLF, malformed markers, concurrent edits |
| Evidence | internal locator, missing mapping/manifest/file, symlink/traversal, size/hash mismatch, no digest, large data not read by default |
| Review exchange | repeated identical import, distinct pass/addendum, original provenance, unsafe archive paths, lost external package with preserved record |
| Migration | synthetic legacy records, preserve IDs/history/constraints/links/results, separate Recipe/Result/Run |
| CLI and portability | actual subprocess calls, exit codes, UTF-8/space paths, no writes from read-only commands |

Test real production functions with unittest and temporary directories.
No new mandatory CI. External import is authorized agent workflow, not a
promised automatic CLI; test its fixtures and actual procedure.
Full acceptance includes independent engineering review of implemented
starter/CLI and evidence of real tests, not just documentation inspection.

## Manual acceptance

- Check all migrated source sections against migration map; preserve decisions,
  formulas, numerical values, safety and approval rules.
- Check owner and boundaries against actual source/test paths; check independent
  architecture Design/Implementation/Verification and TODO/REVIEW domains.
- Verify old task/review IDs, verdicts, origin links, run identities and negative
  evidence. Import does not confirm claims. Check external storage policy.
- Read a few real tasks through L0→L1→relevant L2/L3→L4; record exact files and
  bytes/lines, what was found, gaps and comparison with previous workflow.
- Check reuse/dedup/consistency gates prevent duplicate mechanisms/work and
  do not prohibit legitimate independent scopes. Verify a new agent can
  continue from PROGRESS, inventory and exact checkout without prior chat.
- Verify only permitted files changed, original ref/history is preserved, and
  publication/CI claims have actual evidence. Do not integrate checker into
  required CI without the project's approval.

A successful checker run on the starter is only a template smoke test.
Successful migration and practical usefulness in a real project remain
separate acceptance (P7/P8, explicit owner authorization).
