# Technical contracts — starter next revision

Дата: 2026-12-14. Исходный снимок: [6f4bafcbd63f7dd88953f4e74e4ddfbeffc49fe4](https://github.com/dreamworkerln/agent-driven-development/tree/6f4bafcbd63f7dd88953f4e74e4ddfbeffc49fe4).
Статус: техническая спецификация к реализации (P0), не результат реализации
или тестирования. Основание: принятые D1–D37, R10.1, I1–I6.1.
[TODO design](TASK_MANAGEMENT_DESIGN.md), [Review design](REVIEW_MANAGEMENT_DESIGN.md),
[Integration analysis](INTEGRATION_ANALYSIS.md). Здесь конкретизируются
форматы и интерфейсы, не отменяются инженерные правила, разрешения и исторические
решения. При необходимости изменить их — отдельное согласование.
После реализации перенести технические нормы в поставляемые policies/templates
и CLI help без второго независимо поддерживаемого контракта.

## 1. Root, files, discovery and identifiers

Python 3.9+, stdlib. Работа на локальном checkout, без сервера/API/CI.
Три независимых entry points, общий параметр --root PATH перед subcommand,
по умолчанию cwd. Не искать автоматически родительский Git repository;
подпроект может иметь собственный project root. Проверять, что root существует.
Все текстовые records UTF-8. Канонические записи:

```text
todos/TODO_001_FIX_TIMEOUT/TODO.md
todos/TODO_042_RESOURCE_BUDGET/TODO.md
todos/TODO_042_RESOURCE_BUDGET/DESIGN.md
todos/TODO_042_RESOURCE_BUDGET/evidence/MEMORY_STRESS.md
todos/archive/TODO_009_OLD_TASK/TODO.md
reviews/REVIEW_014_CACHE_IAR/REVIEW.md
reviews/REVIEW_014_CACHE_IAR/evidence/snapshot.md
reviews/archive/REVIEW_002_OLD_REVIEW/REVIEW.md
```

По I6.1 всегда одна папка на запись. Discovery: только непосредственные
дочерние каталоги domain root или domain root/archive; префикс TODO_ либо
REVIEW_, номер положительный, каноническое представление min-width 3
(format n:03d), затем underscore и непустой стабильный slug.
Для создаваемых/мигрируемых имён portable slug ASCII A–Z/0–9/underscore,
без начального/конечного underscore, длина до 80 символов. new выводит slug
из title (uppercase, разделители → underscore, удалить крайние underscore);
если подходящий slug не получается, требовать --slug. Unicode title сохраняется
в metadata, имя каталога не обязано дословно повторять его. При миграции
сохранять ID, разрешать конфликт имён осознанно. ID = номер с namespace,
не slug, не путь. Не переименовывать при изменении title.
Проверять отсутствующий main file и ID directory ↔ metadata, дубликаты номера
active/archive, malformed record-looking paths и legacy flat records (сообщение
о необходимости миграции, не игнорирование и не dual-format).
Не рекурсировать за records внутри дополнительных материалов. Evidence,
ID_RESERVATIONS.json и archive — служебные соседи, не records.
Не следовать за symlink-record directories или symlink-main files;
не разрешать managed paths выходить из root через symlink. Для read-only
обычных Markdown-ссылок сохранять действующую политику границ root.
Архив только terminal: TODO CLOSED/CANCELLED/SUPERSEDED, REVIEW COMPLETE/
CANCELLED (исторический импорт с неизвестным статусом не объявлять
терминальным автоматически). Move целого каталога по I6.1 вручную, обновить
внешние ссылки и inventories; собственные relative links остаются, общие/
внешние evidence не перемещать автоматически.

ID namespaces TODO, REVIEW независимы. Positive F/A IDs с min-width 3,
локальны внутри REVIEW; AC-01 с min-width 2 внутри TODO. Без alias 0001
для 001; без reuse/renumber, даже для отозванного finding.
Опциональный domain/ID_RESERVATIONS.json — объект с optional retired и
reservations arrays (если отсутствуют, пустые). retired entry {id,reason};
reservation {from,to,owner,created}, positive integer inclusive range,
nonempty owner, valid date. Не пересекать диапазоны, не использовать retired.
Обычный new: max(records,retired,all reserved upper bounds,0)+1.
Reserved new --reservation-owner OWNER: только из согласованных диапазонов
этого owner, минимальный ещё не использованный номер, не retired, не чужой.
При исчерпании — error, не переходить молча на чужой диапазон.
Удалённые исторические номера фиксировать retired до новой выдачи.
Владение диапазоном устанавливается координацией на общем ref; checker
не может доказать автора по текущему assignee, не вводить ложный lock.
Результат allocation выводить явно. Проверка объединённого checkout
обязательна после параллельной работы.

## 2. Markdown and common JSON conventions

Один H1 title, затем ровно одна секция ## Metadata с одним fenced json
object в начале TODO.md/REVIEW.md. Blank lines допустимы. Парсер знает
ATX headings и fenced blocks (backticks/tilde), не воспринимает headings
внутри fence как секции. Разрешённый JSON — fence с info string json,
один объект без duplicate keys, NaN/Infinity, comments или trailing commas;
strict type checks (boolean не integer). Unknown fields в машинных схемах
ошибка; необязательные поля опускаются, не заменяются пустыми фиктивными
значениями. null только в явно перечисленных исторических исключениях.
Dates — реальные Gregorian YYYY-MM-DD, created <= updated.
Machine title — nonempty single-line string, H1 — читаемое название;
metadata title используется в inventory. IDs и paths case-sensitive,
учитывать коллизии на case-insensitive filesystem. Free text nonempty там,
где обязателен. Arrays typed, без duplicate IDs/links/tags; unused arrays
могут отсутствовать. Не пытаться оценивать правдивость текста.
Имена обязательных структурных секций ниже; дополнительные Markdown
разделы свободны. Примеры кода вне designated sections не являются metadata.
Детали допускаются ссылками; основной файл содержит минимум для навигации.

## 3. TODO schema

Mandatory: id, title, design (DRAFT/ACCEPTED), execution
(OPEN/IN_PROGRESS/PARTIAL/IMPLEMENTED/CLOSED/CANCELLED/SUPERSEDED),
verification (NOT_RUN/PARTIAL/PASS/FAIL/INCONCLUSIVE), created, updated.

Optional:
| Field | Type / condition |
| --- | --- |
| milestone | nonempty string, ROADMAP identity if used |
| priority | nonempty string, project policy |
| depends_on | array TODO-ID |
| blockers | array of {reason,since} (date) |
| deferred | {reason,since} |
| superseded_by | TODO-ID, required at SUPERSEDED |
| assignee | nonempty string; not permission/lock |
| tags | nonempty strings array |
| cancellation_reason | required at CANCELLED |
| origin_findings | array of full REVIEW-ID/F-ID, current links |
| validation_gates | array of gate objects, see below |

Gate object: mandatory id (unique local nonempty identifier matching
[A-Z][A-Z0-9_]*), required (boolean), result (NOT_RUN/PARTIAL/PASS/FAIL/
INCONCLUSIVE/NOT_APPLICABLE); optional evidence (relative path string with
optional supported anchor to compact Markdown record), reason (nonempty string).
evidence required for recorded result other than NOT_RUN; reason required
at NOT_APPLICABLE. Evidence for applicability may link to the justification
in TODO itself. Relative path resolves from main record, may reach shared
evidence/REVIEW within root. No direct raw external path as gate evidence;
compact repo record contains locators. No machine readiness, percentage,
archive flag or duplicate AC/plan in metadata.

Minimum body: ## Description for every record; ## Scope and
## Acceptance Criteria before authorized implementation (AC-01, AC-02...
local identifiers, e.g. list item "- AC-01: ..."); ## Plan if needed,
may link detailed plan. DRAFT + IN_PROGRESS for authorized design work
does not by itself mean implementation started. PARTIAL execution:
## Progress with completed/remaining scope. SUPERSEDED: reason and
transferred scope in text, link superseded_by. CLOSED: scope/AC,
## Result (actual outcome and evidence), applicable gates, DoD/closure
checkpoint and approval per project. No forced empty sections; links to
details are accepted where they identify substantive content. AC definitions
may be directly linked from the Acceptance Criteria section (local Markdown,
optional anchor, including sections of the same file); validate unique task-local IDs in those selected definitions,
not arbitrary recursive links. Count selected definitions by resolved file
and source line, then check ID uniqueness across those definitions.

