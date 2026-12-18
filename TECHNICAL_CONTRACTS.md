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
parentheses in paths. Ignore fenced, indented block and inline code examples; percent-decode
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

## 11. P7 Architecture Coverage — проект технического контракта

Дата: 2026-12-16. Baseline: `c3e741a355cb324e534dc635f3866c140a3faeea`
(`dev`, опубликованный ACOV-10). Статус: **Accepted** (2026-12-16, владелец: «хорошо, продолжаем» после представления технического контракта); реализация начинается с P7.1, не означает приёмку P7.
Основание: принятые [ACOV-01–10](ARCHITECTURE_COVERAGE_DESIGN.md),
действующие contracts §§1–10 и просмотр исходников starter/tools, templates,
PLAYBOOK, DOCUMENTATION и VALIDATION. Настоящий раздел конкретизирует
форматы; технические стыки согласованы вместе с контрактом; новые противоречия и изменения требуют отдельного согласования.
Новые правила не действуют в поставляемом starter до принятия и реализации.
Python 3.9+, stdlib, offline, три существующих CLI, отсутствие автоматической
приёмки, разрешений, CI и записи при read-only сохраняются.

### 11.1. Стыки и границы доказуемости

| Стык | Предлагаемое разрешение |
| --- | --- |
| C1: прежние корни графа скрывают разрыв L0 | Отдельный граф достижимости только из AGENTS; прежние entrypoints сохранить для общей навигации |
| C2: L2/L3 логические, прежняя схема статусов на весь файл | Адресуемый L2-раздел; область проверки полей — конкретное представление, не весь файл |
| C3: TODO verification уже агрегирует gates | Architecture Coverage — отдельная оценка DoD в Metadata; не подменять verification и не менять его агрегат |
| C4: исторический CLOSED не должен стать ложным PASS | Явное историческое основание от baseline миграции, не исключение по дате или по произвольному флагу |
| C5: ARCHITECTURE_REVIEW уже существует | WF-21 использует этот type и профиль Audit Coverage, не новый type/реестр |
| C6: недоступность отличается от отсутствия | Ошибка подтверждённого нарушения — 1, неполнота обязательной проверки — 2; не каскадировать ложные ERROR из недоступных данных |
| C7: полное удаление регистрации | Не обещать обнаружение checker; независимый список из реализации в WF-21 |
| C8: удалённые/заменённые механизмы | Сохранить стабильные ID и исторические ссылки в той же SYSTEM_MAP, отделить от действующего покрытия |
| C9: старые тесты строят минимальные fixtures старой схемы | Перенести baseline fixtures на новую схему с сохранением прежних assertions; отдельно проверить миграцию старой формы |
| C10: OP-01–10 в VALIDATION и новые E01–12 | OP остаются картой фактической эксплуатации; E — обязательные отдельные поведенческие испытания ACOV-10, без искусственной продуктовой работы |

Ни checker, ни метаданные сами по себе не доказывают фактическое исполнение
workflow, полноту перечня mechanisms, достоверность Scope, корректность
содержания контракта, действительность согласия владельца или chronology
переходов. Проверять diff/base и конкретные evidence в инженерном процессе.
Не вводить механизм автоматического понижения diagnostics или force closure.

### 11.2. Markdown grammar: L1 и L2–L4

Переиспользовать `Markdown` и `local_link` из markdown_support.py, не общий
Markdown renderer и не второй независимый parser ссылок. Структурные таблицы:
видимые строки вне code fences/HTML comments, точные заголовки (case-sensitive),
одна строка на запись, leading/trailing `|`, separator с `---` и опциональными
`:`; split только по неэкранированному `|`. В машинных ячейках не разрешать
многострочность, HTML, внутренние необработанные pipes, произвольную разметку
для enum/ID. Free text допускает обычное Markdown описание, не пустое и не
placeholder. Для typed references — одна обычная локальная Markdown-ссылка
на ячейку (inline или поддерживаемая reference-use), не definition в отрыве
от применения; multiple targets = несколько rows. Примеры в fences не записи.
Пути относительные, percent encoding/anchor в пределах существующего subset;
строгий root containment, без symlink для обязательных managed routes и
artifacts. Для typed file reference — regular file, не directory/README
fallback; для обязательной навигации — адресуемый Markdown file. Не считать
external URL эквивалентом локального обязательного контракта.

**SYSTEM_MAP.md**: один раздел `## Mechanisms`, ровно одна таблица:

```markdown
| ID | Mechanism / aliases | Owner / boundary | Implementation | L2 |
| --- | --- | --- | --- | --- |
| resource-budget | ResourceBudget, memory budget | Core / memory accounting | Implemented | [Overview](systems/RESOURCE_BUDGET.md#l2-resource-budget) |
| scheduler | TaskScheduler | Core / task scheduling | Planned | [Overview](specifications/SCHEDULER.md#l2-scheduler) |
```

Пустой starter: только header+separator, без фиктивной строки. ID ASCII
lowercase `^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$`, case-sensitive, без alias IDs;
unique независимо от реализации/названия/пути, сохранять при рефакторинге.
Implementation — `Planned`, `Partial`, `Implemented` (существующий enum).
Mechanism/aliases и Owner/boundary — непустой текст. L2 — точная ссылка на
соответствующее видимое heading `## L2 <id>`; anchor `#l2-<id>` (однозначное
heading, не случайный suffix из-за collision). Идентификатор в заголовке
является машинным полем Mechanism ID, отдельно повторять его не требуется.
Каждый активный L2-раздел обнаруживается в просканированных docs и имеет
ровно одну строку L1; несовпадающий ID, duplicate heading, orphan L2, два
ID на один L2-target — ERROR. Один файл может содержать несколько L2-разделов.

