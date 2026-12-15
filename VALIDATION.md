# Validation of the template and its adoption

## Status and scope

P1 integrated policies/templates; P2 implements docs.py and shared helpers;
P3 implements TODO structural checks and task CLI; P4 implements review
structural checks, shared cross-domain validation and review CLI. External
evidence tooling and integration acceptance remain pending.
Distinguish historical starter 0.1 results, documentation smoke checks on
the current snapshot, new-tool unit/integration tests, and practical pilot
acceptance. Record actual revision, commands, results, environment and
limitations. A successful mechanical checker is not product acceptance.

## Current checker (P2)

Available checker and regression tests:

```sh
python3 starter/tools/docs.py --root starter check
python3 -m unittest discover -s tests -v
```

Python 3.9+ stdlib, read-only. Checks root entry points and optional inventories,
Markdown under docs/todos/reviews (including archive), local paths and supported
ATX heading fragments, docs reachability, numeric ADR IDs/status/replacement,
and L2/L3 fields; warns for large AGENTS. Linked directories with README.md
route to it. Fences, same-line inline code and HTML comments are excluded from
link scanning; supported anchors use lowercase, punctuation removal (underscore
and hyphen retained), whitespace-to-hyphen and duplicate suffixes. Raw HTML,
full GitHub rendering and external URL availability are not checked; unsupported
or unscanned Markdown fragments are reported SKIPPED, source line fragments
check existence only. Symlink trees/documents are not scanned; relative targets
cannot escape the project root. No TODO/REVIEW/evidence semantic validation yet.

### P2 actual validation (2026-12-15)