Scheduling and aggregation exactly TODO №3/4/7/8 and I1/I2/I3. Check missing/
self/cyclic dependencies and supersession independently; no READY from
invalid graph. Hard deps satisfied only CLOSED; terminal no scheduling;
DEFERRED before BLOCKED before WAITING before READY; show all reasons.
Historical CLOSED dependent with reopened prerequisite → WARNING per I1,
new closure prohibited. Verification over applicable required gates:
FAIL first, then all PASS, then all NOT_RUN, then any INCONCLUSIVE,
else PARTIAL. No applicable mandatory gate is not PASS; early records
may omit gates with NOT_RUN; before closure require nonempty applicable
mandatory set. Aggregate checked against declared values, not semantic
evidence adequacy. No auto edits. Review gate checks existence and
compatible status/verdict; scope/target/independence and invalidation
apply R5/I3. Direct gates must match the verdict mapping; unknown historical
verdict allows INCONCLUSIVE only. Generic indirect evidence links do not
assert verdict dependency: a PASS chain reaching invalidated/incomplete
REVIEW emits impact warning; when its verdict is the basis link it directly.
Explicit invalidated verdict cannot support new PASS
(ERROR if nonterminal claims PASS from it; historical CLOSED → WARNING).
Do not invalidate solely because HEAD changed. Historical dependencies,
gate applicability and closure transitions require engineering review,
not an inferred history from current files. No fake PASS from missing
data or NOT_APPLICABLE. Checker cannot establish chronological transition
validity by inspecting one checkout alone.

