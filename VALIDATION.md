# Validation of the template and its adoption

## Status and scope

Use this guide to check a template revision and its adoption in an existing
project. For earlier runs, audit decisions and their limits, see the
[validation history](history/VALIDATION.md). For migration steps, see
[MIGRATION](MIGRATION.md#8-приёмка-миграции).

Distinguish historical starter 0.1 results, documentation smoke checks on
the current snapshot, new-tool unit/integration tests, and practical pilot
acceptance. Record actual revision, commands, results, environment and
limitations. A successful mechanical checker is not product acceptance.

## Current checker (P2)

Documentation checks cover entry points, inventories, local Markdown paths,
supported heading fragments, reachability, ADR identity and architecture fields.
Check directory links via README.md, duplicate anchors, code fences, escaped
links, inline code, comments and reference links. Verify root containment and
symlink handling. Check source line references for file existence only.
Record unsupported fragments as SKIPPED. Raw HTML, full GitHub rendering
and external URL availability require separate verification.

## Current mechanical checks

From methodology root:

```sh
python3 -B starter/tools/docs.py --root starter check
python3 -B starter/tools/tasks.py --root starter check
python3 -B starter/tools/reviews.py --root starter check
python3 -B -m unittest discover -s tests -v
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

### Regression controls from independent review

- Check Markdown links at the usage site, including code labels, images,
  reference definitions, self-links and escaped delimiters. Compare docs,
  evidence, ADR and search results. Reject drive-relative paths and unsafe
  evidence aliases. Check links and anchors after inventory generation.
- Check both creation commands reject invalid evidence before writing or
  consuming an ID. Verify directly linked local acceptance criteria and unique
  task-local IDs without duplicating definitions.
- Exercise direct verdict compatibility, invalidation and indirect evidence
  warnings. For RETRACTED require a reason and supporting reference. For fresh
  COMPLETE require structured findings or an explicit accepted no-findings
  declaration. Preserve incomplete historical imports without inventing IDs.
- Compare CLI help with TOOLING, verify PLAYBOOK routes and permissions,
  and check local links, anchors and fenced examples in changed documents.
  Cover WF-21 through the architecture scenarios below.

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

## P7 operational documentation validation (pilot)

[TOOLING](starter/docs/development/TOOLING.md) is the CLI reference;
[PLAYBOOK](starter/docs/development/PLAYBOOK.md) defines WF-01..WF-21.
Assess usability in real work in the target project, independently of technical checks.
OP-01..OP-10 below are retained as a coverage map, not a mandatory artificial
campaign or permission to manufacture work.

### Setup and isolation

- For P7 use the actual target project baseline and selected upstream revision,
  with separate migration branch and expressly authorized scope. Do not
  migrate or change any target project during P6. Small temporary fixtures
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
<a id="p7-architecture-coverage-проект-программы-испытаний"></a>
## P7 Architecture Coverage — проект программы испытаний

Дата: 2026-12-16. Статус **Accepted** как план испытаний, не результаты испытаний. Основание:
[ACOV-01–10](ARCHITECTURE_COVERAGE_DESIGN.md), [технический контракт §11](TECHNICAL_CONTRACTS.md#11-p7-architecture-coverage-проект-технического-контракта).
P0–P6 и OP-01–10 сохраняются; OP — карта наблюдаемой эксплуатации, не
обязательное создание продуктовых задач. Используйте согласованную владельцем
ветку dev для разработки методологии. Для создания другой ветки требуется разрешение.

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
Required coverage under ACOV-10: one trial per E01–12 and one additional independent-context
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
| target project migration | Actual published baseline and mapping, preserved history/contracts/permissions, verified diff and checks, full WF-21 |
| target project practical use | Separately authorized real task, applicable OP coverage, architecture assessment and actual evidence |
| Final P7 acceptance | Independent pilot review, remaining limitations explicit, required evidence and owner decision |

Neither this proposed plan nor a passing structural check is a result of P7.

### Cross-CLI and migration controls

| Scenario | Expected control |
| --- | --- |
| P7 cross-CLI map/card/ADR/TODO/profile gate | Valid declared fixture passes three CLI checks; related-adr finds the task. Profiled GREEN with incomplete CHECKS rejected by both task/review CLI with ACOV-REVIEW-PROFILE and review ID. Restored valid GREEN cannot replace missing TODO PASS: ACOV-TODO-CLOSURE and TODO ID. Read-only and restoration controls. |
| P7 historical CLOSED migration | Missing new metadata rejected; explicit historical shape yields ACOV-TODO-LEGACY warning without changing prior acceptance or REVIEW bytes. Reopened record retaining legacy rejected; old metadata/body comparison. |

Use a synthetic fixture for the migration regression. Verify actual migration
equivalence and legacy provenance separately against the published baseline.

### Verification sequence

1. Verify the published revision, branch, full HEAD and clean checkout.
   Record the environment, interpreter version, snapshot and commands.
   If the candidate changes, identify evidence that no longer applies.
2. With explicit permission run the commands in [Current mechanical checks](#current-mechanical-checks).

3. Record per-command exit, actual test identities/counts, stdout/stderr and
   limits. Confirm baseline/negative controls and specific diagnostics for
   A–D/R/X, old P0–P6 assertions and both cross-CLI scenarios. Review ACOV-01–10
   mapping; note absent tests as gaps, not PASS; verify read-only/safe-write
   properties and migration fixtures. Raw logs outside Git per project policy.
4. Review the exact integrated candidate and test sensitivity. Resolve
   discovered blockers, rerun affected/full regressions on final candidate,
   save actual results and record the commit and GDI checkpoint where applicable. No external CI by default.
5. P7.6 only after sufficient technical evidence: obtain permission for
   isolated E01–12 + repeats with standard-agent coordinator, confirm context
   isolation and resources; independent IAR separately. P7.7 after upstream
   technical acceptance; preserve the target project’s actual history and separately select
   a practical product task. No P7 acceptance at this checkpoint.