Опциональный `## Retired mechanisms` в том же SYSTEM_MAP: таблица `ID | Reason |
Historical record | Replacement`. ID не выдавать повторно; reason непустой,
historical record — существующий локальный исторический документ/раздел с
прежним scope и основанием удаления/замены, replacement — существующий иной
ID (active или retired, без cycle) либо `N/A: <reason>`; один successor в
таблице, сложное разделение механизма пояснить в historical record и ссылками.
Не требовать действующего Source/Test для удалённого механизма; исторические
сведения сохраняются, прежние ID разрешаются в исторических TODO. Это не
новый Implementation status и не второй реестр. Для Deprecated/Superseded,
но ещё существующего в коде механизма сохраняется действующая строка с его
реальным scope. Решение о снятии регистрации проверяется по diff и фактам,
не по одному заявленному статусу. Retired ID не разрешён как новый механизм.

**L2**: одинаковая схема для отдельной карточки и совмещённого документа.
Каждый `## L2 <id>` заканчивается перед следующим heading уровня <=2.
Первые поля — ровно по одной видимой строке в блоке до его первого `###`:
`- Design: Draft|Accepted|Superseded|Deprecated`, `- Implementation:
Planned|Partial|Implemented`, `- Verification: Not tested|Partial|Failed|Verified`,
`- Scope: <nonempty single line>`. Заголовок H1 — читаемое название документа,
имя/aliases задаёт L1; L2 может дополнительно пояснить их. Обязательные
подразделы уровня 3, каждый ровно один и с непустым содержанием:
`Purpose and capabilities`, `Owner and boundaries`, `Interfaces`,
`Reuse / extension points`, `Architecture references`. В Partial также
`Implementation scope` (реально выполненное и оставшееся). В Scope и
содержании явно фиксировать применимость, отсутствие чего-либо и ограничения.
Формально совпадают Implementation в L1/L2 для одного ID; содержательную
эквивалентность описания owner, Scope, статусов и контрактов оценивает агент.

```markdown
# ResourceBudget

## L2 resource-budget

- Design: Accepted
- Implementation: Implemented
- Verification: Partial
- Scope: Core memory reservation API

### Purpose and capabilities
Reservation and accounting for the declared memory scope.

### Owner and boundaries
Core budget owns the counters; clients do not mutate them directly.

### Interfaces
Reservation API; see normative contract.

### Reuse / extension points
Reuse the reservation interface for clients sharing this budget.

### Architecture references

| Role | Reference |
| --- | --- |
| Specification | [Budget contract](../contracts/RESOURCE_BUDGET.md) |
| Source | [Implementation](../../../src/resource_budget.cpp) |
| Tests | [Unit tests](../../../tests/test_resource_budget.cpp) |
| Evidence | [Compact result](../../evidence/BUDGET.md) |
| ADR | N/A: no applicable separate architectural decision |
```

Иллюстративные пути, не реальные records. Обязательные роли — `Specification`,
`Source`, `Tests`, `Evidence`, `ADR`; для каждой одна или несколько строк,
если несколько ссылок — только ссылки одной роли без sentinel. `N/A: <reason>`
означает неприменимость; `None: <reason>` означает фактическое отсутствие
результата/артефакта, не утверждение неприменимости. Причина непустая,
никаких `—`, `TBD`, пустых ячеек/фиктивных ссылок. Повтор одного resolved
(path, anchor, role) — ERROR. Дополнительные обычные ссылки на Requirements,
форматы и детали допускаются в тексте, не дублировать нормативы.

| Role | Planned | Partial | Implemented |
| --- | --- | --- | --- |
| Specification | >=1 local Markdown contract | >=1 | >=1 |
| Source | None до реализации (или N/A для неприменимого артефакта, но не скрывать существующий код) | >=1 конкретный существующий artifact | >=1 конкретный существующий artifact |
| Tests | ссылки, None или обоснованный N/A | ссылки либо явный None/N/A | ссылки либо явный None/N/A |
| Evidence | ссылки либо None при Not tested | ссылки при Partial/Failed/Verified; иначе None допустим | то же |
| ADR | ссылки на применимые ADR либо N/A | то же | то же |

Specification — действующий/проектируемый нормативный документ, не index;
для L2/L3 в одном файле ссылка на отдельное адресуемое L3 heading вне L2
(например `## L3 contract`), не self-link на тот же обзор. Shared L3 допустим.
L3/ADR — реальные Markdown-файлы в docs, ADR — canonical docs/adr record.
Source/Tests — конкретные local regular files; имена/расширения языка не
фиксировать, каталог или произвольный README не доказывает покрытие.
Evidence — compact local Markdown, конкретный result/section с target,
scope, результатом и limits по EVIDENCE_POLICY; raw artifacts не читать
обычным check. `Planned` требует `Not tested` для ещё не реализованного scope.
`Verified` требует Evidence link и Tests link либо обоснованный N/A с
применимым альтернативным методом проверки. `Tests: None` при Partial/
Implemented и не Verified — WARNING: пробел явно отражён, не доказательство
приёмки; если тесты обязательны по scope, gate блокируется семантически.
Не объявлять `Implemented` с Source N/A/None, `Verified` с Evidence N/A/None
или `Verified` с Tests None. False N/A в формально допустимом месте — finding
агента. Недоступный обязательный target — incomplete, не None. Прямые
L1→L3/L4 ссылки допустимы дополнительно; не обязательный второй список.