## 4. REVIEW schema

Mandatory id,title,type,status,verdict,reviewer,review_mode,created,updated,target.
type: CODE_REVIEW, IMPLEMENTATION_ENGINEERING_AUDIT, ARCHITECTURE_REVIEW,
TEST_REVIEW,DOCUMENTATION_REVIEW,OTHER.
status: IN_PROGRESS,BLOCKED,COMPLETE,CANCELLED;
verdict: NOT_ISSUED,GREEN,RED,INCONCLUSIVE.
review_mode: INDEPENDENT,SELF_REVIEW,UNKNOWN. R5 combinations:
COMPLETE ↔ issued verdict; other statuses ↔ NOT_ISSUED. CANCELLED reason
required; BLOCKED blockers required (same schema as TODO).
Optional base,previous_reviews (REVIEW-ID array),related_todos (TODO-ID
array),tags,imported_from,blockers,cancellation_reason.
related_todos = subject, not fixes.

target object: repository (nonempty portable locator, not necessarily
GitHub URL), commit (full lowercase hex Git object ID 40 or 64 chars),
checkout (CLEAN/DIRTY), optional branch, snapshot_evidence (relative
Markdown record link, required DIRTY, identifies reconstructible snapshot).
For detached checkout omit branch. Base object optional {commit,reason},
nonempty reason; base commit full SHA. If needed but unknown, limitations.
Format validation is not proof of actual commit existence or exact dirty state.
No mandatory network access. Evidence snapshot may be external via compact
repo record. For binaries link build identity/digest and source as available.

I5 historical import exception: imported_from object required source
(actual original report locator), original_id and original_date
(string/date or null if unknown); optional limitations (nonempty strings),
original_status/original_verdict (original noncanonical labels if necessary).
Local created/updated dates are real import/edit dates. Only for explicit
historical import permit null reviewer/target.repository/target.commit/
status/verdict and checkout UNKNOWN; original_id/date null if not known.
Known status/verdict retained if canonical; unknown/unmapped represented null
with original label where known, not fabricated NOT_ISSUED/GREEN/RED.
Known canonical combinations still respected; missing historical axes marked
in ## Import Limitations, not treated as new review. Imported type OTHER if
not classifiable, mode UNKNOWN if not established; base unknown documented.
Incomplete provenance/evidence listed in imported_from.limitations and
## Import Limitations; inventory derives Imported / incomplete from
unknown values/limitations. Historical import cannot fabricate confidence,
coverage or target. Preserve original full report/reference; normalize
findings only where data supports it. For imported structured findings allow
null for severity/confidence/type/origin/acceptance_blocking only with
explicit documented historical unknowns, WARNING, not valid for new review.
Unstructured historical statements may remain in original report text;
do not imply structured finding count covers them. New acceptance from
incomplete evidence forbidden; historical conclusions remain. No automatic
reclassification of historical RED. Explicitly distinguish importing and
performing a new pass.

