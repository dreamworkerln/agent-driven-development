# P7.6.3 — SELF_REVIEW of the integrated P7 candidate

Date: 2026-12-17 (owner timezone). Reviewer: implementation author, SELF_REVIEW,
not independent. Status: COMPLETE for this **static, delta-scoped pass**;
verdict **RED**. This is not an independent IAR or a product acceptance.

## Scope and governing contracts

- Exact implementation target: `eb71bfae8106d3733f403edc14e9eb52c87fd1b6`
  (P7.5); clean restored checkout: `27f9d5c1a25c11321e44f60873abd5528e4e674e`.
  GDI pull PULLED, publication `bbe15b4943bcdc9495ed7a261d5fefc1cb8e875634fc3ca12cc79dd55821c7c5`.
  Git diff between these revisions changes only four root documentation files;
  starter tree `2cad9a1f617ec72ae86b1a3bfd9f152f40efbf39`,
  templates `6bef757dff41de41e06737b35c8e347502c4bc88`,
  tests `588dec71a4dc094c025939bfb60fbf0a90b7e862` are unchanged.
- Design baseline before P7 implementation: `c3e741a355cb324e534dc635f3866c140a3faeea`.
  Governing [ACOV-01–10](../ARCHITECTURE_COVERAGE_DESIGN.md),
  [Technical contracts §11](../TECHNICAL_CONTRACTS.md), existing §§1–10,
  [DOCUMENTATION](../starter/docs/development/DOCUMENTATION.md),
  [WORKFLOW](../starter/docs/development/WORKFLOW.md),
  [PLAYBOOK](../starter/docs/development/PLAYBOOK.md),
  TODO/Review/Evidence policies, [MIGRATION §11](../MIGRATION.md).
- Checked actual P7 delta (49 files, 4396 insertions, 365 deletions):
  new architecture catalog and normative route checker, shared Markdown and
  TaskStore interactions, assessment evidence traversal, ADR resolver/query,
  conditional review profile, template/policy routes and targeted test oracles.
  Read the changed control flow and selected adjacent legacy paths. Compared
  requirements with implementation and implementation with requirements.
  Not an exhaustive P0–P6 re-audit or all possible Markdown rendering cases.
