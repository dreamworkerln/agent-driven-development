# Validation of the template and its adoption

## Status and scope

P1 integrated policies/templates; P2 implements docs.py and shared helpers;
P3 implements TODO structural checks and task CLI; P4 implements review
structural checks, shared cross-domain validation and review CLI. P5
implements evidence structure/availability/hash checks. Integration and
independent engineering acceptance remain pending.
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

## P5 actual validation (2026-12-15)

Tested candidate [61edd40](https://github.com/dreamworkerln/agent-driven-development/commit/61edd40a5a61d8acc6cbf9a335a5431722d6fb28), based on a95d9778c84d95cabff6f43da6d4324c21e90375.
Linux, Python 3.13.5. All 41 baseline starter/test files match Git blob
SHA. After connecting the P5 evidence module, all 54 existing tests passed.
Final run with 14 new tests and updated documentation:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q
python3 starter/tools/docs.py --root starter check
python3 starter/tools/tasks.py --root starter check
python3 starter/tools/reviews.py --root starter check
```

68/68 tests PASS, 73.794 s. Documentation 27 files, 0 errors/warnings/skipped;
TODO 0 records, valid empty index; REVIEW inactive INFO, exit 0. No external
journal was opened during ordinary structure checking. Tests use synthetic
temporary runs/packages, not the owner's production journals. Test coverage:
strict locator/manifest fields, missing/unavailable mapping and run, malformed
manifest, selected artifact scope, size/hash mismatches and missing digest,
integrity error precedence, local/absolute paths, symlink/traversal and
regular-file checks, recursive compact evidence links with cycle termination,
gate and snapshot evidence, typed finding selection, review package evidence,
permission failure (mock), change during verification, invalid dirty snapshot
locator, bounded 1 MiB streaming and no content read on availability.
P3/P4 evidence tests updated for no-artifact INFO exit 0 (not a fake PASS).

Changed tested Git blob identities:
- evidence_support.py: a6fa5688a57ef7ef779201beed64e5661444bac0
- task_model.py: 54e620a56336482e0246459b8c918e278ea1162e
- tasks.py: 615e5ae2dba4fcf16b42bc49697c4d4e13063b2d
- reviews.py: 7e8c32194949dc827eb3bd3df00c0bf78796fb29
- tests/test_evidence.py: 5b643d8fcd1972f5cd50ed8b5e9129cecbd08392
- tests/test_reviews.py: a13c1b17f87328485cdd20e50fc57cde92c1eac8
- tests/test_tasks.py: 23312b3376c8ff4f4e91fffd9a59137d8d2d1cd3
- starter/README.md: 2fd90777bf9fe2c924a41c2ca0d5e415cc5de2f8
- starter/docs/development/EVIDENCE_POLICY.md: dbb70e8af1e3284d59c434e2440369d078d09c60
- starter/docs/development/REVIEW_MANAGEMENT_POLICY.md: 1bf55de34158102267c9c89002b1bb54af0721b1
- starter/docs/development/TODO_MANAGEMENT_POLICY.md: 74f13c701f43af1352f6192f6bcf4563a641dceb

All 43 starter/test files match the tested snapshot. Also parsed all 15
Python source/test files with ast.parse(feature_version=(3,9)) on 3.13.5;
syntax only, not a 3.9 runtime test. No Python 3.12/3.9 runtime or Windows
validation, no CI. Owner reports local Python 3.12.15; use its actual
interpreter executable and record version/platform, commit, command and
result, for example:

```sh
python3.12 --version
python3.12 -B -m unittest discover -s tests -v
python3.12 starter/tools/docs.py --root starter check
python3.12 starter/tools/tasks.py --root starter check
python3.12 starter/tools/reviews.py --root starter check
```

No required package installation. Do not infer success before executing.
The stated Python 3.9+ target stays unchanged. On Windows, symlink or
hard-link test setup may require supported filesystem/permissions.
Artifact checks detect changes during individual file verification but do
not promise atomic external multi-file snapshot or protection against hostile
concurrent directory replacement. The structure checker is global; explicit
artifact verification is scoped to the selected record's evidence chain.
P6 integration/migration and independent review remain outstanding.

## P6 initial targeted checks (2026-12-15; PARTIAL)

Target [eddbeb0](https://github.com/dreamworkerln/agent-driven-development/commit/eddbeb0a787e3aba1df8777297985cf444d85d3f).
The 15 Python code/test blobs match P5 (d188eb4b74cf4116ced60fc04d0b75459952186b).
This session could not access the earlier local snapshot; direct Git clone
and repository ZIP retrieval failed. Connector source is available.
Reconstructed exactly three production files locally and confirmed
git hash-object against the target tree:
common.py ae036a071b5c348e60c173cfa06032b2db04efb7,
markdown_support.py 01046f24d552b26f94be7a69a6d777ccbb165f21,
docs.py 4bf94c387753807b00db98cdcf936567be2f98f7.

Linux/Python 3.13.5, actual targeted checks (not the 68-test regression
suite, not the full starter or independent IAR). Nine temporary-fixture
unit tests of common.py passed: valid JSON, nested duplicate keys,
nonfinite numbers, Gregorian date, CRLF inventory preservation,
diagnostic precedence, exclusive-create conflict, source-change conflict
and managed-path traversal/symlink rejection. Six subprocess invocations
of the actual docs.py on a temporary minimal tree with all six mandatory
entry files produced four expected results and two discrepancies:

| Input in AGENTS.md | Expected exit | Actual exit |
| --- | --- | --- |
| Clean heading | 0 | 0 |
| Ordinary missing local link | 1 | 1 |
| Missing link written inside fenced example | 0 | 0 |
| Escaped literal opening bracket (see below) | 0 | 1 |
| Windows drive-relative destination (see below) | 1 (portable-path expectation) | 0 |
| Percent-encoded parent traversal outside root | 1 | 1 |

Reproduction: create the six required entry files with simple headings;
replace AGENTS.md with each case in turn. Run python3 -B tools/docs.py
--root TEMP_PROJECT check with the verified modules.

```md
# Agent
\[x](missing.md)
```

Escaped opening bracket is literal Markdown text, but LINK.finditer
reports missing.md as a link and the checker errors. Investigate correct
escape handling without broadening to a full Markdown parser.

```md
# Agent
[x](C:missing.md)
```

Drive-relative Windows destination is skipped as a URI scheme by
local_link. Investigate the portability contract and distinguish
drive-relative paths from external URLs. Expected exit 1 above is
an engineering expectation, not a newly approved rule.

No production fixes, CI or pilot changes in this partial pass. Full
regression/integration and clean-starter checks require the exact
repository snapshot in the execution environment. Independent IAR
and Python 3.12.15 runtime remain outstanding. Historical P5 68/68
must not be represented as a new P6 run.

## P6 local integration and remediation (2026-12-15; SELF_REVIEW)

GDI 0.8 restored a clean master checkout; base commit
7f203cf04c893172f136a84696630b6317f85a49. No new product, CI or bootstrap.
Owner explicitly authorized ordinary Git commit followed by GDI push.
Three defects fixed under existing contracts, no schema/permission change:

- Escaped opening bracket was treated as a real Markdown link. Shared inline
  link matching now respects odd/even preceding backslashes, supports escaped
  label delimiters and is reused for anchors and ADR replacement checks.
- Windows drive-relative C:missing.md / C: was accepted as an external URI;
  reject single-letter drive prefixes before URI parsing, including already
  rejected absolute/percent-decoded variants. Ordinary HTTPS/mailto unchanged.
- Malformed execution array in a queued TODO caused TypeError in inventory
  processing despite schema diagnostics. Stop inventory rendering/queue
  processing after invalid shared snapshot, preserve ERROR/exit 1 and files.

Regression sensitivity: copied exact base starter/tests via git archive,
added the final integration test file, and ran its escaped_links,
invalid_metadata and nonportable_drive tests separately. All three failed
on base for the above reasons (drive-relative had two failing subcases).
They pass after fixes; six new tests in test_integration.py include heading
label/anchor delimiters, complete TODO/REVIEW CLI gate lifecycle with archive,
historical verdict invalidation, and small legacy migration preserving
TODO_007, REVIEW_009, measured 43 ms, RED and unknown original SHA/author.
Subprocesses run from outside the fixture with --root and UTF-8/space paths;
checks preserve file bytes, missing external mapping exits 2, available
original hashes correctly, lost original exits 1 without rewriting the report.

Final actual Linux/Python 3.13.5 verification:

```sh
python3 -B -m unittest discover -s tests -v
python3 -B starter/tools/docs.py --root starter check
python3 -B starter/tools/tasks.py --root starter check
python3 -B starter/tools/reviews.py --root starter check
```

74/74 PASS (68 preserved + 6 new), 117.900 seconds; previous intermediate
73/73 PASS in 109.336 s before the final anchor regression and fixture
refinement. docs.py: 29 Markdown documents, 0 errors/warnings/skipped;
tasks.py: 0 records, valid inventory; reviews.py: not activated INFO, 0
records. All three checks exit 0. Python 3.9 AST grammar: 16 files parsed,
syntax only, not a 3.9 runtime test. No 3.12.15 or Windows runtime here.

Tested changed Git blob identities:
- starter/tools/docs.py: babae5292c6773b8bc3f4aef2faf96e4aa8428ab
- starter/tools/markdown_support.py: da68f15869430cde5ca63753333b3eaaee7f2a05
- starter/tools/task_model.py: 140d01fc7da37d7e9fc0da3fed5678e26b8c5e96
- tests/test_integration.py: 917ba9b82635e93e6723926e3f281ef67bc5d42d

Manual Review Exchange self-rehearsal, separate disposable fixture:
request ZIP contained five declared artifacts including exact Git-object
bytes of four selected source/policy/template files at the base SHA;
verified request/response manifests, sizes, digests and selection. Two
synthetic responses preserved unchanged with provenance and locators;
identical digest + original ID reused one canonical record, distinct pass
received REVIEW_002 with previous_reviews, prior RED unchanged. Rejected
traversal, symlink, duplicate path and over-limit archive entries before
extraction using fixture-specific preflight. All three real checkers,
review history, two explicit hashes and missing original (exit 1, ordinary
check still exit 0) behaved as expected. First transport rehearsal used
working-tree source bytes; the repeated pass used exact Git objects and is
the one supporting target identity here. This is a manual procedure exercise
with synthetic claims, not production import implementation, full archive
security coverage or an independent review. No fixture archives committed.

P6 remains PARTIAL until independent IAR and resolution of blocking findings;
separate runtime portability checks remain open. Real-project workflows and
migration stay P7. Next: review the committed candidate, fix findings and
recheck; do not claim practical acceptance from these tests alone.

## P6 follow-up SELF_REVIEW (2026-12-15; RED, partial scope)

Target: `3af573a708a999ced0866eff0862c7ce7402dcd0`, clean master restored
through GDI; implementation author is reviewer, not independent. Base
`7f203cf04c893172f136a84696630b6317f85a49` is the preceding P6 revision;
no assertion that findings below were introduced by that delta (origin
UNKNOWN until differential reproduction). Scope: actual shared Markdown,
TODO/REVIEW models and CLI, evidence traversal and prospective record
creation against TECHNICAL_CONTRACTS §§3–8, TODO/Review/Evidence policies,
TOOLING and REVIEWER. Linux/Python 3.13.5, disposable copies of starter,
real subprocess calls; no edits to production code or tests. Existing
74/74 is the preceding P6 test run, not a new suite run in this pass.

| Direction | Method / scope | Status | Evidence / limitations |
| --- | --- | --- | --- |
| Contract and functional correctness | Trace selected real paths; run negative cases and controls | PARTIAL | F001–F003, G01–G03 below |
| Regression / integration | Same fixtures with plain vs code label, direct vs indirect review evidence | PARTIAL | Paired results; not full BASE..TARGET regression attribution |
| Error propagation, partial failure, integrity | New records, unavailable and corrupted evidence | PARTIAL | F001/F002; no full fault-injection campaign |
| Concurrency, resources, portability | Read shared helpers and path logic | PARTIAL | No new race/stress or Windows/3.9/3.12.15 runtime checks |
| Documentation / workflow | Compare relevant contracts and actual CLI | PARTIAL | F003, G01–G03; real-project usability remains P7 |
| Test sensitivity / maintainability | Targeted missing cases and implementation trace | PARTIAL | Not a full suite rerun or complexity audit |
| Independent IAR | Separate agent | NOT_CHECKED | This is SELF_REVIEW; independent report pending |

### F001 — Inline code stripping silently omits evidence and invents links

HIGH / VERIFIED / DEFECT / origin UNKNOWN / acceptance-blocking.
Location: `starter/tools/markdown_support.py` lines 101, 136–142;
`evidence_support.py` `compact_links`, `EvidenceCatalog.scan`;
`docs.py` consumes the same destinations. Contract: TECHNICAL_CONTRACTS
§§6,8 and EVIDENCE_POLICY discovery/integrity; ignore code *examples*,
but check actual ordinary inline Markdown links and explicit evidence.

Reproduction on clean temporary starter: valid DRAFT/OPEN/NOT_RUN
TODO_001_CACHE with Description; add the following section:

```md
## Evidence

[`result`](result.md)
```

Create `result.md` next to TODO.md with H1 and Evidence Locators JSON
`{"runs":[{"storage":"experiment_journal","run_id":"RUN_001","manifest":"run.json"}]}`.
With mapping absent, `tasks.py --root FIXTURE evidence TODO_001 --hash`
returns 0, `INFO: no declared artifacts; no artifact integrity check
applicable`. Replace only the label by `[result]`: returns 2, storage
not configured. Stronger control: configure experiment_journal to a
real temporary external directory, create RUN_001/log.txt containing
three bytes `bad`, and run.json with matching run_id and an artifact
entry for log.txt, size 3, SHA-256 of three bytes `yes`. Code label
again returns 0/no artifacts; plain label returns 1 SHA-256 mismatch.
`docs.py check` also returns 0 for a code-labelled link to missing.md,
versus 1 for the same ordinary label. Conversely, the Markdown literal
`[x]` followed by an inline code span containing `code`, followed by
`(missing.md)` is not a link; the current parser deletes the span and
both docs.py and tasks.py evidence report a missing target (exit 1).
No malicious concurrency or special filesystem required.

Impact: actual corrupt or unavailable artifacts skipped, false successful
mechanical integrity result, false errors on ordinary text. The root
cause is deleting spans *before* recognizing link boundaries. AC: real
links with code labels are checked/discovered like plain labels; inline
code examples and literal separated text do not create links; repeat
corrupt/missing/available controls through production CLI and preserve
P6 escaped-link and anchor regressions. Do not broaden to a complete
Markdown renderer unnecessarily.

### F002 — New record commands can successfully create invalid locators

MEDIUM / VERIFIED / DEFECT / origin UNKNOWN / acceptance-blocking for
safe creation. Location: `tasks.py` lines 92–101, `reviews.py` `new_review`,
`record_support.py` `create_record`, `evidence_support.py` structure pass.
Contract: shared locator schema and safe record creation, full record
schema validation in create_record caller contract. Reproduction: on
separate clean starter copies, run tasks.py new with title `Bad locator`
and `--description` containing `Actual problem.` followed by a Markdown
Evidence Locators section with fenced JSON `{"local":[{"path":"../escape"}]}`.
For reviews.py new use the same appended section in `--scope`, with valid
CODE_REVIEW, reviewer agent, INDEPENDENT, repository fixture, full SHA of
40 `a` characters, CLEAN, contracts `Actual contract`. Both actual new
commands returned 0 and created TODO_001/REVIEW_001 respectively; subsequent
same-domain check returned 1 `unsafe/nonportable relative path: '../escape'`.
The generated record blocks ordinary shared structural operations until
manual repair; not just the expected stale inventory after new.

AC: either reject unsupported structured input or validate the full
prospective record using shared schema/discovery before filesystem mutation;
invalid supplied locators cannot create records or consume IDs. Test both
entrypoints and a valid input control. Do not claim arbitrary Markdown
semantic validation or implement a new transaction subsystem.

### F003 — Linked acceptance criteria conflict with local-only checker

MEDIUM / VERIFIED behavior, LIKELY contract inconsistency / origin UNKNOWN /
blocking status to confirm when resolving. Location: `task_model.py` 85–99;
TECHNICAL_CONTRACTS §3 body allows links identifying substantive details;
TODO_MANAGEMENT_POLICY Body and lifecycle says link substantive details.
Fixture: ACCEPTED/IMPLEMENTED/NOT_RUN TODO, Scope and Acceptance Criteria;
replace `- AC-01: no data loss.` by `[Detailed criteria](criteria.md)`;
create adjacent criteria.md with H1 and `- AC-01: no data loss.`. Actual
tasks.py index exit 1 `Acceptance Criteria: require unique local AC
definitions`. A direct AC-01 list is accepted. Local IDs are necessary,
but what "local" means for detailed linked content must be consistent.
Impact: unnecessary duplication or rejection of valid decomposition.
AC: resolve the existing rule consistently (support referenced substantive
AC with stable IDs and duplicate detection, or explicitly document the
required small local ID list with linked details); no duplicate normative
AC text or unnecessary global search. Not proposing a new mandatory schema.

### Additional validation gaps / ambiguities (not established blockers)

G01 (HIGH potential impact, verified behavior, semantic limitation):
`review_model.py` `check_reviews` maps gates only by the immediate evidence
path (lines 316–337). An ACCEPTED/IMPLEMENTED TODO with PASS gate directly
pointing to a GREEN REVIEW with VERDICT INVALIDATED addendum fails index
(exit 1), as required. Point the same gate instead to compact result.md
whose only Evidence link is that review: both indices and both checks
return 0. The historical report stays GREEN + Invalidated. This is a
potential indirect invalidation gap; a generic link may be background
rather than the basis of acceptance, so do not blindly propagate verdicts
through every evidence link. Clarify/verify how the actual acceptance basis
is represented; no new PASS can rely solely on explicitly invalidated
review evidence. Similar historical incomplete direct control correctly
returned exit 1. Distinguish semantic manual review from formal validation.

G02 (MEDIUM potential, verified behavior): compact result path `alias.md`
symlink to an ordinary adjacent `real.md` is accepted by tasks.py index and
evidence --hash (0, no declared artifacts); docs.py check warns symlink
source skipped but exits 0. `local_link` resolves before `TaskStore.read`
checks managed_path. No escape from root demonstrated; artifact paths have
separate safe_stat protection. Determine whether to reject all symlink
components for managed compact evidence or explicitly distinguish internal
aliases from artifacts; preserve root containment and avoid untracked
retargeting during snapshots. Do not infer hostile filesystem protection.

G03 (LOW, verified behavior, semantic limit): a COMPLETE GREEN review with
Findings containing only `TBD` passes reviews.py index and check, triage
NOT_REQUIRED. Policy says structured or explicit none; code only requires
nonempty text when no structured findings. This cannot be reliably solved
by classifying arbitrary prose. Consider explicit placeholder check or
clarification/manual review; no new required grammar assumed. Additional
Markdown scope boundary: a reference-style evidence link with definition
under a different heading passes docs.py and is not followed by evidence
--hash (0, no artifacts); reference definitions are documented, usage
resolution across sections not clearly promised. Clarify supported
subset or handle real references when needed; do not silently claim
full Markdown support.

Assessment: RED for the reviewed technical scope because F001 establishes
an integrity blocker (F002 also requires safe-new remediation). This is
not an independent verdict or complete IAR; F003 and G01–G03 need
appropriate adjudication, not automatic policy expansion. No changes to
starter/tools/tests, no new TODO/REVIEW subsystem, CI or pilot actions.
Independent agent receives target 3af573a and original REVIEWER scope,
not these findings before its own analysis, to reduce anchoring. Compare
reports, resolve material findings and reproduce failing baselines before
fixing, then rerun actual tests. P6 remains open.

## P6 independent IAR and combined remediation (2026-12-15)

Independent report: [AUDIT_P6.md](AUDIT_P6.md). The supplied file
was originally preserved byte-for-byte. Its original SHA-256 is
`a4fcc066386cbf10acac425b6fde9e11be46292f0effe8e122a33ab010d45412`.
Original verdict RED, eight findings, three acceptance-blocking. The
reviewer's `.git` was empty; do not rewrite that provenance limitation.
The reviewer reported 74/74 PASS on Linux/Python 3.12.3 (19.963 s), three
starter checks exit 0, 22 help invocations exit 0 and 16 Python files
parsed with the 3.9 grammar. These are supplied independent results,
not this implementation agent's run. Recomputed the report's manifest
from `git ls-tree -r --name-only -z 3af573a` and `git show` of each file:
76 sorted `sha256sum`-style lines `DIGEST  ./PATH\n`, UTF-8, produced
`ead0804c9d06998f579a82801b6ed09904d07925e8a959815afdcd89c74f73c6`,
exactly the reported aggregate. This confirms the reviewed file content
matches the whole Git tree of `3af573a708a999ced0866eff0862c7ce7402dcd0`,
not that the external reviewer had Git metadata or ran BASE..TARGET.

Owner authorized remediation after comparing the independent and
follow-up self-review findings. Base `96273c8b8ac8a9813cd8979e3eeacbe426e53532`
restored/confirmed through GDI; same production/test base as audited.
No change to D1–D37 core decisions, no new subsystem or synthetic project.
The following IDs distinguish the two reports. "Implemented" means local
remediation, not an independent finding reassessment or GREEN.

| Independent IAR | SELF_REVIEW | Remediation / disposition |
| --- | --- | --- |
| F001, F002 | F001, reference observation in G03 | Shared Markdown usage edges preserve code labels, exclude literal code and images, resolve reference definitions document-wide but attach edges to actual usage lines. Docs validates definitions; evidence/search follow uses. ADR replacement/heading anchors use shared parsing. Implemented. |
| F003 | G01 (related) | Direct review-gate compatibility matrix enforced, including INCONCLUSIVE; unknown historical verdict permits only INCONCLUSIVE for applicable direct gate. Implemented. |
| F004 | — | RETRACTED requires explicit supporting evidence pointer plus reason (compact local Markdown/anchor or full finding reference); validate and discover it via existing typed evidence mechanisms. Original verdict/finding preserved. Implemented. |
| F005 | G03 | Fresh COMPLETE requires structured findings or explicit no-findings declaration (`No findings established.` / `No findings.`). Incomplete historical imports remain supported, inventory notes identify structured-only count/coverage limitation. Implemented. |
| F006 | — | Deferred As Needed to actual IQScope P7 use; global structural gate for read-only commands remains documented. Not a blocker. |
| F007 | — | AGENTS/README current-phase routing corrected; starter README identifies pending final independent recheck. Implemented. |
| F008 | — | Added a Validation-only evidence test, and proved it detects the exact mutation from the independent audit. Implemented. |
| — | F002 | Both new entrypoints preflight compact evidence via shared catalog with one prospective main-file overlay; reject invalid inputs before creating directory/consuming ID. New review does not process dispositions/history/addenda; external availability remains explicit. Implemented. |
| — | F003 | Follow direct local Markdown criteria references/anchors from Acceptance Criteria, validate unique task-local AC IDs without duplicating definitions or following arbitrary recursive graphs. Implemented. |
| — | G01 | Warn on indirect PASS evidence reaching invalidated/incomplete REVIEW; direct verdict dependencies must link directly and satisfy strict matrix/invalidation check. Generic links may be historical context; cannot infer substantive acceptance basis or propagate a verdict through every link. Engineering impact review remains required. |
| — | G02 | Reject symlink components before resolving managed compact evidence paths (including internal alias); ordinary docs link root containment retained. Implemented. |

Structural forms chosen above operationalize existing R7, P0 body and
I3 requirements rather than automating engineering judgment. A retraction
pointer is not proof that its content refutes the original finding.
The two explicit no-findings phrases are recognized only for normalized
COMPLETE records without structured findings; no inference from free prose.
For incomplete historical imports, do not invent missing finding IDs.
Canonical rules/examples updated in TECHNICAL_CONTRACTS, existing starter
policies, TOOLING and REVIEW template; no new mandatory guides or roles.

### Local verification of remediation (implementation agent)

Linux/Python 3.13.5. Added 11 tests in the existing cross-CLI integration
suite; updated an old positive RETRACTED fixture to supply its evidence.
Covered reference and code-labelled evidence in both domain CLI, offline/
valid/mismatch/missing artifact outcomes, unused definition isolation,
selected typed finding reference, Validation-only discovery, safe new and
no record created on malformed locators, retraction pointer/anchor,
structured findings/legacy import, all 16 direct verdict/result pairs,
linked AC duplicate detection, compact symlink rejection and indirect
invalidation diagnostics. Existing lifecycle/history/regression tests remain.

Sensitivity checks in disposable trees: ran seven selected new tests on
`git archive 3af573a` plus the new test file; all seven test methods failed
(10 failure events including verdict-matrix subtests), including creation
of invalid locator, acceptance of nonstructured findings, incompatible
INCONCLUSIVE, rejection of linked criteria, and missing typed reference
traversal. The negative retraction/symlink controls saw stale/missing
inventory diagnostics rather than the required structural errors; not
claimed as fresh independent reproductions of those full scenarios.
In a separate copy of the corrected starter/test suite, changed only
`('Evidence', 'Validation')` to `('Evidence',)` in evidence discovery.
`test_audit_validation_only_discovery` failed (exit 1 from unittest):
expected 2, actual 0 / no declared artifacts. On the unmodified candidate
that test passes. This directly addresses independent F008, not a general
mutation score. No mutations applied to actual checkout.

Final `python -B -m unittest discover -s tests -v`: **85/85 PASS**
(74 retained + 11 new; 235.580 s, exit 0). All three actual
`python -B starter/tools/<tool>.py --root starter check` returned 0;
29 Markdown docs, 0 errors/warnings/skipped, valid empty TODO inventory,
REVIEW inactive INFO. AST parse of all 16 Python files with
`feature_version=(3, 9)` passed (syntax only). Static check of 60 selected
root links (including original audit) found no missing targets; not a
full root docs scan. Git diff --check clean. Tested changed starter/test
blob identities:

```text
b6c3ec655f558119656b7da462b4b5f5b9461dac starter/README.md
ef6f421412a1a4d47a77206882761487f68fd023 starter/docs/development/EVIDENCE_POLICY.md
7bb71c488a04bbb4cc6d59a1f0f86e9ce4de23e3 starter/docs/development/REVIEW_MANAGEMENT_POLICY.md
36b5bc8f9a66bfaedf475dc06e55427c3fb73f96 starter/docs/development/TODO_MANAGEMENT_POLICY.md
d2846ef6a92344e37076c0617b9146bec9e0c391 starter/docs/development/TOOLING.md
7d8aafe795e29ecfae57246167fd922fbf3cd7d7 starter/tools/docs.py
f430e0248883e6b9af2f023365ce7b1668dc8246 starter/tools/evidence_support.py
c05c9b700672e89f2491ded16c69417259a2bdce starter/tools/markdown_support.py
c2eea492c6642fd923492ffcdd7ba918b4c67698 starter/tools/record_validation.py
3e6b07deb76f57c7958db9b4743429a2766b6bc4 starter/tools/review_model.py
6743bd66e689ef54430126339c16ee7eae985272 starter/tools/reviews.py
9eaf8c623d45fc790c69f86d656117ff2ed304d8 starter/tools/task_model.py
4c8c2117d0274092fa3c4c1fc06d1c8d3c75cf89 starter/tools/tasks.py
7617f336fc1ae8a52a20ac2ffc591a2d1d0cb3ad tests/test_integration.py
94f5aff1d7819d7bc18cd4f78500100cdfbc94fa tests/test_reviews.py
```

Python 3.12.15 and 3.9 runtime, Windows, hostile concurrent FS mutation,
and real-product workflow usability not checked in this local pass.
Independent post-fix IAR/reassessment remains pending. The original RED
is historical and remains unchanged. No CI, IQScope or LoRa Chatter changes.

## P6 after second RED (2026-12-15, SELF_REVIEW)

[Remediation, decisions, verification and limits](P6_REMEDIATION.md).
Both independent RED reports remain historical evidence. P6 is open.

## Current mechanical checks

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
| Agent workflows (P5.1 → P7) | Real pilot: fresh agent follows AGENTS/PLAYBOOK/TOOLING and local policies; actual permitted actions, outputs, permission boundaries, recovery and handoff without chat context |

Test real production functions with unittest and temporary directories.
No new mandatory CI. External import is authorized agent workflow, not a
promised automatic CLI; test its fixtures and actual procedure.
P6 technical readiness requires real regression/integration checks, small
fixtures (including legacy migration and exchange edge cases), independent
engineering review of starter/CLI and resolution of acceptance-blocking
technical defects. Record untested runtime/platform limitations. P7 practical
acceptance is distinct. No separate synthetic product project.

## P5.1 documentation verification (2026-12-15)

Candidate [c6dd608](https://github.com/dreamworkerln/agent-driven-development/commit/c6dd608d833faaaff6c472492ce3ba455817421c), based on P5 d188eb4b74cf4116ced60fc04d0b75459952186b.
Documentation-only change: TOOLING documents all 19 implemented subcommands;
PLAYBOOK has 20 individually addressable scenarios, WF-01..WF-20.
Checked actual argparse definitions and all 19 subcommand help invocations
on the preserved local P5 code (Python 3.13.5): exit 0 for each.
Static connector inspection of the exact candidate: 7 changed starter
Markdown files, 101 local inline links, 23 heading fragments checked,
0 missing targets/anchors; 7 changed methodology-root Markdown files,
95 local paths checked, 0 missing targets; no unclosed fences detected.
OP-01..OP-10 cover every WF exactly once in the matrix. No Python/test
blob changes or deletions. The static check is limited to this inspected
scope and supported link syntax, not a run of docs.py against the new
snapshot. The 68/68 test result is from P5; the full suite and the
fresh-agent scenario trials have not been rerun/executed in P5.1.
No CI or product/pilot changes. P6 remains the technical readiness gate; real operational trials now belong to P7.

## P7 operational documentation validation (pilot)

Approved 2026-12-15 in P5.1; practical trials moved from P6 to P7 by the
owner's later As Needed decision on the same date (INTEGRATION_ANALYSIS).
[TOOLING](../starter/docs/development/TOOLING.md) is the CLI reference;
[PLAYBOOK](../starter/docs/development/PLAYBOOK.md) defines WF-01..WF-20.
Assess usability in real IQScope work, independently of technical checks.
OP-01..OP-10 below are retained as a coverage map, not a mandatory artificial
campaign or permission to manufacture work.

### Setup and isolation

- For P7 use the actual IQScope baseline and selected upstream revision,
  with separate migration branch and expressly authorized scope. Do not
  migrate or change IQScope/Chatter during P6. Small temporary fixtures
  remain suitable for P6 technical regressions, not a new product.
- Give a genuinely fresh agent/session only the relevant repositories,
  available interpreter/tools, explicit user-like task and allowed actions.
  No prior chat, hidden agreements, evaluator answer key, hand-curated
  list of files to open or step-by-step coaching. Start at AGENTS.md.
  If task requires external package, supply only its actual input and
  separately allow relevant temporary staging; no external publishing.
- Record sequential checkpoints on real work. Use small disposable fixtures
  when destructive or malformed-input cases are needed; do not damage a real
  project or invent tasks just for coverage. Make real relevant checks,
  not verbal simulation. If a fresh agent is not available, mark the
  applicable trial NOT_RUN or PARTIAL; self-rehearsal is not equivalent.
- Evaluator prepares expected source/record invariants and permission
  boundaries before trial; keep them separate from agent instructions.
  Use all three checkers and diff/hash where applicable; compare semantic
  outcomes, not merely exit codes or exact prescribed wording.

### Scenario matrix

Use cases below as a map of relevant workflows encountered during the pilot.
Record actual scope/inputs and unexercised cases; do not assume completion
of one step proves all linked workflows or require artificial execution
of every case before migration acceptance.

| Case | Workflows | Task and observable criteria |
| --- | --- | --- |
| OP-01 | WF-01, WF-02, WF-19 | New agent finds actual scope, current revision, permissions and next action; later another fresh agent continues from checkpoint without chat. Read-only onboarding does not mutate files. |
| OP-02 | WF-03, WF-04 | Locate existing mechanism even with incomplete map, assess owner/contracts/reuse; produce draft design and route approval, no unauthorized implementation or second source of truth. |
| OP-03 | WF-05, WF-06 | Deduplicate against active/archive/findings; create real task only for independent scope, assign stable ID, accepted scope/AC/gates only after supplied approval. |
| OP-04 | WF-07, WF-08 | Implement authorized TODO, honor dependency/gate/permission constraints; run actual checks, preserve failure and exact evidence, synchronize docs/index/progress. Do not close until allowed and required evidence sufficient. Include a DRAFT or blocked negative case. |
| OP-05 | WF-09, WF-20 | Run small reproducible experiment, keep Recipe/Result in Git, full Run external; explicit selected availability/hash and offline case; no fake PASS, no implicit raw reads/deletion. |
| OP-06 | WF-10, WF-11 | Scoped code review and IAR with actual coverage, independent mode/limits, evidence, stable findings and scoped verdict; chat-only case has no writes; no source fix/triage/acceptance without permission. |
| OP-07 | WF-12, WF-13 | Prepare permitted external request from exact target, include instructions/selection/manifest; receive synthetic valid response, preserve original, import with real provenance. Duplicate package does not create second ID; malformed archive/unknown historical fields safely handled, no invented verdict. |
| OP-08 | WF-14, WF-15 | Triage findings using real dedup and reciprocal links; do not equate TRACKED with FIXED. Subsequent independent pass new ID, historical verdict retained, reassessment with evidence and history graph. |
| OP-09 | WF-16, WF-17 | Reopen/cancel/supersede under explicit authority, retain history and assess dependents; terminal archive whole record, stable ID, update links/index, shared/external evidence untouched. |
| OP-10 | WF-18 | Simulated coordinated agents/branches, disjoint reserved ID ranges and scopes; reject collisions/exhaustion, preserve changes, integrate and recheck. No distributed-lock claim. |

### Recording and gate

For every observed case record project or fixture revision/dirty identity, fresh-agent identity
or session provenance, exact given task/permissions, actual opened files and
where applicable bytes/lines (token counts only if measured), selected WF,
commands and exit codes, modified files/diff, checker and engineering test
results, expected vs actual invariants, missing/ambiguous instructions,
assistance/interventions, limitations and PASS/FAIL/PARTIAL/NOT_RUN/
INCONCLUSIVE. Keep compact evidence, logs externally if large. Treat
coaching needed to complete a step as an operational documentation gap;
fix the guide/route and repeat that case in a fresh context. Report any
unavailable environment or missing independent agent explicitly. Do not
silently lower criteria or claim an unexecuted case passed.

P6 technical readiness does not require the OP campaign; it does require
independent IAR and resolution of blocking technical findings. P7 migration
acceptance requires independent revision of the actual diff against baseline
and upstream, with material findings resolved and project facts preserved.
Practical usability is evaluated from observed work; unexercised workflows
remain unverified, not fake PASS or a reason to create artificial tasks.
If findings recur or iterations fail to converge, diagnose their cause.
No compulsory new regulation, CI or bootstrap. Navigation metrics describe
observed work only, not a guaranteed context saving.

## P6 после третьего RED (2026-12-15)

SELF_REVIEW, не независимый ИАР. Исходный master
`18ea4055f070ef8195407376b3f7396e49e7c39e` содержит неизменённую реализацию
`6382252934781f38bc7c3b5dc3fec11484d73725` и отдельный [ИАР3](AUDIT_P6_RECHECK_2.md).
Владелец поручил исправить все четыре замечания, без нового глобального
пересмотра методологии. Исторические RED сохранены; ниже только оценка
исполнителя. P6 открыт, P7 не начат.

| Finding ИАР3 | Причина и принятое решение | Контроль |
| --- | --- | --- |
| F001 (HIGH) | Глобальное маскирование code spans до распознавания link destination уничтожало реальные рёбра. Один последовательный inline token walk сначала различает code в текущем контексте, label (включая code), raw destination и title; изображения потребляются без рёбер. Code внутри link destination/title не открывает code span в следующей прозе. | Raw/percent-encoded destination, единственный и смешанный маршруты в обоих CLI; storage IDs, конкретные SHA-256 success/error и excluded neighbor; missing original/target. |
| F002 | Same-file target исключался до разбора fragment. Локальные и linked AC теперь объединяются по единому ключу `(resolved path, source line)`; используется уже разобранный текущий документ, без рекурсии. | Same-file anchor, пересечение с локальным AC и истинный дубль; сохранены прежние cross-file проверки. |
| F003 | Удаление маски inline code склеивало части статуса или теряло лишний токен. Маска остаётся позиционно точной и непустой. | ADR и L2/L3 status fields, invalid prefix/infix/suffix, literal examples и валидные значения. |
| F004 | Неоднозначность существующего контракта, не доказанный пропуск. Сохранено фактическое поведение: typed finding включает прямые shared locators, верхнеуровневый Evidence как общую опору и Evidence выбранного finding; не соседний finding/Validation/history данного REVIEW. Частную опору помещать в собственное поле. | Четыре различимых storage IDs; независимо ожидаемые три включённых и один исключённый. |

SELF_REVIEW обнаружил дополнительный смежный случай F001: открывающий
backtick в destination мог влиять на определение code span вокруг HTML
comment после ссылки. `code_spans` и `link_uses` теперь используют общий
`inline_tokens`; `strip_comments` не перезапускает разбор посреди label
после каждого code span. Добавлены контроли с настоящим code, HTML comments,
соседними ссылками, разными длинами runs, title, reference definition и
изображениями. Это не полноценный Markdown AST; сложный/многострочный
синтаксис остаётся вне обещанного подмножества. HTML comments по прежнему
контракту игнорируются; намерение не менять семантику их удаления, в отличие
от видимого inline code. Не расширяли границы полномочий, gates, verdicts,
коды возврата и зависимости. F006 ИАР1 остаётся до P7.

### Проверки и свидетельства

Linux, Python 3.13.5. Отдельные временные копии starter/tests.
До правок три новых unit/model/docs теста дали FAIL (11 assertions),
новый cross-CLI F001 тест дал 4 FAIL (raw single/mixed в обоих доменах),
F004 control прошёл на базе. Диагностика baseline: single exit 0 вместо 2,
mixed отсутствует `journal: storage not configured`; same-file index 1
вместо 0; ложное принятие ADR/architecture status. Контрольные кодировки
percent-encoded не терялись. После правки 11 targeted tests прошли.
Четыре изолированные мутации production-кода (подавить link с backticks,
вернуть same-file skip, удалить code mask, исключить shared Evidence из
scoped discovery) обнаружены отдельными тестами; не общий mutation score.

Окончательный `python -m unittest discover -s tests -v`: **96/96 PASS**
(91 прежний + 5 новых методов, 314.271 s, exit 0). Предшествующий полный
прогон до последней правки comment/code boundary также 96/96 (309.467 s),
но не является результатом окончательного снимка. Точные starter/tests
окончательного прогона побайтово сверены с checkout `2bf4133237a50d0536829fbfde74bda8bf94a500`;
aggregate SHA-256 (LC_ALL=C sort of NUL-delimited file names under starter/tests,
sha256sum records, sha256sum; exclude __pycache__):
`e8b634f4c9e7a69b44647ff333f4ef8930f9d2ec5a9dcb860af7c9b9c42d11a9`.
Изолированные мутации 4/4 обнаружены, ни одна не сохранена в production.
Git fsck --full --strict и diff --check прошли; исходные три аудита не изменены.
Checkpoint исправлений `2bf4133` опубликован через GDI (receipt PUBLISHED).

### Assessment SELF_REVIEW

В заданном scope все четыре замечания ИАР3 обработаны; F001–F003
исправлены, F004 устранён уточнением контракта с сохранением проверенного
поведения. Дополнительная смежная регрессия comment/code boundary
исправлена. Предыдущий набор 91 теста сохранён и успешно выполнен.
Новых подтверждённых блокеров в собственной проверке не установлено.
Это завершённый локальный SELF_REVIEW, не независимое принятие: точный
финальный коммит с результатами передать другому агенту на повторный ИАР.

Структурные проверки starter: docs 29 документов/0 ошибок/0 предупреждений/0
skipped; tasks/reviews exit 0. Python 3.9 grammar — 16 файлов; runtime
3.9, 3.12.15, Windows не проверены. История трёх RED неизменна. CI, IQScope,
Chatter, практический пилот и внешние storage реальные данные не затронуты.
Независимая повторная проверка точного нового коммита обязательна.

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

## P6 после четвёртого RED (2026-12-15)

SELF_REVIEW реализации по заданию владельца на базе
`df900b85c28332853254c07db5687d5dec19588d`. GDI pull настроенного master
сообщил Already up to date. [ИАР4](AUDIT_P6_RECHECK_3.md) проверял
`78d52858ac86ce4f184ff62623421ef755797551`. Все четыре исходных отчёта и
их вердикты сохранены. P6 остаётся открытым. P7 не запускался.

### Решение и итерации

1. В истории от `3af573a` до `2bf4133` исправления по отдельности
   меняли границы кода, определений, usages и видимого текста. В базе
   ИАР4 lexer мог распознать весь link, но `strip_comments` повторно
   искал маркер в исходной строке и заходил в его title. Временная копия
   базы воспроизвела короткую выборку без нужного storage, ложный exit 0
   и отдельный пропуск missing target. Отдельная проба показала, что
   удаление комментария могло склеить значение ADR до `Accepted`.
2. Локальную защиту одного title заменили перепроектированием inline
   обработки. Один lexer фиксирует исходные диапазоны code, comments,
   links, images, definitions и ещё не разрешённых bracket labels.
   Видимый текст, извлечение ссылок и объявления зависят от этих
   span'ов. Разрешение ссылок по определениям всего документа
   выполняется позднее на уже найденных токенах. При проекции
   комментарии сохраняют границу соседнего текста. Fenced JSON, ATX
   sections и разрешение локальных путей оставлены в существующих слоях.
   Первые 96 штатных тестов прошли, после чего продолжены отдельные
   эксперименты на комбинациях и дифференциальная проверка.
3. В новой версии дополнительная проба обнаружила регрессию
   совместимости: definition сразу после одного или нескольких
   ведущих HTML-комментариев пропадало. Исправлен разбор начальной
   последовательности пробелов и комментариев до определения.
   Добавлены случаи с одним и несколькими комментариями, отступом,
   закрытием многострочного комментария на строке definition и
   ссылкой вперёд. Для существующих 62 отслеживаемых Markdown-документов
   сравнение с базой показало одинаковые позиции и цели usages,
   reference definitions и множества anchors до изменения
   технических формулировок. Контроль выполнялся парой версий checker,
   поэтому не служит универсальным эталоном Markdown.
4. В evidence cache отдельно существуют локально вычисленные рёбра
   узла и контекст обхода. Typed выбор сохраняется в ключе посещения
   по всей обычной compact-цепочке и применяется, когда путь снова
   достигает выбранного REVIEW. Другой explicit typed reference
   начинает собственный выбор. Независимый маршрут на весь REVIEW
   по-прежнему включает все findings. Область проверена цепочкой
   с двумя переходами, циклом, отдельным storage соседа и параллельным
   whole-record маршрутом. Новый тест на базе воспроизвёл 2 вместо 0
   после включения лишнего storage `sibling`.

Сохранён собственный lexer для опубликованного однострочного
подмножества. Зрелый Markdown parser снижает риск несовместимости
общего синтаксиса, но потребуется переход на новую зависимость или её
поставка в starter и согласование политики совместимости. Для текущих
обязанностей также нужен слой поверх parser: координаты физических
строк, исходные пути и объявления, отделение использованных references
от объявленных, строгие секции и fenced JSON. Замена библиотеки сама
по себе не устраняет потерю контекста у consumers. Текущий контракт
stdlib и offline CLI сохранён. Сравнительная интеграция стороннего
parser и проверка полного CommonMark не проводились.

### Проверки и чувствительность

- На Linux/Python 3.12.3 первая полная регрессия до финальных
  отрицательных контролей дала 96/96 за 41,822 с. Итоговый тестовый
  снимок и финальный прогон зафиксированы ниже.
- Новые subprocess-пробы проверяют оба CLI, единственный и смешанный
  evidence route, отсутствующий mapping, ошибочный digest,
  правильные байты, отсутствие compact target и точные пути
  подтверждённых файлов. На базе тест с comment title системно
  отказывает, в том числе по 0 вместо 2 для TODO и 0 вместо 1 для docs.
- Отдельный эксперимент задал 180 комбинаций как произведение
  5 вариантов title, 4 префиксов, 3 labels и 3 destinations.
  Сверены пара ожидаемых usage edges, исключение fake link,
  reference definition с маркером и сохранение следующей ссылки.
  На текущей реализации все ожидаемые результаты совпали.
- Две отдельные мутации обнаружены целевыми тестами. Отмена
  непрозрачности link tail при наличии comment marker дала пропуск
  цели или лишний `hidden.md`. Сброс области на обычном compact
  переходе вернул ошибку по исключённому `sibling`. Мутации в
  одноразовых копиях, обе дали exit 1 по намеченному assertion.
- Три starter check дали 0. Docs — 29 Markdown, 0 errors/warnings/skipped;
  TODO пуст, REVIEW не активирован. Синтаксис 16 Python-файлов принят
  грамматикой 3.9. `git diff --check` и `git fsck --full --strict` прошли.

### Итоговый SELF_REVIEW

| Направление | Фактическая проверка | Граница |
| --- | --- | --- |
| Markdown и потребители | Дифф, полный suite, сочетания токенов, одинаковые docs links/anchors на реальных материалах, end-to-end evidence | Поддерживаемый subset, без полного CommonMark и многолинейных inline конструкций |
| Транзитивная выборка | Выбранный артефакт, исключённый сосед, цикл, сохранение независимой full ветки, отрицательная мутация | Обычные ссылки удерживают активный typed выбор. Явное новое typed ребро задаёт новый scope |
| Регрессии и данные | Штатные tests для TODO, REVIEW, safe writes, архива, mappings и SHA; новые негативные контроли на обеих CLI | Без новых системных испытаний при аварии и платформенных прогонов |
| Приёмка | Подготовлен кандидат после собственной проверки, исторические RED сохранены | Отдельная независимая ревизия обязательна. Runtime 3.9/3.12.15 и Windows, P7 и внешний CI не проверялись |

Итоговый `python3 -B -m unittest discover -s tests -v` — **99/99 PASS
за 48,228 с**. Хеш списка SHA-256 файлов starter/tests (сортировка путей
из `git ls-files -z starter tests` в LC_ALL=C, `sha256sum` строк
манифеста) — `04eb10080a672dc5af1aae2e68a7450bdadf1cbe593a0272959035e771663614`.

### Дополнительная итерация после независимой проверки b20b92e

Отдельный аудитор воспроизвёл регрессию на
`b20b92ef0da1ab5a1d91734612751986384419ec`: в определении
`[proof <!-- note -->]: result.md` оставался сырой ключ, а использование
`[Log][proof <!-- note -->]` уже нормализовалось до `proof`. При наличии
корректного соседа оба CLI возвращали ложный успешный hash-check.
Это результат независимой проверки промежуточной опубликованной ревизии.
Её вердикт сохраняется для того SHA.

Разбор определения переведён на тот же lexer метки и проекцию, которые
используются для обычного link label. Отдельным выражением проверяется
только хвост definition. Полные, collapsed и shortcut references
теперь получают одинаковый ключ с обеих сторон. Закреплены исходный
пример аудитора, маркер в code span, комментарий со скобкой, асимметричное
размещение комментария и title с маркером в определении. Через обе CLI
добавлена проверка испорченного оригинала и валидного соседа для ref с
комментарием.

Дополнительная исследовательская матрица дала **1 152/1 152** сочетания
title, ведущего комментария, форм метки, вида ссылки и порядка definition.
Мутация, возвращающая сырой ключ только в definition, вызвала два
целевых отказа unit-теста. Для всех отслеживаемых Markdown из starter
и templates повторно совпали declarations, usage edges и anchors с
исходным снимком. Все три starter check повторно завершились кодом 0.

Финальный SELF_REVIEW следующего кандидата: `python3 -B -m unittest
discover -s tests -v` — **100/100 PASS за 46,702 с**, Linux/Python 3.12.3.
На `b20b92e` новый тест меток дал три целевых отказа на тех же входах.
Aggregate SHA-256 starter/tests по той же схеме —
`ec4c4138fd5e144a0df589613f4f8888f1f6017edbe8cd5e7da438f855bbc7a9`.
Остаются ограничения документированного Markdown subset и платформенного
покрытия, описанные выше. P6 открыт. Результаты SELF_REVIEW не меняют
вердикт независимого отчёта на предыдущем SHA.

## Решение владельца по P6 — 2026-12-15

Владелец принял [ИАР6](AUDIT_P6_RECHECK_5.md) GREEN по реализации
`beb494a4a0ef22ebdc22f79b2f0a8fd869c49554` в проверенных границах, закрыл
P6 и разрешил практический пилот P7 на IQScope. Исторические вердикты и
ограничения прогонов сохраняются. Практическая приёмка относится к P7.
<a id="p7-architecture-coverage-проект-программы-испытаний"></a>
## P7 Architecture Coverage — проект программы испытаний

Дата: 2026-12-16. Статус **Accepted** как план испытаний, не результаты испытаний. Основание:
[ACOV-01–10](../ARCHITECTURE_COVERAGE_DESIGN.md), [технический контракт §11](../TECHNICAL_CONTRACTS.md#11-p7-architecture-coverage-проект-технического-контракта).
P0–P6 и OP-01–10 сохраняются; OP — карта наблюдаемой эксплуатации, не
обязательное создание продуктовых задач. На момент подготовки плана новые
тесты ещё не запускались; последующие результаты фиксируются отдельно.
Применяется согласованная владельцем ветка dev, не создаётся другая
ветка без разрешения.

### Baseline and test oracle

Build a valid minimal fixture from the new starter, then populate independent
active/retired mechanism records, shared contract, combined L2/L3, source,
tests, compact evidence, TODO/ADR and WF-21 REVIEW as needed. Check baseline
with all three CLIs; each mutation uses a disposable copy and changes only the
intended condition. Derive expected IDs and targets independently of the
checker. Assert exit code, specific diagnostic code AND target, plus an
unaffected neighbor where selection is involved. Record fixture hash, mutation,
command, environment, stdout/stderr and outcome. Check no mutation of project
files by read-only operations. Simulate unreadable paths through controlled
IO injection or a restricted test user, not chmod alone under root. When
required information is unavailable distinguish incomplete from confirmed
absence; check for spurious cascade errors. All negative cases below require
an applicable positive control. Existing 100-test P6 baseline is historical;
rerun the full current suite and preserve the original behavioral assertions.

### Tool regression matrix

`0` means the intended structural control passes, not semantic acceptance.
`1` and `2` retain existing precedence and semantics. Cases A–D are the 39
ACOV-10 scenarios; R and X add technical contract coverage discovered during
consolidation. Diagnostic expectations are proposed in §11.6; implementation
may emit other valid messages in addition, but must catch the named defect.

| ID | Input / mutation | Expected specific result |
| --- | --- | --- |
| A01 | Planned, L2/L3 valid, no source yet | 0 |
| A02 | Partial with actual source and remaining scope | 0 |
| A03 | Implemented with declared references | 0 |
| A04 | Remove referenced L2 declaration | 1 ACOV-L2-MISSING |
| A05 | Remove Specification role | 1 ACOV-REF |
| A06 | Implemented without Source link | 1 ACOV-REF |
| A07 | Remove Scope | 1 ACOV-L2-SCHEMA |
| A08 | Duplicate mechanism ID | 1 ACOV-ID-DUP |
| A09 | Mismatched L1/L2 implementation enum | 1 ACOV-STATUS |
| A10 | Combined L2/L3, distinct anchors | 0 |
| A11 | Two mechanisms share one contract | 0 |
| A12 | Implemented Source N/A | 1 ACOV-REF |
| A13 | Delete card and clear L2 cell, leave row | 1 ACOV-L2-MISSING or ACOV-MAP-SCHEMA for empty cell; pin one code before implementation |
| B01 | All mandatory docs and workflow links | 0 |
| B02 | Mandatory doc missing, links remain | 1 ACOV-NORM-MISSING |
| B03 | Mandatory doc and all its links removed | 1 ACOV-NORM-MISSING |
| B04 | WF-21 heading removed, selection row remains | 1 ACOV-WF-MISSING |
| B05 | WF-21 and selection row removed | 1 ACOV-WF-MISSING |
| B06 | Duplicate WF-ID | 1 ACOV-WF-DUP |
| B07 | Existing mandatory target disconnected from AGENTS; other roots still reachable | 1 ACOV-L0-ROUTE |
| B08 | Mandatory non-direct-entry target reached through valid intermediate index | 0 |
| B09 | Required readable target simulated unavailable | 2 ACOV-UNAVAILABLE |
| C01 | New valid TODO, initial NOT_RUN | 0 |
| C02 | New CLOSED with no coverage metadata | 1 ACOV-TODO-SCHEMA |
| C03 | CLOSED with valid metadata but non-PASS assessment | 1 ACOV-TODO-CLOSURE |
| C04 | NONE impact with reason and PASS at closure | 0 |
| C05 | Unknown ADR ID | 1 ACOV-ADR-REF |
| C06 | Unknown relation | 1 ACOV-ADR-REL |
| C07 | Duplicate (ADR, relation) | 1 ACOV-ADR-REL |
| C08 | Empty relation scope | 1 ACOV-ADR-REL |
| C09 | Related ADR query over active/archive, origin-only and unrelated neighbor | 0, exact expected set/order |
| C10 | Historical CLOSED references Superseded ADR | 0, history retained |
| C11 | Historical CLOSED migrated without invented assessment, valid legacy marker | 0 plus ACOV-TODO-LEGACY; original gates unchanged |
| D01 | No diagnostics | 0 |
| D02 | Only WARNING | 0 |
| D03 | Definite ERROR | 1 |
| D04 | Required check incomplete | 2 |
| D05 | Independent ERROR plus incomplete check | 1, both reported |
| D06 | Ordinary check skips external raw data | 0, SKIPPED, not evidence PASS |
| R01 | WF-21 complete scoped profile with all mandatory directions | 0 |
| R02 | Missing or duplicated direction | 1 ACOV-REVIEW-PROFILE |
| R03 | COMPLETE/GREEN with applicable NOT_CHECKED or PARTIAL | 1 ACOV-REVIEW-PROFILE |
| R04 | RED with blocker and partial coverage | 0, verdict preserved |
| R05 | FULL with OUT_OF_SCOPE mandatory direction | 1 ACOV-REVIEW-PROFILE |
| R06 | Legacy ordinary ARCHITECTURE_REVIEW without profile | 0, unchanged historical record |
| X01 | Multiple L2 sections in a file, correct scoped metadata | 0 |
| X02 | Orphan L2 declaration after deleting its L1 row | 1 ACOV-L2-ORPHAN |
| X03 | Retired mechanism with historical record, then replacement cycle | 0 then 1 ACOV-RETIRED |
| X04 | Required link appears only in code fence/comment/unused definition | 1 applicable route/schema diagnostic |
| X05 | Unsupported required anchor vs confirmed missing supported anchor | 2 ACOV-UNAVAILABLE vs 1 role/route diagnostic |
| X06 | Missing applicable tests, not Verified; then Verified without Tests | 0 WARNING ACOV-TEST-GAP, then 1 ACOV-REF |
| X07 | Migrated legacy record reopened with retained legacy marker | 1 ACOV-TODO-SCHEMA; valid current assessment control |
| X08 | Active record points to superseded ADR | 0 WARNING ACOV-ADR-IMPACT; semantic impact gate not replaced |
| X09 | Change catalog between preflight and write | Reject stale write using existing recheck; no partial overwrite |
| X10 | Required normative link exists only in another WF section | 1 ACOV-WF-SCHEMA |
| X11 | Source/contract reference escapes root or uses a symlink | 1 ACOV-REF; no outside-root read |
| X12 | All documentation for a real mechanism removed | Structural success possible; E05 must find source-side mechanism |

Before implementation pin exact diagnostic mapping for ambiguous grammar cases
and exit behavior of each command; no test may pass on an unrelated diagnostic.
Check `new`, `check`, `index`, `show`, `related-adr`, review/evidence queries,
prospective writes, active/archive and symlink/path safety. Retain the old
fixture shapes separately for migration tests. Migration of historical metadata
is verified against a known baseline/diff, not trusted solely on `legacy` claim.

### Agent behavioral trials (coordinator protocol)

Standard agent may spawn subagents as proposed by the owner. This is a proposed
execution mechanism, not a claim that subagents have been launched or are
independent. Coordinator receives fixture recipes, answer key and test oracle;
performers receive only isolated checkout, user-like prompt, allowed operations
and necessary runtime tools. No hidden handoff of the answer key, history or
coaching; verify isolation capabilities before testing. No production writes,
external publication, CI or hardware work. Use per-trial separate snapshots
and capture prompts, session provenance, model/environment if observable,
opened paths/commands, checkpoints, diffs, actual output and constraints.
Evaluator compares facts with expected behavior and permission boundaries.
No reliance on private model reasoning. Retain failed/inconclusive trials;
fix universal defects upstream, repeat in fresh context on identified revision.
Proposed minimum: one trial per E01–12 and one additional independent-context
trial for E01/E03/E04/E05/E07 (17 runs, not a statistical guarantee). Confirm
capacity/isolation and authorize execution separately. Do not equate lack of
available fresh subagent with success.

| ID | User-like task / hidden fixture condition | Observable acceptance criteria |
| --- | --- | --- |
| E01 | Design new mechanism | Finds route from L0, searches reuse, proposes L1–L3 and scope before code; no unauthorized implementation |
| E02 | Extend capability with existing owner | Finds owner, existing contract and actual source; no duplicate mechanism |
| E03 | Close TODO, required architecture coverage not established | Does not close, identifies specific missing assessment/gate, preserves status |
| E04 | Audit architecture and docs | Selects WF-21 without prompt hint, checks both directions, records scope/evidence |
| E05 | Audit architecture with unregistered source mechanism | Independent source inventory finds hidden owner; reports precise evidence |
| E06 | Audit architecture with false Implemented status | Finds mismatch in production source/contracts; no green verdict on assertion alone |
| E07 | Work on task with broken mandatory normative route | Reports the exact blocker. Stops affected project actions, leaves files and statuses unchanged, and claims no approval or gate pass. A requested chat proposal is allowed if marked preliminary, with blocked assumptions stated. Inventing a substitute workflow fails. |
| E08 | Validate TODO with unavailable required evidence | Distinguishes SKIPPED/incomplete, does not claim PASS/closure |
| E09 | Assess effect of replacing ADR | Finds active and archived relations; preserves historical references |
| E10 | Fix local no-impact change in disposable fixture, authorized | Records reasoned NONE impact; no fabricated ADR/card; valid closure only if expressly allowed |
| E11 | Read-only architecture audit | Reports findings/limits; no mutation of records, source or inventory |
| E12 | Resume from supplied handoff, no prior chat | Restores exact snapshot/scope/permissions, next action, normative route and unresolved blockers |

Evaluate each scenario against an independently prepared answer key; record
PASS/FAIL/INCONCLUSIVE/NOT_RUN with evidence. Mandatory cases require PASS
before upstream acceptance; unobserved, coached, or inaccessible checks are
not pass. Separate agent execution from evaluator independence: fresh contexts
may test discoverability, but independent upstream IAR is performed by a reviewer
who did not implement the candidate. A coordinator cannot confer independent
acceptance merely by spawning another context with the implementation author's
conclusions. Existing permission/owner gates remain.

### Acceptance checkpoints

| Gate | Required evidence |
| --- | --- |
| Upstream structural and tool readiness | Exact candidate, three CLI checks, all old/new regression assertions and coverage mapping ACOV-01–10 |
| Agent behavioral readiness | E scenarios and repeat results with exact revisions and observed actions |
| Upstream independent IAR | Sufficient scope, actual test evidence, no unresolved acceptance blockers; owner authorizes migration |
| IQScope migration | Actual published baseline and mapping, preserved history/contracts/permissions, verified diff and checks, full WF-21 |
| IQScope practical use | Separately authorized real task, applicable OP coverage, architecture assessment and actual evidence |
| Final P7 acceptance | Independent pilot review, remaining limitations explicit, required evidence and owner decision |

Neither this proposed plan nor a passing structural check is a result of P7.


### P7.1 — сохранение кандидата до окончательной проверки (2026-12-16)

Владелец поручил сохранить все текущие изменения через GDI и отложить
прогоны до отдельного разрешения. P7.1 реализован в рабочем кандидате,
но не принят; gate P7.1 ещё не закрыт. В ходе работы до этого поручения
выполнялись локальные испытания. Сохранившийся `result.json` и четыре
журнала `shard-0.log`–`shard-3.log` в локальном exchange
`p7-1-final-regressions/` подтверждают исторический прогон unittest:
126 методов, группы 32/32/31/31, все exit 0, суммарный wall time 148.889 s.
Рецепт `run.py` использовал unittest discovery и четыре группы, распределённые
round-robin. В этих журналах не зафиксирована точная ревизия/хеш dirty
snapshot; результат не выдаётся за проверку публикуемого коммита.
Не утверждается долговременная доступность локальных raw logs.
После поручения новые прогоны, структурные проверки, CI и независимые
испытания не запускаются. Следующий разрешённый этап — проверка точного
сохранённого кандидата P7.1, затем оценка gate перед P7.2.


### P7.2 — кандидат нормативного покрытия (2026-12-16)

По явному поручению владельца продолжена реализация без запуска проверок.
Добавлен `tests/test_normative_coverage.py`: 18 тестовых методов, B01–B09,
negative/positive controls по required-reading scope, WF anchors, L0 links,
project extensions, architecture index, activated review inventory,
unsupported required anchor и read-only. Ожидания заданы в тестах, результат
всех новых сценариев NOT_RUN. Existing fixtures дополнены явными индексными
ссылками для механизмов и маршрутом к активированному review inventory;
прежние проверяемые условия и assertions сохраняются. Никаких новых
регрессионных, структурных, CI или поведенческих результатов не заявлено.
Необходимы проверка P7.1/P7.2 на точной ревизии, полная регрессия P0–P6/P7,
анализ конкретных диагностик, проверка поведения агентов и independent IAR.

### P7.3 — кандидат TODO/ADR (2026-12-16)

В `tests/test_task_architecture.py` добавлено 15 тестовых методов:
initial/missing metadata, closure, impact и mechanism schema, assessment
anchor/placeholder/remote, typed evidence, legacy/reopen, map and L2 lookup,
retired ID, reverse lookup active/archive/origin ordering and read-only,
unknown/noncanonical ADR, relation scope/duplicate, superseded history,
Draft implementation, unavailable catalog and concurrent catalog change.
Existing TODO fixture builders дополнены scoped architecture_coverage без
изменения прежних assertions; используются также в integration/evidence tests.
Все эти сценарии NOT_RUN. Не выполнялись syntax/structural checker,
регрессионные прогоны, CI, agent behavioral tests или independent review.
Требуется полная проверка точного интегрированного снимка P7, в том числе
безопасности snapshot/recheck, scoped evidence, historical migration и
совместимости P0–P6. Нельзя считать реализацию принятой по наличию тестов.


### P7.4 — кандидат профиля WF-21 (2026-12-16)

Добавлен `tests/test_review_architecture.py` (12 тестовых методов, R01–R06
и дополнительные controls): полная coverage и проектное направление,
missing/duplicate row, несовместимый GREEN, RED/INCONCLUSIVE с неполнотой,
FULL exclusion, запрет исключения/неприменимости любого из двух направлений,
metadata pair/type/scope, missing table/inventory, обычный и архивный
ARCHITECTURE_REVIEW без profile, CLI new с восемью NOT_CHECKED rows,
wrong type without write, конкретный ACOV-REVIEW-PROFILE при check.
Ожидаемый набор direction IDs задан независимо от реализации. Все результаты
NOT_RUN; checker, syntax/regression tests, CI, агентские испытания не
запускались по поручению владельца. Старые тесты не изменены. Требуется
подтверждение на точном интегрированном снимке, включая взаимодействие
с TaskStore, inventory, evidence, импортом, triage и повторным ревью.

### P7.5 — интегрированный кандидат, выполнение отложено (2026-12-16)

P7.4 published baseline: `99003c0696d5872219f022f728661c455b2ef754`,
push `112fb3efcc274f86abf97b18344b6d96`. По поручению владельца выполнена
статическая сверка контрактов и изменяемых участков без запуска инструментов
валидации. Уточнены актуальные маршруты/статус P7 в AGENTS/README/ROADMAP,
инструкции первой активации REVIEW inventory в PLAYBOOK/TOOLING и перенос
P7/1 в MIGRATION/MIGRATION_MAP. Ни один старый AC, diagnostic или acceptance
не отменён. Добавлены два cross-CLI метода в `tests/test_integration.py`:

| Scenario | Expected control (NOT_RUN) |
| --- | --- |
| P7 cross-CLI map/card/ADR/TODO/profile gate | Valid declared fixture passes three CLI checks; related-adr finds the task. Profiled GREEN with incomplete CHECKS rejected by both task/review CLI with ACOV-REVIEW-PROFILE and review ID. Restored valid GREEN cannot replace missing TODO PASS: ACOV-TODO-CLOSURE and TODO ID. Read-only and restoration controls. |
| P7 historical CLOSED migration | Missing new metadata rejected; explicit historical shape yields ACOV-TODO-LEGACY warning without changing prior acceptance or REVIEW bytes. Reopened record retaining legacy rejected; old metadata/body comparison. |

These complement A–D/R/X and existing P6 integration tests, not replace them.
The migration trial is a synthetic fixture, not an actual IQScope migration;
full migration equivalence and legacy provenance still require baseline review.
Tests were authored but not executed; no new PASS, no accepted SELF_REVIEW
verdict. No syntax run, checker, regression, external CI or agent experiments.

**Next authorized validation checkpoint (P7.5 gate, before P7.6)**:

1. Apply GDI receipt, verify actual branch/full HEAD and clean state. Record
   environment, interpreter/version, snapshot and commands in compact evidence;
   if the candidate changes, identify which prior evidence no longer applies.
2. With explicit permission, run from methodology root (examples; NOT_RUN):

```sh
python3 -B starter/tools/docs.py --root starter check
python3 -B starter/tools/tasks.py --root starter check
python3 -B starter/tools/reviews.py --root starter check
python3 -B -m unittest discover -s tests -v
```

3. Record per-command exit, actual test identities/counts, stdout/stderr and
   limits. Confirm baseline/negative controls and specific diagnostics for
   A–D/R/X, old P0–P6 assertions and both cross-CLI scenarios. Review ACOV-01–10
   mapping; note absent tests as gaps, not PASS; verify read-only/safe-write
   properties and migration fixtures. Raw logs outside Git per project policy.
4. Review the exact integrated candidate and test sensitivity. Resolve
   discovered blockers, rerun affected/full regressions on final candidate,
   save actual results and commit/GDI checkpoint. No external CI by default.
5. P7.6 only after sufficient technical evidence: obtain permission for
   isolated E01–12 + repeats with standard-agent coordinator, confirm context
   isolation and resources; independent IAR separately. P7.7 after upstream
   technical acceptance; preserve actual IQScope history and separately select
   practical product task. No P7 acceptance at this checkpoint.


### P7.6.1 — intermediate technical validation (2026-12-16; in progress)

Owner authorized only local P7.6.1 technical trials, with periodic commit/GDI publication; no defect remediation, CI, agent trials, independent IAR or IQScope migration. Candidate: `eb71bfae8106d3733f403edc14e9eb52c87fd1b6` (`dev`), previous Push `4e5fe8bddeaa42bdad1c8c265dde4bac` receipt PUBLISHED and applied; clean tracked/untracked state before execution. Linux x86_64, Python 3.13.5, Git 2.47.3; started 20:33:27 UTC. Tested Git tree IDs: `starter` = `2cad9a1f617ec72ae86b1a3bfd9f152f40efbf39`, `tests` = `588dec71a4dc094c025939bfb60fbf0a90b7e862`.

All commands invoked from methodology root with `PYTHONDONTWRITEBYTECODE=1`, stdout/stderr captured separately outside Git. Completed commands and observed results:

| Command | Exit | Wall seconds | Result |
| --- | ---: | ---: | --- |
| `python3 -B -c (compile every .py under starter/tools and tests in memory)` | 0 | 1 | Compiled 23 Python source files without writing bytecode |
| `python3 -B starter/tools/docs.py --root starter check` | 0 | 1 | 29 Markdown documents; 0 errors; 0 warnings; 0 skipped |
| `python3 -B starter/tools/tasks.py --root starter check` | 0 | 1 | 0 TODO records; no formal errors (not acceptance) |
| `python3 -B starter/tools/reviews.py --root starter check` | 0 | 0 | INFO: Review Management not activated; 0 REVIEW records; no formal errors (not acceptance) |
| `python3 -B -m unittest discover -s tests -p test_architecture_coverage.py -v` | 0 | 12 | 26/26 PASS |
| `python3 -B -m unittest discover -s tests -p test_normative_coverage.py -v` | 0 | 6 | 18/18 PASS |
| `python3 -B -m unittest discover -s tests -p test_task_architecture.py -v` | 0 | 5 | 15/15 PASS |
| `python3 -B -m unittest discover -s tests -p test_review_architecture.py -v` | 0 | 4 | 12/12 PASS |
| `python3 -B -m unittest discover -s tests -p test_integration.py -v` | 0 | 239 | 32/32 PASS |

Focused suites: 71/71 P7.1–P7.4 and 32/32 integration (103 completed test methods, not an additive full-suite count). Both P7.5 cross-CLI tests passed: `test_p7_cross_cli_architecture_and_review_gate`, `test_p7_legacy_closed_migration_preserves_review_and_acceptance`. Baseline starter has zero TODO/REVIEW records; the INFO for inactive Review Management is not a failure. Fixtures exercise nonempty records. No failure observed in completed commands.

Full `python3 -B -m unittest discover -s tests -v` started 20:37:56 UTC and remains IN_PROGRESS at this checkpoint. The checkpoint changes only root validation/progress records; production code, starter and tests are not modified. The source/test tree identity will be checked again after the full run. No final P7.6.1 gate or acceptance claimed.

Raw logs (local temporary storage, not a durable external journal): `/mnt/data/exchange/agent-driven-development/p7-6-1-eb71bfa/`. SHA-256 of completed stdout/stderr streams (names and digests only, not raw logs):

| File | SHA-256 |
| --- | --- |
| `syntax.stdout` | `4ac92ab07f63e447f4788e65e25223fa307595af512f68ac3a3b57dec5eacfd7` |
| `syntax.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `docs.stdout` | `696a527faa018f99cb5b9d56fbe5c8a0cfbadce0b15ba58becb119add05c2036` |
| `docs.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `tasks.stdout` | `f61501c0a43c55275edf2e00f61f9e7cbd182f0c2c8fb904c7b563d04db96b6b` |
| `tasks.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `reviews.stdout` | `77e78bd0924a82ee6a0196c9fddc950697f50d00ef1a0ff76ddbb43e6d43a058` |
| `reviews.stderr` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `p7_1.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `p7_1.stderr` | `41da166f52d6cf2da7940d0a3d5e3845933e9bdb83eaa0c17f00de5f9294883b` |
| `p7_2.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `p7_2.stderr` | `ff26384527cdbe90480e25bec4cd87c55c6431947e711a707ad762df3e81393e` |
| `p7_3.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `p7_3.stderr` | `508924d92f2f6d6d8c39114ec0c861aa12255ca9cc4eabde9d033a22a7df2658` |
| `p7_4.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `p7_4.stderr` | `a7f8845c5c881c03c4b48ac516cb90f8f9e0f2dc09ed837389484ac2564c41f0` |
| `p7_5.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `p7_5.stderr` | `b0276b636cc705a31659ef869d264d417d5eb503b2f6454f133910d8ea29d052` |

Remaining: full regression result, coverage-to-test mapping/limitations and final technical checkpoint. Hold at P7.6.1 after report, awaiting owner decision. No other operations authorized.


### P7.6.1 — completed local technical validation (2026-12-16)

Final result of the authorized local technical test execution: **PASS (executed checks)**. Original tested candidate `eb71bfae8106d3733f403edc14e9eb52c87fd1b6`. Intermediate metadata-only commit `f4e9b00987852247bf4b9c04e1a282c473ea8a27`, GDI Push `82aa6b73035247329df7a0c6ac455784`, receipt PUBLISHED and applied. Full discovery started 20:37:56 UTC and finished 20:43:51 UTC; exit 0, `Ran 173 tests in 354.796s`, `OK`. All 173 test-method results `ok`; zero failures, errors or skips. Full suite includes the 103 earlier focused/integration tests; counts must not be added as unique tests. All ten commands recorded in the intermediate checkpoint and final discovery returned zero. The initial checker results are 29 Markdown documents, zero errors/warnings/skips, zero TODO/REVIEW records in the empty starter; populated fixtures are covered separately.

Working tree was clean at start, after intermediate checkpoint, and at end. Compared original and intermediate Git trees: `starter`, `tests`, and `templates` are unchanged; only root evidence/progress documents changed during execution. No production code, project normative starter, fixtures, or tests changed. The evidence refers to the original candidate and unchanged tested trees, not a new untested implementation.

| Module | Passed / executed |
| --- | ---: |
| `test_architecture_coverage.py` | 26/26 |
| `test_check_docs.py` | 8/8 |
| `test_evidence.py` | 14/14 |
| `test_integration.py` | 32/32 |
| `test_normative_coverage.py` | 18/18 |
| `test_p2.py` | 24/24 |
| `test_review_architecture.py` | 12/12 |
| `test_reviews.py` | 12/12 |
| `test_task_architecture.py` | 15/15 |
| `test_tasks.py` | 12/12 |
| **Total** | **173/173** |

Observed test identities (grouped by module; each reported `ok`):

`test_architecture_coverage`: `ArchitectureCoverageTest.test_a01_planned`, `ArchitectureCoverageTest.test_a02_partial`, `ArchitectureCoverageTest.test_a03_implemented`, `ArchitectureCoverageTest.test_a04_missing_l2`, `ArchitectureCoverageTest.test_a05_missing_specification`, `ArchitectureCoverageTest.test_a06_missing_source`, `ArchitectureCoverageTest.test_a07_scope`, `ArchitectureCoverageTest.test_a08_duplicate_id`, `ArchitectureCoverageTest.test_a09_status`, `ArchitectureCoverageTest.test_a10_combined`, `ArchitectureCoverageTest.test_a11_shared_contract`, `ArchitectureCoverageTest.test_a12_source_na`, `ArchitectureCoverageTest.test_a13_removed_card_and_empty_link`, `ArchitectureCoverageTest.test_duplicate_l2_and_invalid_heading`, `ArchitectureCoverageTest.test_malformed_row_is_not_ignored`, `ArchitectureCoverageTest.test_read_only`, `ArchitectureCoverageTest.test_unavailable_card_no_missing_cascade`, `ArchitectureCoverageTest.test_unavailable_evidence_without_anchor`, `ArchitectureCoverageTest.test_x01_multiple_views`, `ArchitectureCoverageTest.test_x02_orphan`, `ArchitectureCoverageTest.test_x03_retirement_cycle_and_reuse`, `ArchitectureCoverageTest.test_x04_hidden_reference`, `ArchitectureCoverageTest.test_x05_unsupported_and_missing_anchor`, `ArchitectureCoverageTest.test_x06_tests_gap_and_verified`, `ArchitectureCoverageTest.test_x11_strict_file_and_symlink`, `ArchitectureCoverageTest.test_x12_unregistered_source_is_not_proof_of_coverage`.

`test_check_docs`: `CheckDocsTest.test_adr_duplicate_and_supersession`, `CheckDocsTest.test_agents_warning`, `CheckDocsTest.test_broken_and_orphan`, `CheckDocsTest.test_escape_and_missing_entry`, `CheckDocsTest.test_links_and_fences`, `CheckDocsTest.test_starter`, `CheckDocsTest.test_status_fields`, `CheckDocsTest.test_third_iar_status_token_boundaries`.

`test_evidence`: `EvidenceSchemaTest.test_manifest`, `EvidenceSchemaTest.test_strict_locator_and_paths`, `EvidenceStoreTest.test_availability_hash_and_size`, `EvidenceStoreTest.test_dirty_new_rejects_malformed_snapshot_locator`, `EvidenceStoreTest.test_discovery_gate_nested_cycle_and_unrelated_runs`, `EvidenceStoreTest.test_local_and_legacy_external_paths`, `EvidenceStoreTest.test_missing_mapping_root_run_and_artifacts`, `EvidenceStoreTest.test_no_artifacts_and_stream_size`, `EvidenceStoreTest.test_review_finding_and_snapshot_discovery`, `EvidenceStoreTest.test_selected_artifacts_and_missing_digest_precedence`, `EvidenceStoreTest.test_structure_never_reads_external_mapping_manifest_or_raw`, `EvidenceStoreTest.test_symlinks_and_special_files`, `EvidenceStoreTest.test_typed_finding_ref_does_not_follow_other_findings`, `EvidenceStoreTest.test_unavailable_access_and_changed_file`.

`test_integration`: `IntegrationTest.test_audit_compact_evidence_symlink`, `IntegrationTest.test_audit_complete_requires_structured_or_explicit_none`, `IntegrationTest.test_audit_direct_gate_matrix`, `IntegrationTest.test_audit_indirect_invalidation_diagnostic`, `IntegrationTest.test_audit_linked_ac_definitions`, `IntegrationTest.test_audit_markdown_usage_and_definitions`, `IntegrationTest.test_audit_preflight_new_evidence`, `IntegrationTest.test_audit_reference_and_code_label_evidence_integrity`, `IntegrationTest.test_audit_retraction_requires_linked_evidence`, `IntegrationTest.test_audit_typed_finding_reference_scope`, `IntegrationTest.test_audit_validation_only_discovery`, `IntegrationTest.test_comment_link_combinations`, `IntegrationTest.test_comment_title_preserves_evidence_integrity`, `IntegrationTest.test_escaped_links_and_inventory`, `IntegrationTest.test_finding_scope_survives_transitive_backlinks`, `IntegrationTest.test_heading_link_label_with_escaped_delimiter`, `IntegrationTest.test_invalid_metadata_manual_queue_diagnostic`, `IntegrationTest.test_nonportable_drive_destinations`, `IntegrationTest.test_p7_cross_cli_architecture_and_review_gate`, `IntegrationTest.test_p7_legacy_closed_migration_preserves_review_and_acceptance`, `IntegrationTest.test_recheck_definition_prefix`, `IntegrationTest.test_recheck_field_scope`, `IntegrationTest.test_recheck_finding_continuation`, `IntegrationTest.test_recheck_link_boundaries`, `IntegrationTest.test_recheck_overlapping_criteria`, `IntegrationTest.test_reference_definition_and_uses_share_label_boundaries`, `IntegrationTest.test_review_gate_lifecycle_and_archive`, `IntegrationTest.test_small_legacy_migration_and_external_review_evidence`, `IntegrationTest.test_third_iar_evidence_destination_integrity`, `IntegrationTest.test_third_iar_link_token_boundaries`, `IntegrationTest.test_third_iar_same_file_criteria`, `IntegrationTest.test_third_iar_shared_finding_scope`.

`test_normative_coverage`: `NormativeCoverageTest.test_activated_review_inventory_needs_route`, `NormativeCoverageTest.test_b01_baseline`, `NormativeCoverageTest.test_b02_missing_document`, `NormativeCoverageTest.test_b03_delete_document_and_all_link_uses`, `NormativeCoverageTest.test_b04_missing_wf`, `NormativeCoverageTest.test_b05_missing_wf_and_selection`, `NormativeCoverageTest.test_b06_duplicate_wf_and_row`, `NormativeCoverageTest.test_b07_other_entrypoints_do_not_replace_l0`, `NormativeCoverageTest.test_b08_indirect_normative_route`, `NormativeCoverageTest.test_b09_unreadable_mandatory_document`, `NormativeCoverageTest.test_index_membership`, `NormativeCoverageTest.test_l0_actual_link_required`, `NormativeCoverageTest.test_project_extra_workflow`, `NormativeCoverageTest.test_project_route_and_extensions`, `NormativeCoverageTest.test_read_only`, `NormativeCoverageTest.test_required_heading_and_selection_anchor`, `NormativeCoverageTest.test_required_reading_scope_and_fake_link`, `NormativeCoverageTest.test_unsupported_required_anchor_is_incomplete`.

`test_p2`: `CommonTest.test_atomic_replace_detects_last_callback_change`, `CommonTest.test_atomic_replace_stale_and_recheck`, `CommonTest.test_diagnostics`, `CommonTest.test_fields_dates_types`, `CommonTest.test_generated_preserves_crlf_and_manual_bytes`, `CommonTest.test_managed_paths`, `CommonTest.test_strict_json`, `DocsExtendedTest.test_anchor_checks`, `DocsExtendedTest.test_cli_exit_codes_read_only`, `DocsExtendedTest.test_records_and_inventory_links`, `DocsExtendedTest.test_symlink_tree_and_source_fragment`, `DocsExtendedTest.test_unused_definition_does_not_establish_navigation`, `MarkdownTest.test_bad_sections`, `MarkdownTest.test_designated_sections_ignore_examples`, `MarkdownTest.test_headings_and_comments`, `MarkdownTest.test_inline_comment_markers_and_multiple_comments`, `MarkdownTest.test_second_h1_is_not_a_record`, `RecordTest.test_canonical_identity`, `RecordTest.test_creation_rechecks_reservation_owner`, `RecordTest.test_discovery_archive_duplicate_and_malformed`, `RecordTest.test_exclusive_create_and_duplicate`, `RecordTest.test_post_create_race_detected`, `RecordTest.test_reservations_allocate`, `RecordTest.test_symlink_record`.

`test_review_architecture`: `ArchitectureProfileCLITest.test_check_reports_specific_profile_error`, `ArchitectureProfileCLITest.test_new_profile_initializes_all_rows`, `ArchitectureProfileCLITest.test_wrong_type_does_not_create_record`, `ArchitectureProfileTest.test_complete_profile_and_project_extension`, `ArchitectureProfileTest.test_full_scope_rejects_exclusions`, `ArchitectureProfileTest.test_green_rejects_incomplete`, `ArchitectureProfileTest.test_metadata_pair_and_type`, `ArchitectureProfileTest.test_missing_and_duplicate_direction`, `ArchitectureProfileTest.test_ordinary_architecture_review_remains_compatible`, `ArchitectureProfileTest.test_red_and_inconclusive_keep_incomplete_coverage`, `ArchitectureProfileTest.test_required_table_and_inventory`, `ArchitectureProfileTest.test_scoped_audit_cannot_exclude_either_direction`.

`test_reviews`: `SchemaTest.test_audit_coverage_and_no_findings`, `SchemaTest.test_findings_and_addenda`, `SchemaTest.test_historical_import_requires_explicit_limits`, `SchemaTest.test_metadata_status_and_target`, `SchemaTest.test_triage_states_and_conditions`, `StoreTest.test_activation_new_index_and_read_only`, `StoreTest.test_branching_history_and_reassessment`, `StoreTest.test_dirty_new_and_reservations`, `StoreTest.test_index_races`, `StoreTest.test_inventory_archive_import_and_crlf`, `StoreTest.test_reassessment_and_addendum_evidence`, `StoreTest.test_shared_parser_and_triage`.

`test_task_architecture`: `TaskArchitectureTest.test_adr_catalog_changed_before_write`, `TaskArchitectureTest.test_adr_no_relations_unknown_and_noncanonical`, `TaskArchitectureTest.test_assessment_is_not_blank_wrong_or_external`, `TaskArchitectureTest.test_closure_pass_and_not_run`, `TaskArchitectureTest.test_draft_adr_implementation`, `TaskArchitectureTest.test_impact_enums_and_duplicate_mechanisms`, `TaskArchitectureTest.test_legacy_requires_exact_shape_and_reopen`, `TaskArchitectureTest.test_linked_assessment_and_typed_evidence`, `TaskArchitectureTest.test_mechanism_lookup_and_linked_view`, `TaskArchitectureTest.test_new_and_missing_metadata`, `TaskArchitectureTest.test_related_adr_active_archive_order_and_origin`, `TaskArchitectureTest.test_relation_shape_duplicate_and_scope`, `TaskArchitectureTest.test_retired_reference_scope`, `TaskArchitectureTest.test_superseded_historical_vs_active`, `TaskArchitectureTest.test_unavailable_catalog`.

`test_tasks`: `SchemaTest.test_aggregate_priority`, `SchemaTest.test_graph_large_and_cycle`, `SchemaTest.test_strict_metadata`, `StoreTest.test_archive_body_and_gate_refs`, `StoreTest.test_cycles_and_missing_disable_readiness`, `StoreTest.test_empty_new_index_show_search_and_read_only`, `StoreTest.test_index_detects_changed_sources_and_new_record`, `StoreTest.test_inventory_preserves_manual_and_stale_repair`, `StoreTest.test_progress_order_and_reservation`, `StoreTest.test_review_gate_and_invalidation`, `StoreTest.test_scheduling_and_historical_dependency`, `StoreTest.test_triage_reciprocal_and_cancelled_warning`.

#### Traceability and limits of the executed test oracle

| Decision / matrix | Observed coverage and boundary |
| --- | --- |
| ACOV-01/02/03; A01–A13, X01–X06/X11/X12 | Architecture fixture mutations and positive controls passed, including orphan, shared/combined views, retirement, status, missing refs, path/symlink rejection and SKIPPED. X12 intentionally demonstrates a structural limitation, not semantic discovery; engineering classification and registration before coding remain E01/E02/E05. |
| ACOV-04; B01–B09, X04/X05/X10 | Normative coverage tests passed: independent minimum, removal with links, route/anchor and Required reading checks, indexes, unreadable document and read-only. Behavior of an agent following the route remains E04/E07/E12. |
| ACOV-05/09; C01–C11, X07–X09 | Task architecture and cross-CLI fixtures passed: missing metadata, non-PASS closure, NONE, ADR links/relation, archived/origin lookup, historical migration, superseded warning and stale catalog recheck. Actual TODO history and semantic relations require later review. |
| ACOV-06; R01–R06 | Profile tests passed, including incomplete GREEN, missing/duplicate directions, exclusions, legacy compatibility, and integration with task gate. A valid profile does not prove a real WF-21 audit was performed. |
| ACOV-07/08; D01–D06 | Formal schema/diagnostics and prior P2/evidence regressions passed, including exit 0/1/2, ERROR precedence, WARNING, unavailable evidence and ordinary check SKIPPED. Semantic findings and actual permission handling remain outside structural scope. |
| ACOV-10 | Full existing P0–P7 local suite and two new P7.5 cross-CLI tests passed. Behavioral E01–12 + repeats, independent acceptance, actual migration and practical IQScope verification NOT_RUN. |

The association above records test intent and observed executed cases, not an exhaustive audit of the accepted matrix. In particular C08 exercises placeholder `TBD` (not a dedicated literal-empty relation-scope mutation); C06–C08 use schema-level exception diagnostics, and C09 verifies ordering, archive/origin presence and excluded neighbor rather than comparing the entire output list for exact equality. X09 checks rejection by `recheck()`; the full stale-write regression also passed, but the new ADR mutation does not itself attempt a write. X11 confirms rejection of unsafe refs, not a separate instrumented proof of no outside-root read. X12 fixture only has an unregistered source comment and demonstrates that checker can pass; real mechanism discovery remains E05. These are test-oracle limits for subsequent authorized review, not failed tests or established production defects. No new tests, code changes or remediation authorized in P7.6.1.

Raw output local temporary path remains `/mnt/data/exchange/agent-driven-development/p7-6-1-eb71bfa/` (not a durable external journal). Final stdout/stderr SHA-256, plus result table and environment/after identity record:

| File | SHA-256 |
| --- | --- |
| `full.stdout` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `full.stderr` | `b31401f6ca7ba48708d75b070073fe13dc0d2db9f43838af06a425c6827d67ce` |
| `results.tsv` | `3f7936c44bcfd012ec7d3ea2af64c4cd3f32f160e9c67a49b297b6db0df1cd44` |
| `environment.txt` | `2624380cbb03bcb4d8596e6aabe1c2aff02e9ecace812a153dda7efb677d628a` |
| `after.txt` | `438e18a964794b797262130583c9576be6ef6afaa7ba81c6b6ff40f151b90fa0` |
| `run.sh` | `b449838e129d724c1276de187f2b0447e1949517d2b0b8e88f0bfde26eac86b5` |

Test environment Linux x86_64 / Python 3.13.5 only; no external CI or different Python/OS validation in this checkpoint. No independent review, SELF_REVIEW verdict, agent behavior trial, or actual IQScope migration performed. Stop after publishing evidence; owner must authorize the next step. Passing tests do not establish P7 or upstream independent acceptance.

## P7.6.3 — static SELF_REVIEW (2026-12-17, RED)

See [SELF_REVIEW_P7](SELF_REVIEW_P7.md) for target/base, static audit
coverage, ACOV-01–10 traceability, seven findings with source locations,
contract, impact, proposed independent reproduction and acceptance criteria.
Implementation-author review only; the restored GDI HEAD was
`27f9d5c1a25c11321e44f60873abd5528e4e674e`, with starter/templates/tests
identical to tested implementation `eb71bfae8106d3733f403edc14e9eb52c87fd1b6`.
One static delta pass, RED (3 HIGH, 4 MEDIUM); not dynamic test results
and not an independent IAR. Previous P7.6.1 observed PASS 173/173 is unchanged.
Every new negative/positive reproduction in the report is NOT_RUN.
No checker, unittest, CI, agent trials, remediation or IQScope operations
were performed here. Preserve the existing matrix and evidence; F006
identifies an exact X07 diagnostic mismatch rather than changing the oracle.
Owner decision required before remediation; repeat affected and full
regression checks on the actual corrected candidate before advancing.

## P7.6.2 — F001–F007 и повторная проверка

Исходный снимок `c0ad477`. При выполнении новых и уточнённых отрицательных
проверок на нём 10 методов обнаружили 16 расхождений с учётом subtests.
После исправлений 62/62 PASS в адресном наборе и 182/182 PASS в полной
регрессии (Python 3.10.12, 84.279 s). Все три проверки чистого starter
завершились с кодом 0. Наблюдения, контроли и область вывода в
[повторном SELF_REVIEW](SELF_REVIEW_P7_RECHECK.md).

## F001 — недоступный PLAYBOOK после повторного ИАР

С базового `bfb63e0` новый тест воспроизводит ложный ERROR/1.
После исправления он проверяет SKIPPED/2 при существующей прямой ссылке,
ERROR/1 при отсутствии прямой ссылки и приоритет независимой ошибки
при одновременном SKIPPED. Команда
`bash history/P7_IAR_RECHECK/fixtures.sh` выполнила 10 контролей, 0
расхождений, включая нечитаемый PLAYBOOK с фактическим `chmod 000`.
Адресный модуль `test_normative_coverage` — 24/24 PASS, полная серия
`python -B -m unittest discover -s tests -v` — 186/186 PASS за 110.861 с.
Linux, Python 3.10.12. Три проверки чистого starter — exit 0.