Существующий document-level Design/Implementation/Verification у standalone
L3 (specifications/contracts) сохраняется. L2-поля проверяются по разделу,
не считаются повтором глобального metadata. Для одного совмещённого L2/L3
одного scope допустимо использовать один набор статусов из L2; при нескольких
L2 и самостоятельном L3 иного scope обязательны отдельные document-level
статусы L3 вне L2. В файле L2-only отдельные глобальные статусы не нужны.
Новые карточки и combined views — формальные L2 headings; старую форму
карточек преобразовать при миграции, не считать старые произвольные headings
незаметно допустимыми в новом контракте. Имеющиеся L3-only specs не обязаны
получать фиктивный L2, если L2 уже в другом документе.

### 11.3. Normative routes и PLAYBOOK

Версионируемый универсальный минимум — константы в общем read-only модуле
`architecture_support.py` (внутренний модуль, не CLI). Версия контракта P7/1
связана с версией поставляемого инструмента; не разрешать project flags
отключать минимум. Список для проверки независимо от Markdown индексов:

- L0/root: AGENTS.md, PROGRESS.md, ROADMAP.md, TODO_INVENTORY.md.
- docs: README.md, ARCHITECTURE.md, REQUIREMENTS.md, GLOSSARY.md;
  architecture/SYSTEM_MAP.md, architecture/systems/README.md,
  architecture/specifications/README.md, architecture/contracts/README.md,
  adr/README.md, requirements/README.md, formats/README.md, references/README.md.
- docs/development: README.md, DOCUMENTATION.md, WORKFLOW.md, PLAYBOOK.md,
  TOOLING.md, TODO_MANAGEMENT_POLICY.md, REVIEWER.md, REVIEW_MANAGEMENT_POLICY.md,
  EVIDENCE_POLICY.md, BUILD.md, TESTING.md, PERFORMANCE.md. Последние три
  задают применимые проектные правила; пустой starter допускает явное
  "не настроено/не применимо" с маршрутом согласования, не удаление файла.
- REVIEW_INVENTORY.md — только если подсистема активирована согласно
  действующему contract; templates/ не обязателен в downstream. Нет новых
  обязательных CI или GDI документов для проектов, которые их не используют.

L0 должен иметь действительные прямые link uses к PROGRESS, PLAYBOOK (к
таблице выбора или документу), DOCUMENTATION, WORKFLOW, SYSTEM_MAP,
TODO_INVENTORY, TODO policy, REVIEWER, Review policy, TOOLING, EVIDENCE_POLICY,
docs/README.md, ROADMAP. Прочие обязательные targets достижимы через явно
связанные индексы. L0 императивно требует применимые WF и документы перед
работой, ACOV-03/05 и HALT затронутой операции при конфликте/недоступности;
наличие/смысл текста проверяется WF-21 и behavioral tests, не поиском ключевых
слов. Не требовать прямых ссылок на каждый документ из L0.

`docs/README.md` — ссылки на индексы и основные представления; development
README — прямые ссылки на все обязательные development документы; SYSTEM_MAP
— ссылки на 3 architecture indexes; индексы systems/specifications/contracts
— покрывают конкретные L2/L3 файлы в соответствующем каталоге (одна ссылка
на файл/соответствующее представление, combined не дублировать), ADR index
— существующие canonical ADR. Обязательные представления вне этих каталогов
должны быть адресуемы из SYSTEM_MAP/L2, не навязывать физическое расположение
уровня. Доступность из отдельной точки входа не заменяет L0.

Project-specific additions: в AGENTS `## Project normative routes` с
таблицей `Scope | Required document` (в пустом starter только header/separator).
Scope — текст условия применимости, target — локальная Markdown link.
Каждая объявленная запись требует существования и подтверждённого маршрута,
не выполнять все процедуры при каждой задаче. Проектные нормативы в AGENTS
самом дополнительных строк не требуют. Нельзя машинно доказать полноту этой
декларации после удаления всех её строк; WF-21 сравнивает с actual project
stack/workflows и baseline. Не создавать второй реестр/config.

PLAYBOOK: сохранить единый файл и таблицу в `## Выбор сценария`, header
`Запрос / ситуация | Сценарий`, ровно одна строка на каждый WF-ID, link use
с label равным ID и точным anchor одноимённого `## WF-NN <Title>` в том же
файле. Minimum WF-01..WF-21, не удалять или перенумеровывать; project extensions
WF-22+ допускаются при той же схеме. Обязательные heading level 3 в каждом WF:
`Trigger`, `Required reading`, `Preconditions`, `Permissions`, `Procedure`,
`Checkpoints`, `Result`, `Exceptions`. Непустые видимые sections; `Exceptions`
может содержать явную неприменимость. `Required reading` содержит реальные
локальные link uses; общий вход/checkpoint из PLAYBOOK может переиспользоваться
прямой ссылкой, не повторять нормы; применимые источники должны быть адресно
указаны для данного WF. Универсальный required-reading минимум ниже (пути
сокращены; PROGRESS/AGENTS через общий вход; таблица хранится в checker
как ID→required targets; конкретные project links дополняют её):

