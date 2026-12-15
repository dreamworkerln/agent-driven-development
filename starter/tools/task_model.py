"""TODO structural model; no permission, acceptance or historical inference."""
from pathlib import Path
import re
from urllib.parse import quote

from common import (ContractError, Diagnostics, fields, managed_path,
                    nonempty_string, replace_generated, valid_date)
from markdown_support import Markdown, local_link, supported_anchor
from record_support import discover, id_number, reservations

TERMINAL = {'CLOSED', 'CANCELLED', 'SUPERSEDED'}
EXECUTION = TERMINAL | {'OPEN', 'IN_PROGRESS', 'PARTIAL', 'IMPLEMENTED'}
VERIFICATION = {'NOT_RUN', 'PARTIAL', 'PASS', 'FAIL', 'INCONCLUSIVE'}
DESIGN = {'DRAFT', 'ACCEPTED'}
HEADER = ('| ID | Title | Design | Execution | Verification | Scheduling |\n'
          '| --- | --- | --- | --- | --- | --- |\n')
FINDING = re.compile(r'(REVIEW_[0-9]{3,})/(F[0-9]{3,})\Z')
TASK_MENTION = re.compile(r'(?<![\w])TODO_[0-9]+(?![\w])')


def require(condition, message):
    if not condition:
        raise ContractError(message)


def string(value, label):
    require(nonempty_string(value), f'{label}: expected nonempty string')


def enum(value, allowed, label):
    require(isinstance(value, str) and value in allowed, f'{label}: invalid value {value!r}')


def unique_strings(value, label):
    require(isinstance(value, list), f'{label}: expected array')
    for item in value:
        string(item, label)
    require(len(value) == len(set(value)), f'{label}: duplicate value')
    return value


def ids(value, domain, label):
    for item in unique_strings(value, label):
        id_number(domain, item)
    return value


def local_number(value, prefix, width=3):
    require(isinstance(value, str) and re.fullmatch(re.escape(prefix) + r'[0-9]+', value),
            f'{value}: invalid {prefix} identity')
    n = int(value[len(prefix):])
    require(n > 0 and value == f'{prefix}{n:0{width}d}', f'{value}: noncanonical identity')
    return n


def finding_ref(value):
    m = FINDING.fullmatch(value) if isinstance(value, str) else None
    require(m is not None, f'{value}: expected REVIEW-ID/F-ID')
    id_number('REVIEW', m[1])
    local_number(m[2], 'F')
    return m[1], m[2]


def reason_since(value):
    fields(value, ('reason', 'since'))
    string(value['reason'], 'reason')
    require(valid_date(value['since']), 'since: invalid date')


def section_lines(md, name, optional=False, include_inline=False):
    if optional and not any(h.level == 2 and h.title == name for h in md.headings):
        return []
    start, end = md.section(name)
    return [(n, line) for n, line in (md.prose if include_inline else md.visible) if start < n < end]


def body_section(md, name):
    lines = section_lines(md, name)
    require(any(line.strip() for _, line in lines), f'{name}: empty section')
    return lines


def aggregate(gates):
    values = [g['result'] for g in gates if g['required'] and g['result'] != 'NOT_APPLICABLE']
    if 'FAIL' in values:
        return 'FAIL'
    if not values or all(v == 'NOT_RUN' for v in values):
        return 'NOT_RUN'
    if all(v == 'PASS' for v in values):
        return 'PASS'
    return 'INCONCLUSIVE' if 'INCONCLUSIVE' in values else 'PARTIAL'