Baseline candidate 576150488a6e04fbce8891d1184a8f4293d1f1e4:
34/34 starter and test files reconstructed via connector and matched Git blob
SHA; local Linux Python 3.13.5, 26/26 unittest PASS. Additional targeted probes
reproduced a final callback source-change race, inline-code comment false skip,
and read-only CLI bytecode creation. Fixed and covered with regression tests;
also enforced one H1 and reservation recheck at creation. Tested code candidate
[5db04595](https://github.com/dreamworkerln/agent-driven-development/commit/5db04595cea7c4d51f95b0f4acea5dcc26f626f0),
all five modified code/test blobs match local tested bytes. After the starter
README/DOCUMENTATION refresh, reran:

```sh
python3 starter/tools/docs.py --root starter check
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q
```

27 Markdown documents, 0 errors, 0 warnings, 0 skipped; 30/30 tests PASS
(7 preserved legacy + 23 new). CLI subprocess test removes the bytecode env
flag and checks file set and contents in a copied checkout; exit 0/1/2 tested.
Tested starter README blob 912cc94db40c832195ed603c213c11bc41511c41,
DOCUMENTATION blob 09ec60bff5f419561207a1c183e24cde0e4ac5f1.
No CI, Python 3.9 runtime or Windows test; full integration/independent IAR
remain P6. Shared helpers perform structural checks and optimistic rechecks,
not distributed locking or semantic acceptance.

## P3 actual validation (2026-12-15)

Code candidate [42e26e9](https://github.com/dreamworkerln/agent-driven-development/commit/42e26e9597399db6b66fd50cf0333f675efd4114), based on b8dd8e79d15b00e3bef947fd59c1ca4c3c4ded66.
Linux, Python 3.13.5; local reconstructed starter/tests, no CI. Commands:

```sh
python3 starter/tools/docs.py --root starter check
python3 starter/tools/tasks.py --root starter check
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q
```

Results: 27 Markdown documents, 0 errors/warnings/skipped; empty starter
TODO inventory matches (0 records); 42/42 tests PASS (30 existing + 12 new,
including subtests). Repeated after starter documentation changes.
P3 fixtures exercise strict schema and aggregate gates, graph depth/cycles,
I1 historical dependency, I3 invalidated review gate, I4 reciprocal triage,
archive/body/gate references, reservation ownership, progress/order refs,
stale repair, manual CRLF preservation, source/new-record conflict detection,
actual CLI new/index/check/search/show/ready/blocked/graph and read-only files.

Tested changed Git blob identities:
- task_model.py: a586914214a224c6ce92cc33b1420802075e1f4a
- tasks.py: 0d28e11bf4107383148e29b9c4899fc02b66963e
- markdown_support.py: 01046f24d552b26f94be7a69a6d777ccbb165f21
- test_tasks.py: 2aceeec2014d33f73a7588f09bed4dcad410fc05
- starter/README.md: 0219d722a407755fb22d0c3434eee256817ddeca
- starter/docs/development/TODO_MANAGEMENT_POLICY.md: 320e1d860ef2848d528cd0e63bf598847eb8e36b

P3 is structural, not an engineering acceptance. Review checks currently
cover direct gates and reciprocal links, not the full P4 schema/history.
The evidence command reports gate references and deliberately exits 2;
P5 will implement locator/availability/hash checks. Search follows linked
Markdown within the task directory; external raw evidence is not read.
No runtime test on Python 3.9 or Windows. No independent review yet; P6
will test full integration, migration and semantic boundaries.

## P4 actual validation (2026-12-15)

Tested candidate [94472d5](https://github.com/dreamworkerln/agent-driven-development/commit/94472d5a97dcd10ba9b4866c83dac3f8e0170191), based on afb157323b11739b09737f0420a9dfd3b370271e.
Linux, Python 3.13.5. Reused the verified local P3 snapshot (37/37
starter/test Git blob SHA matched), 42/42 baseline tests PASS. Changes
include reviews.py, review_model.py, shared record_validation.py, common
atomic_create, task_model/tasks refactor and test_reviews.py. The existing
P3 review fixture was made valid under the full P4 schema; no test removed.

Final local commands:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q
python3 starter/tools/docs.py --root starter check
python3 starter/tools/tasks.py --root starter check
python3 starter/tools/reviews.py --root starter check
```

54/54 tests PASS (42 previous + 12 new; full run 53.287 s). 27 Markdown
documents; 0 errors/warnings/skipped. TODO empty inventory valid. REVIEW
not activated INFO (0 records, exit 0); no fictitious record or inventory
in starter. Local starter/test snapshot includes the updated starter
README and TODO/REVIEW policies.

P4 tests cover status/verdict/target/conditional fields, historical unknown
provenance and findings (preserved RED/unknown status), Audit Coverage,
finding labels/identities/JSON, triage states, archived reviews and
reservations, direct/cross-domain checks, branch/merge history and cycles,
reassessment and addendum evidence refs, optional activation and dirty new,
stale inventory/CRLF/manual bytes, activation/write race detection and
read-only subprocesses. Existing P3 invalidated-review and reciprocal
links tests remain in the full suite. Same parser and checks run from both
domain CLIs. No semantic assessment, automatic triage, or historical
verdict rewriting is performed.

Changed tested Git blob identities:
- common.py: ae036a071b5c348e60c173cfa06032b2db04efb7
- record_validation.py: 40d64b0e9c5ce4d534114edbf8097d5c4846f7f2
- review_model.py: 5818b715394f07e39cfc8a7a1da601343019370c
- reviews.py: 9c02b088517d9df76fab7ba40c25072992271112
- task_model.py: 122ab336f1cc0e2b7b6e359d2ee8da6f8480c4f1
- tasks.py: 453d869261d3817b578cd95dc90cb3e084d22b47
- tests/test_reviews.py: 8afbb0af3e5303eb40143baadcc5a36fd12129e9
- tests/test_tasks.py: ac9caacace571b45dadebf2798f6feea09e5a676
- starter/README.md: 5680981008a358d8d87696f692a0a2a6aac56734
- starter/docs/development/REVIEW_MANAGEMENT_POLICY.md: 463e5f153b8b2100a1bf398d4a0025b854a2b597
- starter/docs/development/TODO_MANAGEMENT_POLICY.md: 47cceff36266024a202b780ae64b60b2fd4f049c

All changed blobs match the locally tested bytes; unchanged starter/test
files match the verified baseline (41 files total). First inventory
activation uses a same-directory temporary file and an exclusive hard
link to avoid overwriting an existing file; filesystems without hard-link
support fail instead of silently falling back to unsafe overwrite. No
Windows/Python 3.9 runtime or unsupported-filesystem test. New IAR
starts with NOT_CHECKED coverage; missing --contracts requires manual
completion before proceeding. No CI or independent IAR. Evidence
availability/hash/locator validation is P5; evidence commands still exit
2 SKIPPED. Review exchange remains an authorized manual workflow, not an
implemented archive importer. Full migration/integration and independent
review remain P6.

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