| WF | Minimum links from its Required reading |
| --- | --- |
| 01 | DOCUMENTATION, docs/README, ROADMAP, SYSTEM_MAP |
| 02 | WORKFLOW, TODO policy, Review policy, EVIDENCE_POLICY |
| 03 | SYSTEM_MAP, DOCUMENTATION, WORKFLOW |
| 04 | SYSTEM_MAP, DOCUMENTATION, WORKFLOW, TODO policy |
| 05 | TODO policy, SYSTEM_MAP, DOCUMENTATION |
| 06 | TODO policy, WORKFLOW, DOCUMENTATION |
| 07 | TODO policy, WORKFLOW, SYSTEM_MAP, DOCUMENTATION |
| 08 | TODO policy, WORKFLOW, EVIDENCE_POLICY, DOCUMENTATION, TESTING |
| 09 | EVIDENCE_POLICY, TOOLING, TESTING |
| 10 | REVIEWER, Review policy, EVIDENCE_POLICY, DOCUMENTATION |
| 11 | REVIEWER, Review policy, EVIDENCE_POLICY |
| 12 | Review policy, REVIEWER, EVIDENCE_POLICY |
| 13 | Review policy, EVIDENCE_POLICY |
| 14 | Review policy, TODO policy |
| 15 | REVIEWER, Review policy |
| 16 | TODO policy, WORKFLOW |
| 17 | TODO policy, Review policy |
| 18 | AGENTS, TODO policy, Review policy |
| 19 | WORKFLOW, TOOLING, PROGRESS |
| 20 | EVIDENCE_POLICY, TOOLING |
| 21 | DOCUMENTATION, WORKFLOW, REVIEWER, Review policy, SYSTEM_MAP, EVIDENCE_POLICY |

Открывать только применимые документы/разделы при альтернативных операциях
(WF-17 TODO vs REVIEW, WF-02 actual record, WF-08 project-specific test method);
наличие маршрута в таблице не означает обязательное чтение всего файла на
каждом шаге. Семантическую применимость условий проверяет агент. Ссылки в
примере кода или definition без use не засчитывать. Проверять, что ссылка
выбрана в соответствующем разделе, не где-либо в PLAYBOOK. Direct graph
AGENTS → valid Markdown file links, а workflow index дополнительно проверяет
конкретный anchor. Файловая reachability не доказывает, что выбранная секция
будет прочитана; проверка таблицы выбора/Required reading дополняет граф.

### 11.4. TODO Metadata — оценка архитектурного покрытия и ADR

Не добавлять execution/design/verification statuses. Не менять существующий
aggregate(validation_gates): технические gates сохраняют свою семантику.
Architecture Coverage проверяется отдельно как обязательная часть closure.
`tasks.py new` создаёт `architecture_coverage` с `impact: UNASSESSED`,
`mechanisms: []`, `result: NOT_RUN`; для новой схемы поле обязательно у всех
TODO. Остальные поля по мере работы, не заполнять фиктивно. Пример:

```json
{
  "architecture_coverage": {
    "impact": "CHANGE",
    "mechanisms": [
      {"id": "scheduler", "action": "NEW"},
      {"id": "resource-budget", "action": "REUSE"}
    ],
    "result": "PASS",
    "assessment": "#architecture-coverage"
  },
  "related_adrs": [
    {"id": "ADR-013", "relation": "IMPLEMENTS", "scope": "Scheduling API"},
    {"id": "ADR-007", "relation": "AFFECTED_BY", "scope": "Memory ownership"}
  ],
  "origin_adrs": ["ADR-013"]
}
```

`impact`: UNASSESSED/NONE/CHANGE; `mechanisms`: array of unique IDs, each
{id,action}; action NEW/EXTEND/REUSE/AFFECTED/REMOVE/REPLACE. NONE допускает
пустой список или REUSE/AFFECTED, не NEW/EXTEND/REMOVE/REPLACE; UNASSESSED
допускается при NOT_RUN/PARTIAL/FAIL/INCONCLUSIVE, не PASS. CHANGE может
относиться к проектным нормативам/навигации без самостоятельного механизма,
тогда пустой список и конкретное обоснование scope в assessment. `result`:
NOT_RUN/PARTIAL/PASS/FAIL/INCONCLUSIVE; это не новый lifecycle и не агрегат
CI. Никакого NOT_APPLICABLE для всей оценки, даже если impact NONE. На этапе
ACCEPTED design до начала реализации impact определён и mechanisms/links
актуальны; `IN_PROGRESS` при DRAFT design допустим как раньше. Формально
при ACCEPTED+IN_PROGRESS/PARTIAL/IMPLEMENTED/CLOSED требовать impact !=
UNASSESSED и непустую assessment; исходное согласование и chronology —
проверка по baseline/diff. Результат отличный от NOT_RUN также требует
assessment. Source, owner, L3 до реализации — проверяются по указанным ID,
не требовать PASS до реализации.