Minimum new body: ## Scope (what/exclusions, target in metadata),
## Governing Contracts (applicable sources or reason none).
COMPLETE: ## Assessment and ## Limitations (actual scope/coverage and
rationale; state none known if appropriate); ## Findings (structured
findings or explicit `No findings established.` / `No findings.`), ## Validation as applicable.
IAR requires ## Audit Coverage with applicable directions/methods and
R3 coverage values; do not call partial coverage complete. BLOCKED reason
and CANCELLED reason in metadata/body. No fake empty findings.
Use links to detailed analysis, keep main conclusion and finding statements.

## 5. Finding, triage, re-review and addendum grammar

Only inside ## Findings, each heading "### F001 — Title" (em dash),
one JSON object in fenced json immediately after heading, then readable
fields as bold labels with nonempty content (multiple lines allowed).
Required JSON:
```json
{"id":"F001","severity":"HIGH","confidence":"VERIFIED","type":"DEFECT","origin":"INTRODUCED","acceptance_blocking":true}
```
severity CRITICAL/HIGH/MEDIUM/LOW/INFO; confidence VERIFIED/LIKELY/
HYPOTHESIS/UNKNOWN; type DEFECT/INCOMPLETE_IMPLEMENTATION/
CONTRACT_INCONSISTENCY/VALIDATION_GAP/TECHNICAL_DEBT/OBSERVATION;
origin INTRODUCED/PRE_EXISTING/UNKNOWN/NOT_APPLICABLE. Boolean acceptance_blocking.
Heading ID matches JSON. Required labels Location, Governing Contract,
Failure Scenario, Impact, Evidence, Acceptance Criteria. For hypothesis/
observation/gap, record the unknown or reason not applicable, not fake
contract failure. Structured evidence links can appear in Evidence label.
No verdict computed from severity or count.

## Finding Triage — optional one JSON object keyed by local F-ID:
```json
{"F001":{"disposition":"TRACKED","todos":["TODO_050"]},"F002":{"disposition":"NO_ACTION","reason":"Informational observation"}}
```
disposition PENDING/TRACKED/NO_ACTION/DEFERRED/DISPUTED/RETRACTED.
TRACKED requires nonempty todos, each TODO exists and has origin_findings
reverse link; optional reason. Other dispositions require reason except
PENDING; no active todos for untracked disposition (preserve historical
links in prose). RETRACTED needs supporting evidence: in addition to reason,
`evidence` is a relative compact Markdown record/anchor (including
identifiable in-record text) or full finding ID. Other dispositions omit it.
Validate the reference and include it in explicit evidence discovery;
actual adequacy remains an engineering judgment.
Missing entry PENDING. Derived triage per R7, I4 warnings for cancelled/
superseded linked tasks; do not auto redirect. Reciprocal links checked
even archived. No automatically FIXED.

## Previous Findings Reassessment — optional one JSON object keyed by full
prior REVIEW-ID/F-ID. Object required result: FIXED/STILL_PRESENT/
PARTIALLY_FIXED/RETRACTED/INCONCLUSIVE/NOT_CHECKED, optional finding (local F-ID),
evidence (relative Markdown link or full finding ID), reason.
For FIXED/RETRACTED evidence required; STILL_PRESENT/PARTIALLY_FIXED require
local finding (with its evidence), optional extra evidence/reason.
INCONCLUSIVE/NOT_CHECKED require reason. Original review must be in
previous_reviews or reachable through its history (no cycle); reject self/
unknown IDs. Evidence/reason sufficient for engineering conclusion; no
automatic history rewrite. Scope-limited re-review can explicitly NOT_CHECKED.