- Previous P7.6.1 actual result: 173/173 full regression, 103/103 focused,
  ten commands exit 0. See [VALIDATION](../VALIDATION.md#p761--completed-local-technical-validation-2026-12-16).
  This review does not change those results. No checker, unittest, CI,
  experimental fixture execution, agent trial or IQScope operation in this pass.
  Findings below are **source-inspection results**, with precise reproduction
  recipes (NOT_RUN). Predicted exit codes are not observed execution.
  VERIFIED means the limited source-level contradiction is directly visible;
  LIKELY means the proposed integrated reproduction still needs verification.
- User authorized SELF_REVIEW and commit/GDI preservation, not remediation.
  No changes to starter, templates, tests, accepted designs or IQScope.

## Mechanism inventory (delta, methodology implementation not a downstream project)

Inventory from accepted contract: L1/L2/L3/L4 checks (§11.2); independent L0
and WF routes (§11.3); TODO assessment and ADR↔TODO (§11.4); WF-21 review
profile (§11.5); shared snapshot/evidence/diagnostics (§11.6); migration
and compatibility (§11.7).

Independent code-side inventory from actual production tool entry points and
imports, not the SYSTEM_MAP of the empty generic downstream starter:
`docs.py inspect` → `architecture_support.ArchitectureCatalog` and
`NormativeCoverage` (shared Markdown, path and status checking);
`tasks.py` / `reviews.py` → `TaskStore` → `TaskArchitecture`
(mechanism rows, scoped L2, assessment, ADR catalog, related query);
`review_model.parse_review` → conditional profile; `EvidenceCatalog`
typed graph and compact evidence discovery; shared `common` path,
snapshot, diagnostic and safe-write primitives and record discovery.
No additional CLI/server/registry was introduced. The empty starter map
is intentionally not a registration of the methodology's own internal
tools (root AGENTS explicitly defers self-bootstrap). The two lists have
corresponding responsibilities; code-side checks revealed the discrepancies
below. No claim about actual mechanisms in IQScope or another downstream.

## Audit Coverage

| Direction | Method / scope | Status | Evidence / limitations |
| --- | --- | --- | --- |
| DOC_TO_CODE | Accepted P7 contracts → changed tool and policy paths | PARTIAL | Traceability matrix; F001–F007; no new execution |
| CODE_TO_DOC | Changed entry points, imports, shared model and catalog paths → contract | PARTIAL | Inventory above; no downstream production tree examined |
| L1_L4 | Map, declarations, roles, statuses, paths, tests, retired rows | PARTIAL | Static paths and existing A/X tests; assorted parser corner cases remain |
| CONTRACT_SEMANTICS | Static analysis of structural criteria and agent procedures | PARTIAL | F001–F007; actual workflow behavior requires E trials |
| STATUS_EVIDENCE | TODO closure/legacy, REVIEW verdict/profile, compact evidence | PARTIAL | F001, F002, F004, F006; chronology and provenance not inferred |
| NORMATIVE_ROUTES | Constants, L0-only graph, required indexes, WF sections and project additions | PARTIAL | F003, F007; checked core procedures and route constraints, no actor traces |
| ADR_TODO | Shared resolver, scope and relation metadata, query, snapshots | PARTIAL | F005, F006; no actual baseline migration or concurrency experiment |
| CHECKS | Existing result/fixtures vs accepted oracle and control flow | PARTIAL | P7.6.1 preserved; new reproduction recipes NOT_RUN |

## ACOV traceability

'Present' means relevant implementation/text is present statically, not that
the requirement is accepted. 'Gap' means at least one concrete discrepancy.

| Decision | Candidate evidence and assessment | Remaining |
| --- | --- | --- |
| ACOV-01 | DOCUMENTATION mechanism criteria, WF-03/04/21 code discovery and boundaries; present | E01/E02/E05 and real project's inventory |
| ACOV-02 | SYSTEM_MAP, SYSTEM_CARD, combined/shared L3, ArchitectureCatalog L2 fields/refs, A01–A13, X01–X06; present with F002 (substantive sections) | Semantic links/statuses and regressions after correction |
| ACOV-03 | AGENTS, WF-04/06/07, DOCUMENTATION lifecycle and retirement; present | E01/E02/E06; chronology and actual scope only by engineering review |
| ACOV-04 | L0 direct and graph, independent constants, indexes, WF-01–21, project routes; gap F003/F007 | Real project norm graph, E07/E12 |
| ACOV-05 | WORKFLOW DoD, TODO metadata and conditional closure, typed evidence; gap F002/F004/F006 | E03/E08/E10, baseline provenance |
| ACOV-06 | WF-21 two-way inventory, REVIEWER, profile & scope fields, no new review type; gap F001/F007 | E04/E05/E06/E11, independent IAR |
| ACOV-07 | Existing parsers, strict L1/L2 table, ordinary link checks, canonical IDs; gap F001/F002/F003/F007 | Focused grammar probes and recheck |
| ACOV-08 | Diagnostics 0/1/2, missing/unavailable distinction; gap F004/F005 | Differential failure probes incl. mixed exit priority |
| ACOV-09 | Relation/Origin metadata, related-adr active/archive and status warnings; gap F005 (supersession unavailable), remaining semantic scope | E09 plus real migrated relations |
| ACOV-10 | Previous executed regressions PASS; X07 oracle drift F006 and other test-sensitivity gaps | Remediation and recheck; E01–12 + repeats, independent IAR, IQScope and owner decision |

## Findings

Line numbers are in the exact implementation target; no fixtures were written
or run in this pass. Proposed corrections are acceptance criteria, **not**
authorized changes. Confidence is restricted to what the cited source proves.

### F001 — Completed architecture profile accepts a section with no inventory content

HIGH / VERIFIED (static) / DEFECT / INTRODUCED / acceptance-blocking.

**Location:** `starter/tools/review_model.py:159–182`,
`record_validation.py:78–88`; `tests/test_review_architecture.py:74–80`.
**Contract:** §11.5 requires Mechanism inventory for completed WF-21 with
two lists/comparison/method/limits; NOT_APPLICABLE needs an explicit reason.
**Failure Scenario:** Take the valid COMPLETE/GREEN profile fixture; replace
its Mechanism inventory body with only `### Registered mechanisms` followed
by `### Discovered mechanisms` (no actual content), keeping all other
sections/table valid. Separately set one permissible direction (e.g. ADR_TODO)
to NOT_APPLICABLE, with method and evidence cells both `-`.
**Evidence:** The profile invokes only `body_section(md, 'Mechanism inventory')`;
that helper treats ANY nonblank prose line, including an H3 heading, as body.
Coverage parser only checks cells for nonemptiness; the profile checks status
and direction combinations but no presence of an actual reason. A heading-only
inventory and dash-only exclusion thus satisfy these predicates. The existing
negative controls use absent section, comment-only section and empty cell,
not these forms. This proves a structural acceptance gap, not arbitrary
false semantic claims or the behavior of a real auditor.
**Impact:** An incomplete architecture report can meet formal profile
validation, including GREEN, without the mandatory inventory or exclusion
reason. The current formal gate fails to establish even substantive presence.
**Acceptance Criteria:** Reject heading-only/comment-only/bare-placeholder
inventory and placeholder/no-reason permissible exclusions with
ACOV-REVIEW-PROFILE; keep valid content or links to details and justified N/A,
RED/INCONCLUSIVE partial coverage and ordinary legacy review compatibility.
Do not attempt to automatically infer completeness/truth of two inventories.

### F002 — Placeholder-only architecture assessment can satisfy the new closure gate

HIGH / VERIFIED (static) / DEFECT / INTRODUCED / acceptance-blocking.

**Location:** `architecture_support.py:74–78,315–327`;
`task_architecture.py:207–222` (assessment), `46–83` (metadata).
`tests/test_task_architecture.py:91–98` tests bare TBD.
**Contract:** §11.2 requires nonempty L2 subsection content;
§11.4 demands substantive visible assessment, not an empty field/placeholder,
and eligible coverage PASS for current CLOSED.
**Failure Scenario:** In a valid closed TODO fixture with NONE/PASS, replace
entire Architecture Coverage body with the ordinary list item `- TBD`.
A second mutation leaves only a valid unused link definition, e.g.
`[unused]: evidence/result.md` (the file exists). Compare plain `TBD`.
The same content-only mutation in an L2 Purpose section is a sibling case.
**Evidence:** The actual assessment test is any `meaningful(line)` in
`md.prose`, excluding ATX headings. `meaningful` tests the raw stripped
line against exact placeholder tokens only. Both `- TBD` and the reference
definition are nonempty nonmatching strings; Markdown.prose retains the
definition, although definitions alone are not visible content/use.
L2 subsection validation uses the same predicate. No further assessment
body check establishes substantive presence; the evidence adapter follows
actual link uses only. A complete valid fixture passing other gates will
not gain an error through these predicates. Prior test only proves plain TBD
rejected. Integrated CLI reproduction NOT_RUN.
**Impact:** Current TODO can appear formally closable with no actual assessment,
and required L2 content may be entirely absent from the rendered subsection.
This is not a request for NLP or truth checking; these are deterministic
empty/placeholder cases in the supported grammar.
**Acceptance Criteria:** Negative controls reject obvious placeholder-only
lists and sections consisting only of unused reference definitions
(ACOV-TODO-SCHEMA / ACOV-L2-SCHEMA); accept genuine Markdown prose/lists
and actual links to applicable compact details. Keep closure/legacy semantics.

### F003 — Declared project normative files outside legacy discovery escape link validation

HIGH / LIKELY (static path) / DEFECT / INTRODUCED / acceptance-blocking.

**Location:** `docs.py:19–21,54–113,150–169`;
`architecture_support.py:509–528,539–595,609–655,745–760`.
**Contract:** ACOV-04 existence, integrity, reachability and applicability;
§11.3 project additions may be outside the default docs tree; §11.6 existing
links and metadata checks plus mandatory project routes.
**Failure Scenario:** Extend the valid project-route fixture in
`tests/test_normative_coverage.py:test_project_route_and_extensions` with
a required `project/BUILD.md`. Leave its AGENTS table link valid. Add
`[Compiler requirements](MISSING.md)` inside project/BUILD.md; target absent.
Also test an unclosed fence in this same mandatory file, compared with one
in a mandatory docs/development file.
**Evidence:** Initial ordinary link/fence checking iterates parsed root
entrypoints and docs/todos/reviews. The later normative checker lazily adds
project/BUILD.md to its own parsed copy; load does not diagnose fence/
ordinary link integrity. routes catches ValueError and simply continues;
if the broken link is not itself a separately enumerated mandatory target,
neither reachability nor required-route membership diagnoses the missing
inner link. The ordinary validation loop has already finished and never sees
the file. Predicted otherwise-valid check exit 0, not run.
**Impact:** A declared required project rule can point to missing material
without the document checker noticing its internal link error. Real downstream
projects may put BUILD/GDI/CI-specific rules outside docs/; this is precisely
the supported project addition path.
**Acceptance Criteria:** The linked mandatory project Markdown participates in
the same ordinary local-link/fence integrity checks as initial documents;
missing target/invalid syntax is ERROR, actual read failure SKIPPED incomplete,
and no external/raw content is read merely because linked. Preserve legitimate
project routes and separate L0 graph.

### F004 — Unavailable compact child of an assessment is reported as an established error

MEDIUM / VERIFIED (static) / CONTRACT_INCONSISTENCY /
INTRODUCED (new assessment path via PRE_EXISTING catch) / acceptance-blocking.

**Location:** `task_architecture.py:198–222,229–230`;
`evidence_support.py:123–138,156–163,192–227`;
`task_model.py:194–195,229–236,238–251`.
**Contract:** ACOV-08 and §11.4/11.6: obligatory unavailable evidence is
SKIPPED incomplete (2); confirmed absent/invalid evidence ERROR (1);
assessment uses the shared EvidenceCatalog, not a verdict dependency.
**Failure Scenario:** Valid active or CLOSED task with assessment link to
DETAIL.md and its explicit child `### Evidence` link to existing child.md (not the direct validation-gate result).
Simulate PermissionError exclusively on reading this child.md
(e.g. patch TaskStore.read for that file). All other inputs readable and valid.
Control: remove child.md instead; mixed case retain separate definite error.
**Evidence:** Assessment itself is read through guarded and handles OSError
as SKIPPED, then the typed child is added to EvidenceCatalog. In scan the
result leaf is read through evidence_path/store.read. The PermissionError
propagates into structure's `except (ValueError, OSError, RuntimeError)`,
which calls store.error (unconditional ERROR), not incomplete. The same
catch existed at design baseline for ordinary evidence; P7 added this new
assessment traversal to it. Predicted exit 1 instead of 2; no dynamic result.
**Impact:** The checker blocks work as if a definite evidence violation was
established instead of distinguishing unavailable input; misleading impact/
recovery guidance and exit contract violation (no false PASS alleged).
**Acceptance Criteria:** In isolated assessment positive/negative controls,
unreadable required compact link produces SKIPPED incomplete (ACOV-UNAVAILABLE
where P7 requirement applies), missing and invalid produce ERROR; combined
unrelated ERROR + incomplete reports both with exit 1. Preserve raw evidence
non-reading behavior and existing evidence regressions.

### F005 — Supersession with an unreadable successor yields a false absence diagnosis

MEDIUM / VERIFIED (static) / CONTRACT_INCONSISTENCY / PRE_EXISTING
(relevant to P7 acceptance) / acceptance-blocking.

**Location:** `docs.py:72–81,135–149`; before P7 the same condition
exists in baseline `docs.py:126–140`.
**Contract:** ACOV-08, ACOV-09; §11.6 must not cascade missing target diagnosis
from unavailable required file.
**Failure Scenario:** Two canonical indexed ADRs, ADR-001 Superseded, with a
valid Superseded by link to ADR-002 Accepted. Simulate PermissionError on
ADR-002 read_text alone (exists, path valid). Keep other docs valid.
**Evidence:** read failure recorded as SKIPPED, and successor omitted from
parsed. Supersession check accepts target only when in parsed, hence no
targets and unconditional ERROR "Superseded ADR requires a local replacement
ADR link" despite a present link. This is a static path proof; integrated
exit prediction 1 instead of 2. Compare confirmed missing successor.
**Impact:** Misclassifies integrity and blocks on a nonexistent absence finding;
the old contract handling conflicts with the now-accepted ACOV-08/09.
**Acceptance Criteria:** Existing canonical but temporarily unreadable
successor gives incomplete without spurious missing-link error; absent,
noncanonical or unacceptable replacement remains ERROR; independent errors
retain priority. New regression alongside previous unavailable-catalog check.

### F006 — X07 regression asserts a different diagnostic from the approved test matrix

MEDIUM / VERIFIED / VALIDATION_GAP / INTRODUCED / acceptance-blocking
for the exact ACOV-10 validation contract.

**Location:** `VALIDATION.md:1081` (X07), `task_architecture.py:64–72`,
`tests/test_task_architecture.py:108–116`.
**Contract:** ACOV-10, §11.6 and VALIDATION matrix: negative tests assert
specific intended diagnostic and object, not simply nonzero exit.
**Evidence:** X07 explicitly requires exit 1 ACOV-TODO-SCHEMA when reopened
with stale legacy marker. Current code raises ACOV-TODO-CLOSURE instead,
and the test asserts that same alternative diagnostic. The previous 173/173
run can pass yet does not test the specified oracle. CLOSURE is plausible
for actual invalid closure; reopened record is not CLOSED. No exit 0 bypass
or runtime failure is claimed.
**Impact:** Traceability of passed test to agreed negative criterion is not
exact; diagnostics drift masked by synchronized implementation and test.
**Acceptance Criteria:** Reconcile the accepted diagnostic classification
explicitly (prefer matching X07 without silently changing the oracle;
coordinate a contract/test change if needed), preserve valid legacy CLOSED
warning and new closure without PASS rejection, exercise actual CLI, correct
current-assessment reopen and explicit invalid shape.

### F007 — Profile rows and workflow text can evade structural validation via the Markdown subset

MEDIUM / VERIFIED (static) / DEFECT / INTRODUCED / acceptance-blocking
for the claimed formal grammar.

**Location:** `review_model.py:148–176`,
`architecture_support.py:725–743`, `markdown_support.py:274–280,315–318`.
**Contract:** §11.3 nonempty visible WF sections, actual reading links;
§11.5 precisely one row per mandatory direction and exact profile header.
**Failure Scenario:** (a) Insert a second DOC_TO_CODE table row within
a valid COMPLETE/GREEN profile, but omit the initial outer pipe
(`DOC_TO_CODE | Scoped review | NOT_CHECKED | Actual limits |`).
It is a pipe-containing duplicate row, not a valid correction.
(b) Keep an existing workflow except replace its entire Procedure section
with only `[unused]: DOCUMENTATION.md` (valid unused definition; no procedure).
**Evidence:** (a) coverage_table filters only startswith pipe, so malformed
or renderer-accepted no-leading-pipe row is silently discarded, independent
of the strict table reader used for L1/WF selection. The later duplicate/
incomplete-status logic never sees it, even though all required good rows
remain. (b) Workflow body test uses md.visible and meaningful while excluding
heading lines, but reference definition is still present in visible; ordinary
link checking validates the unused definition yet does not contribute a
reading route. There is no substantive Procedure. Both are mechanically
recognizable structural concerns, not a claim that checker should assess
quality of instructions. Proposed fixtures NOT_RUN.
**Impact:** Duplicate audit row (including contradicting status) or empty
workflow body may be formally accepted despite promised unique/required
structure and L0 process navigation.
**Acceptance Criteria:** For profile, reject malformed/duplicate rows instead
of silently dropping them, while preserving compatibility of ordinary reviews.
For WF, unused definitions alone and bare placeholders do not constitute a
required nonempty subsection; valid link uses and genuine procedures remain.
Check ACOV-REVIEW-PROFILE/ACOV-WF-SCHEMA respectively. Avoid a separate
Markdown parser or semantic workflow validator.

## Test sensitivity and limitations (not additional established defects)

- P7.6.1 noted C08 placeholder vs literal-empty scope; schema-level C06–C08,
  C09 partial assertions instead of exact full list, X09 direct recheck rather
  than actual rejected write, X11 no instrumented outside-root-read proof,
  X12 unregistered source comment rather than a real discovered mechanism.
  These remain limitations and should be addressed when authorized. Preserve
  old assertions and exact evidence, not rewrite them to obtain PASS.
- Review profile grammar must not become a generator or truth validator.
  Neither exit 0, metadata nor written findings prove actual agent reading,
  real mechanism ownership, completeness of the code-side list, actual
  scope/chronology, permission, review independence or applicability of N/A.
- The current pass does not establish full semantics of all WF-01–20,
  complete all parser/IO/race/symlink corner cases, rerun P0–P6, establish
  runtime portability or complete semantic migration. No new experiment
  results. E01–12 and repeats, independent IAR, IQScope pilot stay NOT_RUN.

## Assessment

RED due to directly established formal-structure and oracle gaps (F001,
F002, F006, F007) even without executing the new recipes; F003–F005 identify
additional paths to reproduce in the authorized remediation checkpoint. This is
a bounded engineering judgment by the author, not a new technical test run
or independent negative result. HIGH 3, MEDIUM 4, total 7 findings; all
proposed to block upstream acceptance until resolved/reassessed. No severity
or acceptance decision imposed on the owner.

Recommended next action: discuss findings and obtain explicit authority for
P7.6.2 remediation (first confirm negative and positive controls on disposable
fixtures; fix actual upstream causes within accepted contracts, then focused
and full regressions on exact candidate, evidence, commit/GDI and re-review
findings). Where the contract itself is ambiguous, seek agreement rather
than change it silently. Do not move to behavioral trials or independent IAR
on this RED candidate, or migrate IQScope before the upstream gate.
