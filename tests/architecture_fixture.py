"""Independent small valid P7.1 fixture builders; no checker constants imported."""
MAP = 'docs/architecture/SYSTEM_MAP.md'
CARD = 'docs/architecture/systems/CACHE.md'
SPEC = 'docs/architecture/specifications/CACHE.md'
SPEC_TEXT = '''# Cache contract

- Design: Accepted
- Implementation: Implemented
- Verification: Not tested

## Normative behavior
A cache entry is owned by the core.
'''


def row(mid='cache', implementation='Partial', ref=None):
    ref = ref if ref is not None else f'[Overview](systems/{mid.upper()}.md#l2-{mid})'
    return f'| {mid} | {mid.title()} | Core / local state | {implementation} | {ref} |'


def view(mid='cache', implementation='Partial', verification='Not tested', spec=None):
    spec = spec or '[Contract](../specifications/CACHE.md)'
    source = ('None: implementation not started' if implementation == 'Planned' else
              '[Source](../../../src/cache.py)')
    tests = ('None: implementation not started' if implementation == 'Planned' else
             '[Tests](../../../tests/cache.py)')
    evidence = ('None: not tested' if verification == 'Not tested' else
                '[Result](../../evidence/cache.md#result)')
    partial = ('\n### Implementation scope\n\nLookup exists; eviction remains.\n'
               if implementation == 'Partial' else '')
    return f'''## L2 {mid}

- Design: Accepted
- Implementation: {implementation}
- Verification: {verification}
- Scope: Core cache lookup

### Purpose and capabilities
Lookup of existing entries.

### Owner and boundaries
Core owns mutable entries; clients use the API.

### Interfaces
Lookup(key).

### Reuse / extension points
Reuse the existing lookup API.
{partial}
### Architecture references

| Role | Reference |
| --- | --- |
| Specification | {spec} |
| Source | {source} |
| Tests | {tests} |
| Evidence | {evidence} |
| ADR | N/A: no separate architectural decision |
'''


def add_row(root, text):
    path = root / MAP
    original = path.read_text(encoding='utf-8')
    path.write_text(original.replace('\n\n## Navigation', '\n' + text + '\n\n## Navigation'), encoding='utf-8')


def index_file(root, name):
    """Explicit navigation for a test artifact, independent of checker code."""
    path = root / name
    index = path.parent / 'README.md'
    text = index.read_text(encoding='utf-8')
    link = f'[{path.stem}]({path.name})'
    if link not in text:
        index.write_text(text.rstrip() + '\n\n- ' + link + '\n', encoding='utf-8')


def populate(root, write, implementation='Partial', verification='Not tested'):
    write(SPEC, SPEC_TEXT)
    if implementation != 'Planned':
        write('src/cache.py', '# Actual fixture source\n')
        write('tests/cache.py', '# Actual fixture test\n')
    if verification != 'Not tested':
        write('docs/evidence/cache.md', '# Cache evidence\n\n## Result\nScoped fixture result.\n')
    write(CARD, '# Cache\n\n' + view(implementation=implementation, verification=verification))
    add_row(root, row(implementation=implementation))
    index_file(root, CARD)
    index_file(root, SPEC)