## Addenda — optional sections "### A001 — Title", one JSON object
{id,date,author,affected,effect,evidence}, then reasoned Markdown body.
affected VERDICT or local F-ID; effect INVALIDATED for I3 structured
oppositions. Other explanatory addenda can be dated prose outside structured
A-headings without invalidation. evidence relative Markdown link or full
finding ID. IDs local, unique; historical verdict unaffected; derived note
Invalidated if structured addendum targets VERDICT. Finding-level invalidation
not automatically verdict invalidation. Corrections/additions retained, new
verdict needs new REVIEW. No semantic truth judgment by checker.

## 6. Shared evidence syntax

Accepted I6.2 experiment storage refinement (2026-12-14): see [EVIDENCE_POLICY](starter/docs/development/EVIDENCE_POLICY.md). Experiment Recipe (scripts/config/inputs/instructions/version pins) and compact significant Experiment Result are versioned in Git; full Experiment Run, logs, captures and bulky generated outputs remain in external journal_of_experiments. ZIP is allowed for recipe, not full run archives. Record actual recipe revision/identity and run ID in compact result text; no additional mandatory JSON schema or CLI introduced. Local evidence locators still cover compact results and necessary reproducibility files, not authorization to commit full logs. Lost raw data does not change historical verdict; repeat run receives new ID. External review-package import semantics are approved in I6.2 Review Exchange (below).

Engineering facts (exact target, date, provenance, scope, command/method,
environment/profile, actual result and meaning, limitations, links) in
compact Markdown evidence record, can be main TODO/REVIEW or separate
report. No mandatory external file if result is self-contained.
R8 review provenance REVIEWER_GENERATED/SUPPLIED/IMPORTED; record actual
verification done by reviewer separately. An implementation-generated run
describes real producer, not falsely REVIEWER_GENERATED. The source run
record is shareable; provenance of how reviewer acquired/checked it is
specific to the review. No mandatory global evidence database.

For machine checks, optional designated section "## Evidence Locators"
in compact Markdown record, one JSON object with optional local and runs
arrays. Example (invented data):
```json
{
  "local": [{"path":"measurements.json","size":128,"sha256":"<64 lowercase hex digits>"}],
  "runs": [{"storage":"experiment_journal","run_id":"20261214T130000_CACHE","manifest":"run.json","artifacts":["logs/stress.log"]}]
}
```
local entry: path relative to containing record, within project root,
optional size (nonnegative int), optional sha256 (64 lowercase hex).
For explicit legacy absolute external file use absolute_path instead of path
(native absolute path), portability warning; no secret values.
run locator: storage (logical ID, ASCII letters/digits/underscore/hyphen),
run_id (single nonempty portable path component), manifest (relative file
path within run), optional artifacts (nonempty unique relative paths).
Alternative to storage: absolute_run_path (native absolute directory of
the run), portability warning. storage mapping resolves root/run_id;
absolute_run_path resolves run directly. No path traversal, absolute paths
in relative fields, symlink escape, drive/UNC substitution, or expansion of
environment variables/commands from record. Run and manifest paths portable
POSIX separators. Do not fetch URLs.
evidence.local.json at project root, ignored from Git in starter:
```json
{"storages":{"experiment_journal":"/mnt/experiments"}}
```
Paths native absolute, no secrets. No mandatory file unless needed for
availability; unknown storage is not a broken internal Markdown link.
Run manifest JSON minimal schema:
```json
{
  "run_id":"20261214T130000_CACHE",
  "artifacts":[{"path":"logs/stress.log","size":128,"sha256":"<64 lowercase hex digits>"}]
}
```
Each artifact path unique, nonnegative size and optional sha256; run_id
must match locator. Additional documented informational fields (target,
created, environment, method, scope, result, limitations) optional; compact
record still carries engineering facts. Require known artifact paths in
locator, if omitted check all declared manifest artifacts. No mandatory
manifest for purely in-repo text evidence or every temporary run.