`assessment` — путь от TODO.md к local compact Markdown (можно собственный
`#architecture-coverage`), обязательно адресуемый heading `Architecture
Coverage` в TODO или linked detail. Один раздел содержит target/full SHA или
reconstructible dirty identity, actual assessed scope, затронутые механизмы,
архитектурное влияние, L1–L4 applicability, актуализированные документы или
причину отсутствия изменений, результаты и evidence/limits. Для NONE —
явное обоснование отсутствия влияния; для CHANGE и пустого списка — конкретный
нормативный scope. Формально проверять наличие substantive visible content
(не пустое поле/placeholder), local reference и обязательные metadata; не
выводить правдивость из текста. Задекларированные evidence links подчинены
EVIDENCE_POLICY; ссылки на compact evidence в оценке размещать в дочернем
подразделе Evidence (или обычном Evidence разделе detail), не считать
все архитектурные ссылки доказательствами. Подключить assessment к существующему EvidenceCatalog как
typed compact link (не verdict dependency). Если обязательный независимый
review является основанием технического gate, сохранить прямой existing
validation_gate→REVIEW с проверкой verdict/independence по прежним нормам.

CLOSED нового/актуально переоткрытого TODO требует result PASS и определённый
impact, существующие ACCEPTED+verification PASS и все прочие условия DoD
сохраняются. PASS оценку устанавливает уполномоченный агент на основании
фактов, не `docs.py`, не `tasks.py index`. `tasks.py` валидирует snapshot,
не сам закрывает задачу. Все referenced mechanisms должны существовать
в active или retired map; при active work retired допустим для явного
REMOVE/REPLACE или impact analysis (AFFECTED), не как новый действующий
механизм; при terminal исторической записи не переписывать ID. Проверка
текущего map не объявляет историческое evidence ложным из-за изменения HEAD.

**История / migration**: для исторических CLOSED, у которых оценки по новой
норме не было, миграция добавляет `architecture_coverage` с UNASSESSED,
mechanisms [], NOT_RUN и `legacy: {baseline_commit, reason}`. `baseline_commit`
— full SHA реального согласованного снимка до внедрения, reason — почему
новой оценки не существовало; не подменять им original accepted revision.
Legacy допустим только при CLOSED, UNASSESSED, NOT_RUN, пустом mechanisms и
отсутствии assessment; WARNING/INFO, не PASS, без изменения старых gates,
result и acceptance. При reopen удалить legacy и применять актуальный
контракт. Не использовать created/updated date как разрешение, не допускать
legacy в новом TODO. Проверка допустимости именно исторического происхождения
обязательна по migration baseline/diff, checker одного checkout может лишь
валидировать форму и сигнализировать legacy. Исторические CANCELLED/
SUPERSEDED и не закрытые TODO — обычное начальное NOT_RUN без фиктивной
приёмки; активные ACCEPTED implementation states при миграции требуют
реальной оценки impact/scope до продолжения, не ставить PASS. Если данных
не хватает — зафиксировать blocker и согласовать миграцию. Никакой общей
отключаемой проверки `legacy_mode` или cut-off date. Сохранять историю в Git
и согласованной migration map; не создавать отдельный реестр исключений.

ADR: `related_adrs` optional array объектов {id, relation, scope}; ID
канонический `ADR-` + positive int min-width 3 (`ADR-001`, `ADR-1000`),
resolve by canonical docs/adr path (дубликаты numeric ID — ERROR),
relation — IMPLEMENTS/AFFECTED_BY/PROPOSES_CHANGE/VERIFIES; scope непустой
single-line text. Unique (id,relation); несколько частей одного отношения
указать в scope одной записи. Для одного ID допускаются разные relations.
`origin_adrs` optional array уникальных ADR IDs с достоверным происхождением;
не требует обязательного relation только из-за происхождения; не дублирует
origin_findings. Не выдумывать relations для исторических records; при
наличии applicable ADR у новой задачи отношение обязательно семантически.
В active execution IMPLEMENTS/VERIFIES должны опираться на действующее
согласованное решение; Draft допустим для проектирования/PROPOSES_CHANGE.
Superseded/Deprecated в active record — WARNING с impact review; при
неактуальном действующем контракте closure/implementation блокируется
вручную, не подменять historical link. Historical CLOSED с Superseded ADR —
корректный случай, не предупреждать только из-за статуса решения. Существование,
форма и уникальность — ERROR, невозможность прочитать необходимый каталог —
SKIPPED incomplete. Не считать Draft или Accepted ADR реализацией.

`python3 tools/tasks.py [--root PATH] related-adr ADR-NNN` — read-only,
validate canonical ID и доступность snapshot, print ADR status, затем строки
TODO-ID, execution, relation, scope, active/archive, путь; origin-only
обозначить ORIGIN, при отсутствии связей известного ADR — INFO/0. Unknown
ADR — ERROR/1, unavailable required scan — SKIPPED/2. Детерминированный
порядок numeric TODO ID, затем relation; исключённые несвязанные records не
выводить. `show`/inventory существующие форматы сохраняются. Общий ADR resolver
для docs.py и tasks.py, не новый CLI. Не изменять отношения при запросе.

### 11.5. WF-21 и REVIEW

