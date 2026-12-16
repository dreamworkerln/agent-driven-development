"""Read-only P7/1 architecture catalog and typed reference checks.

Only declared views and references are checked, not semantic completeness.
Use the shared Markdown lexer/resolver, never discover code ownership by filename.
"""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import re

from common import ContractError
from markdown_support import (Markdown, escaped, link_uses, local_link,
                              scan_inline, supported_anchor)

MAP = 'docs/architecture/SYSTEM_MAP.md'
MECHANISM_ID = re.compile(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z')
ADR_NAME = re.compile(r'ADR-(\d+)-[^/]+\.md\Z')
DESIGN = {'Draft', 'Accepted', 'Superseded', 'Deprecated'}
FIELDS = {'Design': DESIGN, 'Implementation': {'Planned', 'Partial', 'Implemented'},
          'Verification': {'Not tested', 'Partial', 'Failed', 'Verified'}}
MAP_HEADER = ('ID', 'Mechanism / aliases', 'Owner / boundary', 'Implementation', 'L2')
RETIRED_HEADER = ('ID', 'Reason', 'Historical record', 'Replacement')
REF_HEADER = ('Role', 'Reference')
ROLES = ('Specification', 'Source', 'Tests', 'Evidence', 'ADR')
L2_SECTIONS = ('Purpose and capabilities', 'Owner and boundaries', 'Interfaces',
               'Reuse / extension points', 'Architecture references')


@dataclass(frozen=True)
class Mechanism:
    id: str
    path: Path
    line: int
    implementation: str = ''
    replacement: str = ''


def meaningful(value):
    """Reject empty and obvious placeholders, not engineering prose by heuristic."""
    value = value.strip()
    return bool(value and value.casefold() not in {'-', '—', 'tbd', 'todo', 'n/a', 'none', '?', '...'}
                and not (value.startswith('<') and value.endswith('>')))


def cells(line):
    line = line.strip()
    if not line.startswith('|') or not line.endswith('|') or escaped(line, len(line) - 1):
        raise ContractError('expected leading/trailing table pipe')
    offsets = [i for i, char in enumerate(line) if char == '|' and not escaped(line, i)]
    return tuple(line[a + 1:b].strip() for a, b in zip(offsets, offsets[1:]))


def table(md, start, end, header):
    """One exact, contiguous table; rows remain associated with source lines."""
    # A missing outer pipe must not make a malformed row disappear. Ignore
    # pipes that exist only in inline code or comments for row discovery.
    candidates = {n for n, line in md.visible if start < n < end and
                  any(char == '|' and not escaped(line, i) for i, char in enumerate(line))}
    rows = [(n, line) for n, line in md.prose if n in candidates]
    if len(rows) < 2 or cells(rows[0][1]) != header:
        raise ContractError('expected one table with header ' + ' | '.join(header))
    sep = cells(rows[1][1])
    if len(sep) != len(header) or any(not re.fullmatch(r':?---+:?', item) for item in sep):
        raise ContractError('invalid table separator')
    for (prev, _), (current, _) in zip(rows, rows[1:]):
        if current != prev + 1:
            raise ContractError('multiple or noncontiguous tables')
    for number, line in rows[2:]:
        row = cells(line)
        if len(row) != len(header) or row == header:
            raise ContractError(f'line {number}: invalid row shape')
        yield number, row


def single_link(md, value):
    definitions = {}
    for _, key, raw in md.reference_definitions():
        definitions.setdefault(key, raw)
    uses = list(link_uses(value, scan_inline(value, allow_definition=False), definitions))
    if len(uses) != 1 or uses[0][0:2] != (0, len(value)) or not uses[0][2].strip():
        raise ContractError('expected exactly one local Markdown link')
    return uses[0][3]


def section_end(md, heading):
    return next((h.line for h in md.headings if h.line > heading.line and h.level <= heading.level),
                len(md.lines) + 1)


def l2_headings(md):
    return [h for h in md.headings if h.level == 2 and re.match(r'^L2(?:\s|$)', h.title)]


def status_fields(md, start, end):
    result = defaultdict(list)
    for n, line in md.visible:
        if start < n < end:
            field = re.fullmatch(r'- (Design|Implementation|Verification|Scope):\s*(.*?)\s*', line)
            if field:
                result[field[1]].append(field[2])
    return result


def sentinel(value):
    m = re.fullmatch(r'(None|N/A):\s*(.*)', value)
    if m:
        if not meaningful(m[2]):
            raise ContractError('sentinel requires a concrete reason')
        return m[1]
    return None


class ArchitectureCatalog:
    def __init__(self, root, parsed, diagnostics):
        self.root, self.parsed, self.diagnostics = root, parsed, diagnostics
        self.active = {}
        self.retired = {}
        self.views = defaultdict(list)
        self.l3_targets = set()
        self.map_complete = False
        self.extra_markdown = {}

    def emit(self, code, path, line, message, level='ERROR'):
        self.diagnostics.add(level, f'{code} {path.relative_to(self.root)}:{line}: {message}',
                             incomplete=level == 'SKIPPED')

    def resolve(self, path, md, value, number, code, *, markdown=False, scanned=False):
        """Resolve one strict managed reference, preserving unavailable vs missing."""
        try:
            raw = single_link(md, value)
            target, anchor = local_link(self.root, path, raw, reject_symlinks=True, directory_index=False)
            if target is None:
                raise ContractError('required reference must be local')
            if markdown and target.suffix.lower() != '.md':
                raise ContractError('expected Markdown document')
            if scanned and not target.is_relative_to(self.root / 'docs'):
                raise ContractError('expected document under docs/')
            if target.suffix.lower() == '.md' and (markdown or anchor or scanned):
                if not supported_anchor(anchor) and anchor:
                    self.emit('ACOV-UNAVAILABLE', path, number, f'{value}: unsupported required anchor', 'SKIPPED')
                    return None
                tmd = self.parsed.get(target)
                if tmd is None:
                    if scanned or target.is_relative_to(self.root / 'docs'):
                        self.emit('ACOV-UNAVAILABLE', path, number, f'{value}: target not parsed', 'SKIPPED')
                        return None
                    tmd = self.extra_markdown.get(target)
                    if tmd is None:
                        tmd = Markdown(target.read_text(encoding='utf-8'))
                        self.extra_markdown[target] = tmd
                if anchor and anchor not in tmd.anchors():
                    raise ContractError('missing heading anchor')
            return target, anchor
        except OSError as exc:
            self.emit('ACOV-UNAVAILABLE', path, number, f'{value}: {exc}', 'SKIPPED')
        except ValueError as exc:
            self.emit(code, path, number, f'{value}: {exc}')
        return None

    def unique(self, mid, path, line):
        if mid in self.active or mid in self.retired:
            self.emit('ACOV-ID-DUP', path, line, f'duplicate mechanism ID {mid}')
            return False
        return True

    def read_map(self):
        path = self.root / MAP
        md = self.parsed.get(path)
        if md is None:
            # Missing/invalid entry is already diagnosed by docs; do not infer orphans.
            if path.exists():
                self.emit('ACOV-UNAVAILABLE', path, 1, 'SYSTEM_MAP not parsed', 'SKIPPED')
            else:
                self.emit('ACOV-MAP-SCHEMA', path, 1, 'missing SYSTEM_MAP')
            return
        try:
            start, end = md.section('Mechanisms')
            rows = list(table(md, start, end, MAP_HEADER))
        except ContractError as exc:
            self.emit('ACOV-MAP-SCHEMA', path, 1, str(exc))
            return
        self.map_complete = True
        for number, (mid, name, owner, implementation, ref) in rows:
            if not MECHANISM_ID.fullmatch(mid):
                self.emit('ACOV-MAP-SCHEMA', path, number, f'invalid mechanism ID {mid!r}')
                self.map_complete = False
                continue
            if not self.unique(mid, path, number):
                continue
            self.active[mid] = Mechanism(mid, path, number, implementation)
            if not meaningful(name) or not meaningful(owner) or implementation not in FIELDS['Implementation']:
                self.emit('ACOV-MAP-SCHEMA', path, number, f'{mid}: invalid name, owner or Implementation')
            resolved = self.resolve(path, md, ref, number, 'ACOV-L2-MISSING', markdown=True, scanned=True)
            if resolved is None:
                continue
            target, anchor = resolved
            tmd = self.parsed[target]
            matches = [h for h, slug in tmd.heading_anchors()
                       if h.level == 2 and h.title == f'L2 {mid}' and slug == anchor == f'l2-{mid}']
            if len(matches) != 1:
                self.emit('ACOV-L2-MISSING', path, number, f'{mid}: expected exact L2 heading/anchor in {target.relative_to(self.root)}')
                continue
            self.views[mid].append((target, matches[0].line, number))
        self.read_retired(path, md)

    def read_retired(self, path, md):
        if not any(h.level == 2 and h.title == 'Retired mechanisms' for h in md.headings):
            return
        try:
            start, end = md.section('Retired mechanisms')
            rows = list(table(md, start, end, RETIRED_HEADER))
        except ContractError as exc:
            self.emit('ACOV-RETIRED', path, 1, str(exc))
            return
        for number, (mid, reason, ref, replacement) in rows:
            if not MECHANISM_ID.fullmatch(mid) or not meaningful(reason):
                self.emit('ACOV-RETIRED', path, number, 'invalid retirement ID/reason')
                continue
            if not self.unique(mid, path, number):
                self.emit('ACOV-RETIRED', path, number, f'reused ID {mid}')
                continue
            self.resolve(path, md, ref, number, 'ACOV-RETIRED', markdown=True)
            successor = ''
            try:
                if sentinel(replacement) != 'N/A':
                    if not MECHANISM_ID.fullmatch(replacement):
                        raise ContractError('invalid replacement ID')
                    successor = replacement
            except ContractError as exc:
                self.emit('ACOV-RETIRED', path, number, str(exc))
            self.retired[mid] = Mechanism(mid, path, number, replacement=successor)
        for mid, record in self.retired.items():
            next_id = record.replacement
            if next_id and next_id not in self.active and next_id not in self.retired:
                self.emit('ACOV-RETIRED', path, record.line, f'{mid}: unknown replacement {next_id}')
        # Iterate chains with per-chain sets, without recursive depth limits.
        checked = set()
        for mid in self.retired:
            chain = set()
            current = mid
            while current in self.retired and current not in checked:
                if current in chain:
                    self.emit('ACOV-RETIRED', path, self.retired[current].line, f'{current}: replacement cycle')
                    break
                chain.add(current)
                current = self.retired[current].replacement
            checked.update(chain)

    def check_view(self, path, md, heading):
        mid = heading.title[3:]
        if not heading.title.startswith('L2 ') or not MECHANISM_ID.fullmatch(mid):
            self.emit('ACOV-L2-SCHEMA', path, heading.line, 'invalid L2 mechanism ID')
            return
        end = section_end(md, heading)
        subsections = [h for h in md.headings if heading.line < h.line < end and h.level == 3]
        fields = status_fields(md, heading.line, subsections[0].line if subsections else end)
        values = {}
        for field in (*FIELDS, 'Scope'):
            vs = fields[field]
            if len(vs) != 1 or (not meaningful(vs[0]) if field == 'Scope' else vs[0] not in FIELDS[field]):
                self.emit('ACOV-L2-SCHEMA', path, heading.line, f'{mid}: missing/invalid {field}')
            else:
                values[field] = vs[0]
        # Reject a second metadata field hidden after the first subsection.
        all_fields = status_fields(md, heading.line, end)
        for field in (*FIELDS, 'Scope'):
            if len(all_fields[field]) != len(fields[field]):
                self.emit('ACOV-L2-SCHEMA', path, heading.line, f'{mid}: misplaced {field}')
        implementation, verification = values.get('Implementation'), values.get('Verification')
        record = self.active.get(mid)
        if record and implementation and implementation != record.implementation:
            self.emit('ACOV-STATUS', path, heading.line, f'{mid}: Implementation differs from L1')
        if implementation == 'Planned' and verification and verification != 'Not tested':
            self.emit('ACOV-STATUS', path, heading.line, f'{mid}: Planned requires Not tested')
        wanted = (*L2_SECTIONS, 'Implementation scope') if implementation == 'Partial' else L2_SECTIONS
        for title in wanted:
            matches = [h for h in subsections if h.title == title]
            if len(matches) != 1:
                self.emit('ACOV-L2-SCHEMA', path, heading.line, f'{mid}: expected one ### {title}')
                continue
            section = matches[0]
            stop = min(end, section_end(md, section))
            if title == 'Architecture references':
                self.check_refs(path, md, section.line, stop, mid, implementation, verification)
            elif not any(meaningful(line) and not re.match(r'^#{1,6}\s', line)
                         for n, line in md.prose if section.line < n < stop):
                self.emit('ACOV-L2-SCHEMA', path, section.line, f'{mid}: empty {title}')

    def check_refs(self, path, md, start, end, mid, implementation, verification):
        try:
            rows = list(table(md, start, end, REF_HEADER))
        except ContractError as exc:
            self.emit('ACOV-L2-SCHEMA', path, start, f'{mid}: {exc}')
            return
        entries = defaultdict(list)
        seen = set()
        for number, (role, value) in rows:
            if role not in ROLES:
                self.emit('ACOV-REF', path, number, f'{mid}: unknown reference role {role}')
                continue
            try:
                absent = sentinel(value)
            except ContractError as exc:
                self.emit('ACOV-REF', path, number, f'{mid} {role}: {exc}')
                continue
            if absent:
                entries[role].append(absent)
                continue
            # Distinguish invalid/unavailable links from a declared absence.
            entries[role].append('link')
            target = self.resolve(path, md, value, number, 'ACOV-REF',
                                  markdown=role in {'Specification', 'Evidence', 'ADR'},
                                  scanned=role in {'Specification', 'ADR'})
            if target is None:
                continue
            file, anchor = target
            key = (role, file, anchor)
            if key in seen:
                self.emit('ACOV-REF', path, number, f'{mid}: duplicate {role} reference {value}')
            seen.add(key)
            if file.name == 'README.md':
                self.emit('ACOV-REF', path, number, f'{mid} {role}: index is not a typed artifact')
            if role == 'ADR' and (file.parent != self.root / 'docs/adr' or not ADR_NAME.fullmatch(file.name)):
                self.emit('ACOV-REF', path, number, f'{mid}: noncanonical ADR reference')
            if role == 'Specification':
                self.l3_targets.add(file)
                tmd = self.parsed[file]
                target_heading = next((h for h, slug in tmd.heading_anchors() if slug == anchor), None)
                # A combined document must actually point outside the overview.
                if (file == path or l2_headings(tmd)) and (not target_heading or target_heading.level == 1 or
                        any(h.line <= target_heading.line < section_end(tmd, h) for h in l2_headings(tmd))):
                    self.emit('ACOV-REF', path, number, f'{mid}: Specification must target a distinct L3 section')
        for role in ROLES:
            kinds = entries[role]
            if not kinds:
                self.emit('ACOV-REF', path, start, f'{mid}: missing {role} reference')
                continue
            if len(kinds) > 1 and any(k != 'link' for k in kinds):
                self.emit('ACOV-REF', path, start, f'{mid}: {role} mixes links/sentinels or repeats sentinel')
            if role == 'Specification' and kinds != ['link'] * len(kinds):
                self.emit('ACOV-REF', path, start, f'{mid}: Specification requires local contract')
            if role == 'Source':
                if implementation in {'Partial', 'Implemented'} and any(k != 'link' for k in kinds):
                    self.emit('ACOV-REF', path, start, f'{mid}: {implementation} requires Source link')
                if implementation == 'Planned' and 'link' in kinds:
                    self.emit('ACOV-REF', path, start, f'{mid}: Planned Source must declare absence or N/A')
            if role == 'Evidence' and ('N/A' in kinds or
                    verification in {'Partial', 'Failed', 'Verified'} and 'None' in kinds):
                self.emit('ACOV-REF', path, start, f'{mid}: Evidence required for verification status')
            if role == 'Tests' and 'None' in kinds:
                if verification == 'Verified':
                    self.emit('ACOV-REF', path, start, f'{mid}: Verified requires Tests or justified N/A')
                elif implementation in {'Partial', 'Implemented'}:
                    self.emit('ACOV-TEST-GAP', path, start, f'{mid}: Tests not declared', 'WARNING')
            if role == 'ADR' and 'None' in kinds:
                self.emit('ACOV-REF', path, start, f'{mid}: ADR requires link or justified N/A')

    def check_all(self):
        self.read_map()
        declarations = defaultdict(list)
        docs = [(path, md) for path, md in self.parsed.items() if path.is_relative_to(self.root / 'docs')]
        for path, md in docs:
            for heading in l2_headings(md):
                mid = heading.title[3:]
                declarations[mid].append((path, heading.line))
                self.check_view(path, md, heading)
                if self.map_complete and mid not in self.active:
                    self.emit('ACOV-L2-ORPHAN', path, heading.line, f'{mid}: no active SYSTEM_MAP row')
                elif mid in self.active and self.views[mid] and (path, heading.line) not in [v[:2] for v in self.views[mid]]:
                    self.emit('ACOV-L2-ORPHAN', path, heading.line, f'{mid}: L1 does not point to this L2')
        for mid, views in declarations.items():
            if len(views) > 1:
                path, line = views[1]
                self.emit('ACOV-ID-DUP', path, line, f'duplicate L2 declaration {mid}')
        for path, md in docs:
            if path.name == 'README.md':
                continue
            rel = path.relative_to(self.root).as_posix()
            component = any(rel.startswith(f'docs/architecture/{kind}/') for kind in ('systems', 'specifications', 'contracts'))
            if not component and path not in self.l3_targets:
                continue
            views = l2_headings(md)
            if rel.startswith('docs/architecture/systems/') and not views and path not in self.l3_targets:
                self.emit('ACOV-L2-SCHEMA', path, 1, 'system card requires addressable L2 section')
                continue
            spans = [(h.line, section_end(md, h)) for h in views]
            fields = defaultdict(list)
            for n, line in md.visible:
                if any(a <= n < b for a, b in spans):
                    continue
                m = re.fullmatch(r'- (Design|Implementation|Verification):\s*(.*?)\s*', line)
                if m:
                    fields[m[1]].append(m[2])
            # Single combined scope can use its L2 metadata; standalone and
            # multiple views with independent L3 require document-level metadata.
            has_l3 = path in self.l3_targets or any(h.level == 2 and h.title.startswith('L3 ') for h in md.headings)
            if not views or (len(views) > 1 and has_l3) or fields:
                for field, allowed in FIELDS.items():
                    if len(fields[field]) != 1 or fields[field][0] not in allowed:
                        self.emit('ACOV-L2-SCHEMA', path, 1, f'missing/invalid {field} (document-level contract)')
        return self


def inspect_architecture(root, parsed, diagnostics):
    return ArchitectureCatalog(root, parsed, diagnostics).check_all()