def validate_metadata(m):
    fields(m, ('id', 'title', 'design', 'execution', 'verification', 'created', 'updated'),
           ('milestone', 'priority', 'depends_on', 'blockers', 'deferred', 'superseded_by',
            'assignee', 'tags', 'cancellation_reason', 'origin_findings', 'validation_gates'))
    id_number('TODO', m['id'])
    string(m['title'], 'title')
    require(m['title'].splitlines() == [m['title']], 'title must be single line')
    enum(m['design'], DESIGN, 'design')
    enum(m['execution'], EXECUTION, 'execution')
    enum(m['verification'], VERIFICATION, 'verification')
    require(valid_date(m['created']) and valid_date(m['updated']) and m['created'] <= m['updated'],
            'created/updated: invalid dates or order')
    for key in ('milestone', 'priority', 'assignee', 'cancellation_reason'):
        if key in m:
            string(m[key], key)
    ids(m.get('depends_on', []), 'TODO', 'depends_on')
    unique_strings(m.get('tags', []), 'tags')
    for value in unique_strings(m.get('origin_findings', []), 'origin_findings'):
        finding_ref(value)
    if 'superseded_by' in m:
        id_number('TODO', m['superseded_by'])
    require(m['execution'] != 'SUPERSEDED' or 'superseded_by' in m, 'SUPERSEDED requires replacement')
    require(m['execution'] != 'CANCELLED' or 'cancellation_reason' in m, 'CANCELLED requires reason')
    blockers = m.get('blockers', [])
    require(isinstance(blockers, list), 'blockers: expected array')
    for blocker in blockers:
        reason_since(blocker)
    if 'deferred' in m:
        reason_since(m['deferred'])
    gates = m.get('validation_gates', [])
    require(isinstance(gates, list), 'validation_gates: expected array')
    seen = set()
    for gate in gates:
        fields(gate, ('id', 'required', 'result'), ('evidence', 'reason'))
        require(isinstance(gate['id'], str) and re.fullmatch(r'[A-Z][A-Z0-9_]*', gate['id']), 'invalid gate ID')
        require(gate['id'] not in seen, 'duplicate gate ID')
        seen.add(gate['id'])
        require(type(gate['required']) is bool, 'gate required must be boolean')
        enum(gate['result'], VERIFICATION | {'NOT_APPLICABLE'}, 'gate result')
        for key in ('evidence', 'reason'):
            if key in gate:
                string(gate[key], key)
        require(gate['result'] == 'NOT_RUN' or 'evidence' in gate, 'recorded gate requires evidence')
        require(gate['result'] != 'NOT_APPLICABLE' or 'reason' in gate, 'NOT_APPLICABLE requires reason')
    require(m['verification'] == aggregate(gates), f'verification must equal aggregate {aggregate(gates)}')
    if m['execution'] == 'CLOSED':
        require(m['design'] == 'ACCEPTED' and m['verification'] == 'PASS', 'CLOSED requires ACCEPTED + PASS')


def validate_body(record, md):
    m = record.metadata
    require(md.unclosed_fence is None, 'unclosed Markdown fence')
    body_section(md, 'Description')
    if (m['execution'] in {'PARTIAL', 'IMPLEMENTED', 'CLOSED'} or
            m['execution'] == 'IN_PROGRESS' and m['design'] == 'ACCEPTED'):
        body_section(md, 'Scope')
        lines = body_section(md, 'Acceptance Criteria')
        ac = []
        for _, line in lines:
            match = re.match(r'^\s*(?:[-*+]\s+|#{3,6}\s+|\d+\.\s+)(?:\[)?(AC-[0-9]+)(?:\])?(?:[:\s—-]|$)', line)
            if match:
                local_number(match[1], 'AC-', 2)
                ac.append(match[1])
        require(ac and len(ac) == len(set(ac)), 'Acceptance Criteria: require unique local AC definitions')
    if m['execution'] == 'PARTIAL':
        body_section(md, 'Progress')
    if m['execution'] == 'CLOSED':
        body_section(md, 'Result')
    require(not record.archived or m['execution'] in TERMINAL, 'only terminal TODO may be archived')


def graph_errors(graph):
    """Iterative DFS, with concrete cycle edges; reusable for review history."""
    errors, colors = [], {}
    for node, targets in graph.items():
        for target in targets:
            if target not in graph:
                errors.append(f'{node}: missing referenced ID {target}')
    for start in graph:
        if colors.get(start):
            continue
        colors[start] = 1
        chain = [start]
        stack = [(start, iter(graph[start]))]
        while stack:
            node, children = stack[-1]
            target = next(children, None)
            if target is None:
                stack.pop()
                chain.pop()
                colors[node] = 2
            elif target not in graph or colors.get(target) == 2:
                continue
            elif colors.get(target) == 1:
                errors.append('cycle: ' + ' -> '.join(chain[chain.index(target):] + [target]))
            else:
                colors[target] = 1
                chain.append(target)
                stack.append((target, iter(graph[target])))
    return errors