Использовать существующий `type: ARCHITECTURE_REVIEW`; новый optional
Metadata `audit_profile: ARCHITECTURE_COVERAGE` и `audit_scope: DELTA|SUBSYSTEM|FULL`
(требуются вместе, только для ARCHITECTURE_REVIEW). Существующие обычные
ARCHITECTURE_REVIEW, старые IAR и импортированные записи не получают фиктивный
profile. Для WF-21 profile обязателен по процедуре. CLI `reviews.py new` получает
optional `--audit-scope DELTA|SUBSYSTEM|FULL` (только --type ARCHITECTURE_REVIEW),
устанавливает profile и создаёт существующий `## Audit Coverage` с обязательными
rows NOT_CHECKED. Не менять default старых типов. Read-only/chat-only WF-21
возвращает аналогичную структуру в отчёте без создания REVIEW-ID. Delta DoD
может фиксироваться в TODO без отдельного REVIEW, как ACOV-05.

Обязательные Direction IDs в существующей 4-column таблице `Direction | Method /
scope | Status | Evidence / limitations` для profile ARCHITECTURE_COVERAGE:
`DOC_TO_CODE`, `CODE_TO_DOC`, `L1_L4`, `CONTRACT_SEMANTICS`, `STATUS_EVIDENCE`,
`NORMATIVE_ROUTES`, `ADR_TODO`, `CHECKS`. Ровно по строке каждого ID, новые
project directions допустимы; непустой method/scope и evidence/limits,
старый enum COMPLETE/PARTIAL/NOT_CHECKED/OUT_OF_SCOPE/NOT_APPLICABLE. COMPLETE
значит направление проверено, не отсутствие findings; RED возможен при
частичной проверке и установленном blocker. COMPLETE REVIEW + GREEN не
допускается при PARTIAL/NOT_CHECKED applicable rows. FULL не допускает
OUT_OF_SCOPE для обязательных направлений; NOT_APPLICABLE только с явно
указанной причиной, не при отсутствии доступа. Для DELTA/SUBSYSTEM обосновать
исключения; не исключать одно из двух направлений для заявленного scope
архитектурной ревизии. Не превращать checker в вычислитель verdict; verdict,
severity, confidence, acceptance-blocking judgment и evidence остаются
по Review policy. INCONCLUSIVE/RED могут содержать неполноту; не выдавать
скрытую незавершённость за GREEN. Profile для legacy не обязателен.

В body `## Mechanism inventory` для завершённого WF-21 — компактные две
независимо полученные выборки, сравнение, scope/метод/ограничения и findings
(допустимы ссылки на details). Не дублировать SYSTEM_MAP. Для направления
CODE_TO_DOC исследовать production paths, APIs, owners, state/resources,
dependencies и call sites, а не только названия файлов. Проверять отсутствующие
записи, подчинённые элементы, общие L3, реальное поведение и tests/evidence.
Применять существующие правила SELF_REVIEW/INDEPENDENT; review не разрешает
fix, triage, publication, CI. WF-11 при необходимости включает эту методику
в свой scope, не обязан создавать второй REVIEW. WF-15 сохраняет previous IDs
и исторические verdicts. Отдельный mode/vendor не является доказательством
независимости; автор работы не принимает её как independent.

### 11.6. Инструменты и алгоритмы проверки

Предлагаемый внутренний `starter/tools/architecture_support.py` — общие
constants, parser for selected tables/L2 sections, local managed reference
resolution, ID/ADR catalog и результаты scan (path+line+status, not global
mutable state). Переиспользовать `Markdown`, `Diagnostics`, common strict
validators. Без circular imports: architecture_support → common/markdown_support;
docs.py и task_architecture → architecture_support; task_model → task_architecture;
review_model — существующие
validators. Не добавлять API/server/configuration subsystem. `TaskStore`
читает map/ADR/assessment через snapshot adapter `read` и учитывает каталог
в `recheck()` до записей, чтобы новый record/index не использовал stale data;
использовать существующие managed path/prospective overlay/atomic writes.
Discovery read-only, не создавать файлы/bytecode/locks при check/related-adr.
Не вводить automatic registry generation. Data scan bounded actual project
root; no symlink escapes, explicit diagnostics for unreadable targets.

`docs.py inspect`: (1) discover/parse once, capture availability per target;
(2) existing link/metadata checks (scope-aware), distinguish actual link uses
from declarations; (3) universal required paths, project route table;
(4) L0 reachable graph by valid confirmed local Markdown edges from AGENTS
alone, not previous entrypoints; (5) verify index entries and each WF section
and required links; (6) inventory active/retired L1, all declared L2 views,
match IDs/anchors/status, resolve typed references and applicability; (7) emit
existing and P7 diagnostics with paths/lines and scope. Preserve prior checks
for ordinary docs/ADR, including normal multi-entry graph if needed for old
orphan invariant; P7 additionally requires L0 routes. Don't follow external
URLs. Unused definitions are checked for integrity but not edges. If path
unreadable, no claim of missing field/anchor; classify dependent checks as
SKIPPED incomplete where result unknown. For reachability, if unreadable
reachable node could supply missing edge, mark unknown, not proven absent;
mandatory direct L0 link absent from readable AGENTS is definite ERROR.
Unsupported required anchor = SKIPPED incomplete; known absent supported
anchor = ERROR. Invalid UTF-8 = ERROR. Preserve other independent findings.