Evidence discovery for explicit command: main record and gate evidence,
target snapshot_evidence, typed triage retraction/Addenda/reassessment evidence; Markdown
links to compact records in ## Evidence, ## Validation and finding
Evidence labels. Validation and discovery share the same finding field
boundaries (recognized label or end of finding). Nested subheadings and
other bold captions remain in the field. Resolve reference-link uses at their actual position,
independently of definition position; unused definitions do not add edges.
Preserve code labels and ignore literal code examples. Typed finding scope
includes shared record locators and top-level Evidence compact links (common
support for all findings), plus the selected finding Evidence; not Validation,
sibling findings or history. Ordinary compact links carry that selection
through intermediate records: a return to the owning REVIEW keeps the selected
finding, regardless of fragment. A different explicit typed finding starts its
own selection. An independent whole-record route still includes the whole
record. Finding-specific support belongs in its own Evidence. Reject symlink
components of managed compact evidence before resolving the path.
Follow referenced compact Markdown evidence records
and their ## Evidence/## Evidence Locators; visited set stops loops.
Do not recursively traverse arbitrary links from evidence (e.g. all source
or other TODO dependency graphs), all external storage, or unrelated
raw artifacts. For shared evidence explicitly link to it. Direct source/test
links can be verified as internal paths, not auto execute code.
Structure check validates locator JSON and internal references; external
raw availability/hash not checked, reports SKIPPED. evidence ID checks
mapping/run/manifest/selected files; --hash additionally streams size
and SHA-256 if declared, missing digest on requested artifact → SKIPPED
with nonzero exit (not verified); no hashing entire storage. Missing
configured file/mismatch → ERROR. Unavailable/unconfigured storage or
no access → SKIPPED with exit 2 for explicit requested check. No declared
artifacts: INFO no artifact integrity check applicable, no fabricated PASS.
Use exit 1 if actual integrity violation also present, otherwise exit 2
if requested check cannot finish. No mutation of evidence or prior results.
Local references remain relative to containing file when record is archived.

## 7. CLI surface and writes

Commands:
```text
python3 tools/docs.py [--root PATH] check
python3 tools/tasks.py [--root PATH] check|index|ready|blocked|graph
python3 tools/tasks.py [--root PATH] show TODO_042
python3 tools/tasks.py [--root PATH] search "cache"
python3 tools/tasks.py [--root PATH] new "Title" --description "Actual problem" [--slug NAME] [--reservation-owner OWNER]
python3 tools/tasks.py [--root PATH] evidence TODO_042 [--hash]
python3 tools/reviews.py [--root PATH] check|index|pending|triage
python3 tools/reviews.py [--root PATH] show REVIEW_014
python3 tools/reviews.py [--root PATH] search "cache"
python3 tools/reviews.py [--root PATH] history REVIEW_014
python3 tools/reviews.py [--root PATH] new "Title" --type CODE_REVIEW --reviewer "agent" --mode INDEPENDENT --repository "project" --commit FULL_SHA --checkout CLEAN --scope "Actual scope"
python3 tools/reviews.py [--root PATH] evidence REVIEW_014 [--hash]
```
Review new optional --branch, --snapshot-evidence (required DIRTY,
path resolving from future record, validated), --slug, --reservation-owner.
Explicit target arguments rather than invent SHA/author/scope or require
Git Python dependency. Optional base/related_todos may be entered directly
after creation; no command auto infers engineering facts.
TODO new DRAFT/OPEN/NOT_RUN with real Description; REVIEW new
IN_PROGRESS/NOT_ISSUED with real Scope and Governing Contracts to be
documented (new may take --contracts actual sources/description or require
manual completion before review proceeds). User authorized creation and
dedup before new; CLI not permission authority. new creates only record,
prints ID/path and reminder to regenerate inventory. If Review not activated,
explicit review new may create initial empty valid inventory as activation
or require explicit reviews.py index to initialize; chosen behavior:
reviews.py index creates missing inventory only when invoked deliberately,
if input valid, then generates actual rows (also permits empty activation).
new in inactive Review creates record and reports inventory needs index.
No auto repair of malformed markers. TODO inventory provided in starter;
missing inventory with records is ERROR in check, index only writes
existing well-formed file; deliberate migration creates skeleton first.
No silent mutation in check, show, search, ready, blocked, graph, history,
pending, triage, evidence. search case-insensitive literal text/ID/title/
tags/body including local linked details and archive, skip raw binaries.
show prints path + main record, no auto loading all details. graph/history
actual edges, not linearized invented sequence. ready/blocked suppress
unreliable readiness on invalid graph; blocked shows every applicable reason.
No automatic start/close/reopen/triage/fix/commit/push/CI operations.