def scheduling(m, records):
    if m['execution'] in TERMINAL:
        return '—', []
    reasons, blocked, waiting = [], False, False
    if 'deferred' in m:
        reasons.append('deferred: ' + m['deferred']['reason'])
    for item in m.get('blockers', []):
        blocked = True
        reasons.append('external: ' + item['reason'])
    for dep in m.get('depends_on', []):
        state = records[dep].metadata['execution']
        if state != 'CLOSED':
            reasons.append(f'{dep}: {state}')
            blocked |= state in {'CANCELLED', 'SUPERSEDED'}
            waiting |= state not in TERMINAL
    state = 'DEFERRED' if 'deferred' in m else 'BLOCKED' if blocked else 'WAITING' if waiting else 'READY'
    return state, reasons


def cell(value):
    value = value.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return re.sub(r'([\\|\[\]()*_`])', r'\\\1', value)


class TaskStore:
    def __init__(self, root):
        self.root, self.diagnostics = root, Diagnostics()
        self.snapshot, self.absent = {}, set()
        self.records, self.reviews = {}, {}
        self.retired, self.ranges = set(), []
        self.review_info = {}
        self.gate_targets = {}
        self.load()

    def read(self, path, optional=False):
        path = managed_path(self.root, path)
        if path not in self.snapshot:
            if optional and not path.exists():
                self.absent.add(path)
                return None
            require(path.is_file(), f'{path}: expected regular file')
            self.snapshot[path] = path.read_bytes()
        return self.snapshot[path].decode('utf-8')

    def error(self, label, exc):
        self.diagnostics.add('ERROR', f'{label}: {exc}')

    def load(self):
        for domain, attribute in [('TODO', 'records'), ('REVIEW', 'reviews')]:
            found, errors = discover(self.root, domain)
            setattr(self, attribute, found)
            for error in errors:
                self.error(domain, error)
            try:
                self.read(Path('todos' if domain == 'TODO' else 'reviews') / 'ID_RESERVATIONS.json', optional=True)
                retired, ranges = reservations(self.root, domain, found)
                if domain == 'TODO':
                    self.retired, self.ranges = retired, ranges
            except (ValueError, OSError) as exc:
                self.error(domain + ' reservations', exc)
        for record in self.records.values():
            try:
                md = Markdown(self.read(record.path))
                require(md.metadata() == record.metadata, 'record changed during discovery')
                validate_metadata(record.metadata)
                validate_body(record, md)
                for gate in record.metadata.get('validation_gates', []):
                    if 'evidence' in gate:
                        self.gate_targets[record.id, gate['id']] = self.evidence_path(record.path, gate['evidence'])
            except (ValueError, OSError) as exc:
                self.error(record.id, exc)
        self.check_reviews()
        if not self.diagnostics.exit_code:
            self.check_graphs()
        self.check_progress()

    def evidence_path(self, source, raw):
        target, fragment = local_link(self.root, source, raw)
        require(target is not None and target.suffix.lower() == '.md' and target.is_file(),
                'gate evidence must be a local compact Markdown record')
        md = Markdown(self.read(target))
        require(md.unclosed_fence is None, f'{raw}: unclosed evidence fence')
        if fragment:
            require(supported_anchor(fragment) and fragment in md.anchors(), f'{raw}: missing/unsupported evidence anchor')
        if any(h.level == 2 and h.title == 'Evidence Locators' for h in md.headings):
            self.diagnostics.add('SKIPPED', f'{target.relative_to(self.root)}: locator/availability/hash validation pending P5')
        return target

    def check_graphs(self):
        for label, graph in [('depends_on', {k: r.metadata.get('depends_on', []) for k, r in self.records.items()}),
                             ('superseded_by', {k: [r.metadata['superseded_by']] if 'superseded_by' in r.metadata else [] for k, r in self.records.items()})]:
            for error in graph_errors(graph):
                self.error(label, error)
        if self.diagnostics.exit_code:
            return
        for key, record in self.records.items():
            if record.metadata['execution'] == 'CLOSED':
                for dep in record.metadata.get('depends_on', []):
                    if self.records[dep].metadata['execution'] != 'CLOSED':
                        self.diagnostics.add('WARNING', f'{key}: historical CLOSED depends on non-CLOSED {dep}; impact review required')

    def check_reviews(self):
        # P3 checks reciprocal identities and directly referenced review gates.
        # Full review schema, history and evidence checks belong to P4/P5.
        paths = {r.path: r.id for r in self.reviews.values()}
        for rid, record in self.reviews.items():
            try:
                md = Markdown(self.read(record.path))
                require(md.metadata() == record.metadata, 'review changed during discovery')
                findings, invalidated = set(), False
                if any(h.level == 2 and h.title == 'Findings' for h in md.headings):
                    start, end = md.section('Findings')
                    for h in md.headings:
                        if h.level == 3 and start < h.line < end:
                            match = re.fullmatch(r'(F[0-9]+) — .+', h.title)
                            require(match is not None, 'invalid finding heading')
                            fid = match[1]
                            local_number(fid, 'F')
                            require(fid not in findings and md.json_section(h.title, 3).get('id') == fid, 'duplicate or mismatched finding')
                            findings.add(fid)
                triage = md.json_section('Finding Triage') if any(h.level == 2 and h.title == 'Finding Triage' for h in md.headings) else {}
                tracked = {}
                for fid, item in triage.items():
                    require(fid in findings, f'{fid}: unknown triage finding')
                    fields(item, ('disposition',), ('todos', 'reason'))
                    enum(item['disposition'], {'TRACKED', 'PENDING', 'NO_ACTION', 'DEFERRED', 'DISPUTED', 'RETRACTED'}, 'disposition')
                    targets = ids(item.get('todos', []), 'TODO', 'triage todos')
                    if item['disposition'] == 'TRACKED':
                        require(targets, f'{fid}: TRACKED requires TODOs')
                        tracked[fid] = targets
                    else:
                        require(not targets, f'{fid}: untracked finding has TODO links')
                        if item['disposition'] != 'PENDING':
                            string(item.get('reason'), 'triage reason')
                    if 'reason' in item:
                        string(item['reason'], 'triage reason')
                if any(h.level == 2 and h.title == 'Addenda' for h in md.headings):
                    start, end = md.section('Addenda')
                    for h in md.headings:
                        if h.level == 3 and start < h.line < end:
                            addendum = md.json_section(h.title, 3)
                            invalidated |= addendum.get('effect') == 'INVALIDATED' and addendum.get('affected') == 'VERDICT'
                for tid in ids(record.metadata.get('related_todos', []), 'TODO', 'related_todos'):
                    require(tid in self.records, f'related TODO missing: {tid}')
                self.review_info[rid] = (findings, tracked, invalidated)
            except (ValueError, OSError) as exc:
                self.error(rid, exc)
        for rid, (_, tracked, _) in self.review_info.items():
            for fid, targets in tracked.items():
                ref = f'{rid}/{fid}'
                for tid in targets:
                    task = self.records.get(tid)
                    backlinks = task.metadata.get('origin_findings', []) if task else []
                    if not isinstance(backlinks, list) or ref not in backlinks:
                        self.error(ref, f'missing reciprocal TODO link: {tid}')
                    if task and task.metadata.get('execution') in ('CANCELLED', 'SUPERSEDED'):
                        self.diagnostics.add('WARNING', f'{ref}: tracked {tid} cancelled/superseded; reassess scope')
        for tid, task in self.records.items():
            try:
                for ref in unique_strings(task.metadata.get('origin_findings', []), 'origin_findings'):
                    rid, fid = finding_ref(ref)
                    info = self.review_info.get(rid)
                    require(info is not None and fid in info[0] and tid in info[1].get(fid, []), f'{ref}: missing reciprocal review triage link')
                for gate in task.metadata.get('validation_gates', []):
                    if not isinstance(gate, dict):
                        continue
                    target = self.gate_targets.get((tid, gate.get('id'))) if isinstance(gate.get('id'), str) else None
                    rid = paths.get(target)
                    if not rid or gate.get('result') == 'NOT_APPLICABLE':
                        continue
                    meta = self.reviews[rid].metadata
                    status, verdict = meta.get('status'), meta.get('verdict')
                    mapped = {'GREEN': 'PASS', 'RED': 'FAIL', 'INCONCLUSIVE': 'INCONCLUSIVE', 'NOT_ISSUED': 'NOT_RUN'}.get(verdict) if isinstance(verdict, str) else None
                    require(mapped is not None and ((status == 'COMPLETE') == (verdict != 'NOT_ISSUED')) and status in ('COMPLETE', 'IN_PROGRESS', 'BLOCKED', 'CANCELLED'), f'{rid}: invalid/unknown status/verdict for gate')
                    require(gate.get('result') == mapped or gate.get('result') == 'INCONCLUSIVE', f'{rid}: incompatible review gate result')
                    if gate.get('result') == 'PASS':
                        target_meta = meta.get('target')
                        complete = isinstance(target_meta, dict) and nonempty_string(target_meta.get('repository')) and isinstance(target_meta.get('commit'), str) and re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', target_meta['commit']) and target_meta.get('checkout') in ('CLEAN', 'DIRTY')
                        if complete and target_meta['checkout'] == 'DIRTY':
                            self.evidence_path(self.reviews[rid].path, target_meta.get('snapshot_evidence', ''))
                        imported = meta.get('imported_from', {})
                        incomplete = not complete or not nonempty_string(meta.get('reviewer')) or not isinstance(imported, dict) or bool(imported.get('limitations'))
                        invalid = self.review_info.get(rid, (None, None, True))[2]
                        if invalid or incomplete:
                            self.diagnostics.add('WARNING' if task.metadata.get('execution') == 'CLOSED' else 'ERROR', f'{tid}: {rid} invalidated/incomplete review cannot establish new PASS; impact review required')
            except (ValueError, OSError, TypeError) as exc:
                self.error(tid, exc)

    def check_progress(self):
        try:
            content = self.read('PROGRESS.md', optional=True)
            if content is None:
                return
            md = Markdown(content)
            for name in ('Active Work', 'Next Action'):
                for _, line in section_lines(md, name, optional=True, include_inline=True):
                    for tid in TASK_MENTION.findall(line):
                        require(tid in self.records, f'{name}: missing TODO {tid}')
        except (ValueError, OSError) as exc:
            self.error('PROGRESS.md', exc)

    def ordered(self):
        return sorted(self.records, key=lambda x: id_number('TODO', x))

    def inventory_body(self):
        rows = [HEADER.rstrip('\n')]
        for tid in self.ordered():
            record = self.records[tid]
            m = record.metadata
            state, _ = scheduling(m, self.records)
            path = quote(record.path.relative_to(self.root).as_posix(), safe='/')
            rows.append(f'| [{tid}]({path}) | {cell(m["title"])} | {m["design"]} | {m["execution"]} | {m["verification"]} | {state} |')
        return '\n'.join(rows) + '\n'

    def inventory(self, *, stale=True, required=False):
        try:
            path = self.root / 'TODO_INVENTORY.md'
            content = self.read(path, optional=True)
            if content is None:
                require(not self.records and not required, 'missing inventory; create valid skeleton first')
                self.diagnostics.add('INFO', 'TODO inventory not activated')
                return None
            original = self.snapshot[path]
            manual = Markdown(replace_generated(original, 'TODO', '').decode('utf-8'))
            seen = set()
            for _, line in section_lines(manual, 'Agreed Next-Action Order', include_inline=True):
                match = re.match(r'^\s*[-*+]\s+(?:\[|`)?(TODO_[0-9]+)(?![\w])', line)
                if not match:
                    continue
                tid = match[1]
                require(tid in self.records, f'next-action order: missing {tid}')
                require(tid not in seen, f'next-action order: duplicate {tid}')
                seen.add(tid)
                if self.records[tid].metadata.get('execution') in TERMINAL:
                    self.diagnostics.add('WARNING', f'next-action order: terminal {tid}')
                link = re.match(r'^\s*[-*+]\s+\[' + tid + r'\]\(([^)]+)\)', line)
                if link:
                    require(local_link(self.root, path, link[1])[0] == self.records[tid].path, f'next-action order: wrong link for {tid}')
            if self.diagnostics.exit_code:
                return None
            replacement = replace_generated(original, 'TODO', self.inventory_body())
            if stale and replacement != original:
                self.error('TODO_INVENTORY.md', 'stale generated inventory; run tasks.py index')
            return original, replacement
        except (ValueError, OSError) as exc:
            self.error('TODO_INVENTORY.md', exc)
            return None

    def recheck(self):
        for domain, previous in [('TODO', self.records), ('REVIEW', self.reviews)]:
            current, errors = discover(self.root, domain)
            require(not errors and current == previous, f'{domain} records changed during operation')
        for path in self.absent:
            require(not path.exists() and not path.is_symlink(), f'{path}: appeared during operation')