`tasks.py`/`TaskStore`: validate new schema (metadata and scoped assessment),
resolve mechanisms and ADRs with the same catalogs as docs.py, validate local
compact assessment and typed evidence links, then existing graphs/evidence
and inventory. `new` initializes NOT_RUN, does not mark design accepted.
Existing read/write preflight and safe writes, shared TaskStore used by both
CLIs; avoid unrelated global docs validation blocking record read more than
necessary. Relevant map/ADR scan only for records/commands that need it;
missing fields/new mandatory data reported regardless of catalog availability.
Do not require full docs.py PASS from within tasks.py, no recursive CLI calls.
If a mandatory map/canonical catalog is unreadable, incomplete; missing file
when required — definite error. New `related-adr` validates known ADR even
if no TODO records. Maintain active/archive discovery, inventory ordering and
old CLI interface. `reviews.py` validates existing + conditional profile
schema; new creates draft rows only when audit scope supplied; shared catalog
checks remain consistent. No automatic task/review closure or triage.

Diagnostics extend existing levels and exits, not replace them. Proposed stable
P7 codes included in ordinary message body `ERROR: ACOV-L2-MISSING path:line:
...`; same for WARNING/SKIPPED/INFO, code stable for tests, not external API
for non-P7 legacy diagnostics. Deterministic sort by existing scan order
and code/target where needed, do not stop after first independent error.

| Code | Trigger | Level |
| --- | --- | --- |
| ACOV-MAP-SCHEMA | map table/row/ID/enum invalid | ERROR |
| ACOV-ID-DUP | duplicate active/retired ID or L2 declaration | ERROR |
| ACOV-L2-MISSING | required L2 link absent/unresolvable or not matching declaration | ERROR |
| ACOV-L2-ORPHAN | declared active L2 without map row | ERROR |
| ACOV-L2-SCHEMA | missing/invalid required L2 field/section/table | ERROR |
| ACOV-STATUS | L1/L2 conflict or forbidden status combination | ERROR |
| ACOV-REF | required role/reference missing/invalid, forbidden None/N/A | ERROR |
| ACOV-TEST-GAP | existing code, no declared tests and not Verified | WARNING |
| ACOV-RETIRED | invalid retirement reference/replacement cycle or ID reuse in active map | ERROR |
| ACOV-NORM-MISSING | mandatory local normative file absent | ERROR |
| ACOV-L0-ROUTE | mandatory direct L0 route absent or proven unreachable from L0 | ERROR |
| ACOV-INDEX | required index target/route missing | ERROR |
| ACOV-WF-MISSING | mandatory WF section or selection row missing | ERROR |
| ACOV-WF-DUP | duplicate WF ID/selection row | ERROR |
| ACOV-WF-SCHEMA | invalid required section/table/anchor/reading links | ERROR |
| ACOV-UNAVAILABLE | required check cannot complete (IO/unsupported anchor) | SKIPPED, incomplete |
| ACOV-TODO-SCHEMA | missing/invalid assessment metadata/target | ERROR |
| ACOV-TODO-CLOSURE | CLOSED without eligible PASS | ERROR |
| ACOV-TODO-LEGACY | declared eligible legacy shape; impact review | WARNING |
| ACOV-TODO-MECHANISM | unknown/ineligible mechanism ID | ERROR |
| ACOV-ADR-REF | missing/noncanonical/ambiguous ADR target | ERROR |
| ACOV-ADR-REL | invalid/duplicate relation or missing scope | ERROR |
| ACOV-ADR-IMPACT | active relation to superseded/deprecated ADR | WARNING |
| ACOV-REVIEW-PROFILE | invalid/missing conditional WF-21 report structure/coverage | ERROR |

Legacy existing diagnostic may additionally fire (e.g. broken local link),
but negative test must assert the intended specific new diagnostic and target.
Preserve exit 0/1/2 including priority 1 over 2. Scope-limited engineering
work may continue only as authorized under ACOV-08; no universal suppression.
Do not infer semantic architecture PASS from return code.

### 11.7. Migration and compatibility

Migration order: fix upstream and validate before downstream. Stage all
changes to normative docs, template schema and checker together at coherent
checkpoint; internal intermediate edits need not pass new tests until entire
slice is ready, do not publish incompatible tool/policy mixtures as accepted.
Keep old P0–P6 regression invariants; upgrade their fixture builder to
new schema/valid empty starter, test both fresh and migrated projects, preserve
old fixture snapshots for explicit migration trials. No automatic dual-mode
permanent acceptance of old format; new contract applies after migration.

IQScope: get exact published baseline through GDI, preserve work/branch and
read-only before mutation; inventory actual L1/2/3, source/test paths,
active/archive TODO, ADRs, reviews/evidence and project-specific policies;
compare upstream vs downstream before updating. Confirm ID allocations,
map conversion, old statuses/scope, typed links, normative routes, actual
existing mechanisms (WF-21), historical metadata treatment, no fabricated
results. Use existing MIGRATION_MAP, not a new migration service. Record
baseline SHA, file mapping, semantic diffs, migration of legacy CLOSED only
from baseline, unresolved ambiguities/permissions. Preserve all old AC, gate
results, historical identities, evidence/journal locators and user changes;
no product edits or CI without separate authority. Independent review of
migration delta, no automatic closure. For IQScope local README change and
other-agent changes, inspect actual checkout/base and reconcile explicitly
before publication; do not overwrite or assume prior changes survived.
Universal defects back to upstream As Needed, transfer verified fix.