Diagnostics: ERROR/WARNING/INFO/SKIPPED, path/line/record where possible.
Exit 0 no formal errors (not product acceptance), 1 integrity failure,
2 usage/config/environment or explicit unavailable requested check. For
combined diagnostics integrity errors take precedence over incomplete check.
Unknown ID explicit show/evidence is invalid request (2); existing reference
to missing ID is integrity error (1). CLI output ordinary text, no database.

Safe new: validate prospective path and all existing record/reservation
inputs; allocate; validate prospective main-record evidence structure
using shared discovery before exclusive mkdir/create (no consumed ID on
invalid supplied locators). External availability remains explicit. New review
opens a record, not a triage/history/addendum operation.
Recheck ID uniqueness including concurrent different-slug same-ID race;
local recheck is not distributed lock. Report detected conflict and exact
created paths, do not erase others. Failed partial creation explicitly
reported; remove own untouched temporary artifacts only if safe.
Index: snapshot source files and existing inventory bytes, validate
structural inputs, calculate new generated bytes, same-dir temporary file,
recheck source/existing content before atomic replace, do not write if
changed or invalid. No cross-file transaction or true CAS promise.
Check stale index independent from input integrity; index command must
be able to repair stale generated content without treating it as malformed
input. No implicit rewrite of other files. Preserve manual text and newline
style; deterministic numeric order, stable escaping, UTF-8 relative paths.

## 8. Inventory and documentation checks

TODO_INVENTORY: manual "## Agreed Next-Action Order", optional list entries
`- [TODO_001](todos/TODO_001_NAME/TODO.md) — action` or `- TODO_001 — action`.
Check existing IDs, duplicate order entries, terminal task as next action
WARNING, preserve order and prose. Generated markers exact one pair
BEGIN/END GENERATED TODO INVENTORY (HTML comments), rows ID (link to
actual main file), Title, Design, Execution, Verification, Scheduling.
Terminal scheduling dash. Includes archive. REVIEW_INVENTORY exact pair
BEGIN/END GENERATED REVIEW INVENTORY; ID, Title, Type, Mode, Status,
Verdict, Target (short SHA for display, UNKNOWN if missing), Findings,
Triage, Notes (derived Invalidated and Imported / incomplete, I3/I5).
No redundant fix status. Numeric order across active/archive; path indicates
archive. Escaping title pipe/backslash and percent-encoding link path
components; labels not interpreted as metadata. Index check compares
generated bytes, manual section not regenerated. Missing markers error,
no writing malformed file. Empty valid table allowed. For nonactivated
Review (no records/inventory/references) check INFO exit 0.
Architecture-only project without task activation may omit task records
and inventory; target starter itself includes valid empty TODO_INVENTORY.
If real domain records exist, inventory required. ID references missing
record ERROR even if subsystem otherwise absent.

docs.py extends existing checker: root entry documents, root inventories
when present, docs/**/*.md, TODO/REVIEW main+supplementary Markdown including
archive and local compact evidence. Do not parse raw source/binaries,
skip symlinks as managed sources, no external crawling. Preserve D1–D10
ADR/status/reachability checks for docs; Markdown paths plus supported
anchors. Supported: ordinary inline Markdown links, angle-bracket paths,
same-line reference links/definitions (actual uses and definitions separately);
require a complete definition line including any optional delimited title.
Validate unused definitions without adding navigation edges. Inline links
may have empty or code labels. Recognize a complete inline link before
interpreting backticks in its destination/title as prose code; literal code
examples remain opaque. Link and definition destinations/titles protect comment markers inside them.
Reference definitions and uses apply the same label parsing and key normalization.
Code and comments must not synthesize new status values or links when hidden.
Use angle brackets for spaces or nested
parentheses in paths. Ignore fenced/inline code examples; percent-decode
paths, relative link resolver; headings ATX lowercased, punctuation
stripped, whitespace→hyphen, duplicate suffix -1,-2, document supported
subset, don't promise GitHub-specific full renderer/HTML parsing.
Source fragment (e.g. line anchors) checks file existence only unless
supported Markdown heading. External URLs, GitHub commit links not fetched.
Unrecognized fragment syntax explicitly unsupported rather than claim
validated. Reachability of architecture docs from entry points remains;
managed record discovery independent of index and links. Formal path checks
for typed JSON refs by domain/common checker, avoid duplicate semantics.