### 11.8. Implementation slices and affected files

Technical baseline Accepted; staged implementation starts with P7.1 per owner continuation. No CI, independent agent trials or IQScope product work authorized by this decision.
Each slice has explicit acceptance controls and reproducible local tests,
commit/GDI checkpoint under repo rules; no new branch/CI.

| Slice | Main changes | Gate before advancing |
| --- | --- | --- |
| P7.1 | L1/L2/L3/L4 grammar, DOCUMENTATION, SYSTEM_MAP, SYSTEM_CARD, indexes, architecture_support, docs.py | A group and legacy navigation checks; empty starter, combined/shared controls |
| P7.2 | L0/direct graph, universal norm/reading constants, workflow sections/selection and WF-21 textual procedure | B group + diagnostics; old WF semantics and permissions preserved |
| P7.3 | TODO coverage, ADR relations, task_model/tasks/evidence adapter, templates TODO/ADR, TODO policy/WORKFLOW | C group, closure/legacy/ADR queries, preflight/safe write regressions |
| P7.4 | Review profile, WF-21 report, review_model/reviews/templates/REVIEW, REVIEWER/policy | profile fixtures, partial/green negatives, old reviews/imports/triage |
| P7.5 | Integrate normative routes, TOOLING, MIGRATION, VALIDATION, all new/old regressions, SELF_REVIEW | exact candidate, all mandatory technical checks, no unapproved changes |
| P7.6 | Prepare and run approved isolated E scenarios, standard-agent coordinator, independent upstream IAR | evidence per ACOV, resolve blockers and repeat on affected revision |
| P7.7 | Authorized IQScope migration and independent full WF-21, real task separately selected | migration preservation, practical workflow, independent pilot acceptance, owner decision |

Detailed file list (not all must receive edits if already satisfies):

- starter/AGENTS.md, starter/docs/README.md, starter/docs/architecture/SYSTEM_MAP.md,
  its three index README files, docs/adr/README.md, docs/development/{README,
  DOCUMENTATION,WORKFLOW,PLAYBOOK,TODO_MANAGEMENT_POLICY,REVIEWER,
  REVIEW_MANAGEMENT_POLICY,TOOLING}.md; BUILD/TESTING/PERFORMANCE only if
  needed to clarify applicability, no project-specific CI changes.
- templates/{SYSTEM_CARD,SPECIFICATION,CONTRACT,TODO,ADR,REVIEW,README,
  MIGRATION_MAP}.md (template examples align with exact grammar).
- starter/tools/{architecture_support,docs,task_architecture,task_model,tasks,review_model,reviews}.py;
  evidence_support/common/markdown_support/record_validation only for actual
  shared primitive need (no unrelated refactor); preserve stdlib and 3.9+.
- tests/test_architecture_coverage.py (proposed new focused unittest module),
  test_check_docs.py/test_p2.py/test_tasks.py/test_reviews.py/test_evidence.py/
  test_integration.py for fixture migrations and existing regressions, not
  blanket assertion rewrites. Additional test helpers only if justified.
- TECHNICAL_CONTRACTS.md (this draft), VALIDATION.md (P7 cases and evidence),
  MIGRATION.md (procedure), README/AGENTS/PROGRESS (current routes/status),
  IQSCOPE_P7_REPORT.md only actual pilot state/results. No diagram updates now.

Execution-order checkpoint 2026-12-16: owner authorized saving P7.1–P7.5
candidates before running their final checks. This defers gates, not waives them.
After explicit permission validate the exact integrated candidate against all
slice requirements and the existing P0–P6 suite before starting behavioral
trials or independent acceptance. No checker/tests/CI/agent runs until permitted.
See [VALIDATION](VALIDATION.md) for the actual status and next execution plan.

Dependency: P7.1 → P7.2/P7.3 → P7.4 → P7.5 → P7.6 → P7.7. Coordinate
P7.2 WF-21 text with P7.4 profile, don't publish text as implemented before
report contract is ready. P7.5 integration review also checks cross-slice
coherence. When intermediate commit intentionally not full acceptance, label
actual limits; don't call it usable upstream candidate. Technical acceptance
before pilot, pilot acceptance separate. User authorization required for
implementation, external experiments, independent audit/CI and actual IQScope
product task. See proposed P7 validation extension in [VALIDATION](VALIDATION.md#p7-architecture-coverage-проект-программы-испытаний).

### 11.9. Decision and open implementation questions

Согласован этот технический baseline (grammar, fields,
legacy mechanism, review profile, required document/WF minimum, diagnostics,
implementation slices) как детализацию ACOV-01–10. Особые технические
выборы: отдельная оценка DoD без изменения aggregate gates; L2 section as ID;
retired IDs в SYSTEM_MAP; явное legacy основание; audit_profile на имеющемся
ARCHITECTURE_REVIEW; project additions в AGENTS. Это не новая архитектурная
система и не реализованный контракт. Точный код/fixtures и реальные результаты
появятся только после разрешения. Если при реализации выявится противоречие
с принятым design, остановить затронутую операцию, показать конфликт и
согласовать решение, а не silently менять нормы. Agent trial capacity/isolation,
целевую продуктовую задачу IQScope и доступность независимого reviewer
подтвердить отдельно. Не назначать себе разрешение на CI или publication
другого проекта. Диаграммы — после проектирования, не часть этого gate.