tasks.py and reviews.py share ID lookup, graph helpers, evidence and
reciprocal reference validation. Both detect applicable cross-domain
errors. PROGRESS links checked by docs.py; task ID mentions in designated
Active Work/Next Action sections checked by tasks.py, not historical
mentions as live scheduling. No automatic plan selection.
Checker cannot establish semantic completeness or historical facts solely
from one checkout; independent human/agent review remains mandatory when
scope requires.

## 9. Implementation sequence and test exits

P0 technical spec saved. P1 starter policies/templates/navigation/migration
and validation docs; remove duplicate plans/progress only in new starter
after preserving unique content. P2 rename existing checker to docs.py,
preserve seven old regressions; shared parser/diagnostics/root/IDs/safe
writes. P3 tasks.py and tests, P4 reviews.py and integration tests,
P5 shared evidence checks (schema agreed here, can implement helpers
earlier when needed), P6 full integration + independent review of new
starter. Do not label partially implemented starter accepted release.

Required regression fixtures: valid minimal and full; legacy docs checks;
fenced headings/examples; JSON duplicate keys/NaN/type/date/unknown fields;
directory ID mismatch/main missing/duplicate in archive/different slugs;
retired/reservations; safe creation race and stale inventory repair;
preserved manual bytes/CRLF and escaped titles; dependency/supersession/
previous-review cycles; I1 historical CLOSED dependency; I2 closure before
review impossible; aggregate priority/N/A/empty gates; I3 invalidated
historical verdict; I4 many-to-many cancellation/replace; I5 incomplete
import; I6 optional activation; local/external evidence references,
path traversal and symlink; unavailable mapping, missing selected artifact,
hash mismatch/no digest; dirty snapshot; UTF-8/space paths; actual CLI
subprocess exit codes; synthetic migration preserving IDs/links/evidence.
Use unittest/temp directories; no mandatory CI. Test actual production
functions, not copied helper algorithms. Run tests on exact reconstructed
checkout, report commands/results/limitations; do not claim historical
7/7 as new run. Navigation/reuse pilot remains separate.

No product repo changes, CI/hardware, bootstrap or new permissions here.
Technical decisions above (paths, grammar, names, flags, null representation,
diagnostics) implement the approved principles. They are implementation
specification, not new independent policy. Any meaningful normative change
discovered during P1–P6 must be presented separately. Current starter/code
not changed by this document.

## 10. Review Exchange (I6.2, accepted 2026-12-14)

Canonical REVIEW.md and compact request facts in Git; complete outgoing
packages and original responses in external journal_of_reviews. Use the
existing evidence.local.json logical storage mapping, e.g. review_journal,
and Evidence Locators with a stable external package/record identity
(the existing run_id field is the external record key, not a claim that
the review is an experiment). A locator can reference its manifest.json
and selected request/response files; manifest run_id matches the external
record key. Original request/response package manifests preserve file
paths, sizes, digests and identity; archive digest or deterministic
manifest identifies the received package. Package ID/request ID and
local REVIEW-ID need not coincide. Preserve mapping and actual original
provenance in compact record; reuse imported_from for imported report
and its original source, original_id/date, limitations as applicable.
No new status axis or automatic import command required. Never infer
verified SHA from current HEAD or silently use incomplete historical
exceptions as new precise acceptance evidence.

Authorized project agent handles manual export/import using review policy:
safe staging/extraction, preserve original, match request/snapshot,
deduplicate repeated digest plus provenance, allocate/reuse ID only for
same pass, normalize report preserving author/claims, update index/check.
New review pass gets new REVIEW-ID; supplements/errors in completed report
use R9 addenda. Ordinary checker remains offline, does not scan incoming/
outgoing or auto-import; existing structure/availability/integrity levels
apply to external locators. Separate engineering verification, triage,
acceptance, implementation and publication. P1 templates REVIEW.md,
REVIEW_REQUEST.md, REVIEW_RESPONSE.md, REVIEW_PACKAGE_MANIFEST.json.
Test synthetic repeated import, distinct pass, incomplete provenance,
loss of external package with preserved record, reciprocal finding links,
and safe handling of malformed archive paths. These are future verification
scenarios, not implemented importer or test results.
