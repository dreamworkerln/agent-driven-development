"""P6 cross-CLI regressions; small temporary fixtures, no product repository."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_tasks import ROOT, BODY, document, gate, metadata
from test_reviews import (BASE, BODY as REVIEW_BODY, END, addendum,
                          document as review_doc, metadata as review_meta, section)
from test_evidence import artifact, locator_section, run_locator
from markdown_support import Markdown


class IntegrationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name)
        self.root = self.parent / 'проект integration'
        shutil.copytree(ROOT / 'starter', self.root)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
        return path

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes()
                for p in self.root.rglob('*') if p.is_file()}

    def cli(self, tool, *args, code=0):
        # Invoke outside the fixture to exercise --root and UTF-8/space paths.
        result = subprocess.run([sys.executable, str(self.root / f'tools/{tool}.py'),
                                 '--root', str(self.root), *args], cwd=self.parent,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        return result.stdout

    def index(self, tool):
        """Fixture activation includes the P7.2 documentation route."""
        result = self.cli(tool, 'index')
        if tool == 'reviews':
            name = 'docs/README.md'
            text = (self.root / name).read_text(encoding='utf-8')
            route = '[Review inventory](../REVIEW_INVENTORY.md)'
            if route not in text:
                self.write(name, text.rstrip() + '\n\n' + route + '\n')
        return result

    def checks(self):
        before = self.snapshot()
        for tool in ('docs', 'tasks', 'reviews'):
            self.cli(tool, 'check')
        self.assertEqual(before, self.snapshot(), 'check must not modify the project')

    def task(self, tid='TODO_001', body=BODY, **updates):
        return self.write(f'todos/{tid}_CACHE/TODO.md', document(metadata(tid, **updates), body))

    def review(self, rid='REVIEW_001', body=REVIEW_BODY, **updates):
        return self.write(f'reviews/{rid}_AUDIT/REVIEW.md', review_doc(review_meta(rid, **updates), body))

    def test_indented_code_does_not_hide_real_markdown_links(self):
        md = Markdown('# Example\n'
                      '    <!-- [literal](missing.md)\n'
                      '\t[literal](missing.md)\n'
                      '\n[visible][ref]\n'
                      '\n[ref]: real.md\n'
                      '\nParagraph start\n    [continuation](continued.md)\n'
                      '\n- Item\n\n    [list continuation](listed.md)\n'
                      '\n      [list code](missing.md)\n'
                      '\n>     [quote code](missing.md)\n>\n> [quote prose](quoted.md)\n')
        self.assertEqual([raw for _, raw in md.link_uses()],
                         ['real.md', 'continued.md', 'listed.md', 'quoted.md'])

    def test_incomplete_assessment_does_not_hide_independent_error(self):
        first = dict(design='ACCEPTED', execution='IMPLEMENTED', verification='PASS',
                     validation_gates=[gate()])
        assessment = {
            'impact': 'NONE', 'result': 'NOT_RUN', 'mechanisms': [],
            'assessment': '#architecture.coverage',
        }
        self.task(**first)
        self.task('TODO_002', architecture_coverage=assessment)
        evidence = 'todos/TODO_001_CACHE/evidence/result.md'
        self.write(evidence, '# Existing test result\n')
        for tool in ('tasks', 'reviews'):
            output = self.cli(tool, 'check', code=2)
            self.assertIn('SKIPPED: ACOV-UNAVAILABLE: TODO_002', output)
        self.write(evidence, '# Existing test result\n' + locator_section({'unexpected': True}))
        for tool in ('tasks', 'reviews'):
            with self.subTest(tool=tool):
                output = self.cli(tool, 'check', code=1)
                self.assertIn('SKIPPED: ACOV-UNAVAILABLE: TODO_002', output)
                self.assertIn('ERROR: TODO_001: unknown fields: unexpected', output)

        self.task(depends_on=['TODO_002'], **first)
        self.task('TODO_002', depends_on=['TODO_001'], architecture_coverage=assessment)
        for tool in ('tasks', 'reviews'):
            output = self.cli(tool, 'check', code=1)
            self.assertIn('SKIPPED: ACOV-UNAVAILABLE: TODO_002', output)
            self.assertIn('ERROR: depends_on: cycle: TODO_001 -> TODO_002 -> TODO_001', output)
            self.assertIn('ERROR: TODO_001: unknown fields: unexpected', output)

    def test_escaped_links_and_inventory(self):
        self.cli('tasks', 'new', r'\[literal](missing.md) | Кэш', '--slug', 'CACHE', '--description', 'Actual problem')
        self.cli('tasks', 'index')
        path = self.root / 'todos/TODO_001_CACHE/TODO.md'
        self.write(path.relative_to(self.root), path.read_text(encoding='utf-8') +
                   '\n' + r'\[literal](missing.md)' + '\n' + r'[literal \[x\]](DETAIL.md)' + '\n')
        self.write(path.parent.relative_to(self.root) / 'DETAIL.md', '# Actual detail\n')
        self.checks()
        # An even number of preceding escapes leaves a real link.
        self.write(path.relative_to(self.root), path.read_text(encoding='utf-8') +
                   r'\\[real](missing.md)' + '\n')
        self.assertIn('missing target', self.cli('docs', 'check', code=1))

    def test_heading_link_label_with_escaped_delimiter(self):
        md = Markdown(r'# [actual](<foo](bar.md>)' + '\n' +
                      r'## [label\](inside](real.md)' + '\n' +
                      r'## \[literal](missing.md)')
        self.assertEqual(md.anchors(), {'actual', 'labelinside', 'literalmissingmd'})
        self.assertEqual(list(md.destinations()), [(1, '<foo](bar.md>'), (2, 'real.md')])

    def test_nonportable_drive_destinations(self):
        original = (self.root / 'AGENTS.md').read_text(encoding='utf-8')
        for dest in ('C:missing.md', 'C:/missing.md', 'C%3Amissing.md', 'C:'):
            with self.subTest(dest=dest):
                self.write('AGENTS.md', original + f'\n[bad]({dest})\n')
                self.assertIn('portable', self.cli('docs', 'check', code=1))
        self.write('AGENTS.md', original + '\n[web](https://example.invalid/x)\n[mail](mailto:a@example.invalid)\n')
        self.cli('docs', 'check')

    def test_invalid_metadata_manual_queue_diagnostic(self):
        self.task(execution=[])
        path = self.root / 'TODO_INVENTORY.md'
        self.write('TODO_INVENTORY.md', path.read_text(encoding='utf-8').replace(
            '## Agreed Next-Action Order\n', '## Agreed Next-Action Order\n\n- TODO_001 — actual queue\n'))
        before = self.snapshot()
        for command in ('check', 'index', 'ready'):
            self.assertIn('execution: invalid value', self.cli('tasks', command, code=1))
        self.cli('reviews', 'check', code=1)
        self.assertEqual(before, self.snapshot())

    def test_review_gate_lifecycle_and_archive(self):
        self.cli('tasks', 'new', 'Cache', '--description', 'Actual problem')
        self.cli('reviews', 'new', 'Audit', '--type', 'CODE_REVIEW', '--reviewer', 'fixture-reviewer',
                 '--mode', 'INDEPENDENT', '--repository', 'fixture', '--commit', 'a' * 40,
                 '--checkout', 'CLEAN', '--scope', 'Cache', '--contracts', 'Cache contract')
        self.cli('tasks', 'index')
        self.index('reviews')
        self.checks()
        self.assertIn('REVIEW_001 IN_PROGRESS', self.cli('reviews', 'pending'))
        triage = section('Finding Triage', {'F001': {'disposition': 'TRACKED', 'todos': ['TODO_001']}})
        r = self.review(body=REVIEW_BODY + triage)
        gate_ref = '../../reviews/REVIEW_001_AUDIT/REVIEW.md'
        t = self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='FAIL',
                      origin_findings=['REVIEW_001/F001'], validation_gates=[gate('FAIL', evidence=gate_ref)])
        self.cli('tasks', 'index')
        self.index('reviews')
        self.checks()
        self.assertNotIn('REVIEW_001/F001', self.cli('reviews', 'triage'))
        self.assertIn('UNIT: FAIL', self.cli('tasks', 'evidence', 'TODO_001'))
        # New pass after remediation; old RED and reciprocal triage remain.
        old = r.read_bytes()
        r2 = self.review('REVIEW_002', body=BASE + '\n## Findings\n\nNo findings established.\n' + END +
                         section('Previous Findings Reassessment', {'REVIEW_001/F001': {'result': 'FIXED', 'evidence': 'result.md'}}),
                         verdict='GREEN', previous_reviews=['REVIEW_001'])
        self.write(r2.parent.relative_to(self.root) / 'result.md', '# Result\n\nActual scoped fixture result.\n')
        g2 = '../../reviews/REVIEW_002_AUDIT/REVIEW.md'
        self.task(design='ACCEPTED', execution='CLOSED', verification='PASS',
                  origin_findings=['REVIEW_001/F001'], validation_gates=[gate(evidence=g2)])
        self.task('TODO_002', depends_on=['TODO_001'])
        self.cli('tasks', 'index')
        self.index('reviews')
        self.checks()
        self.assertIn('TODO_002 READY', self.cli('tasks', 'ready'))
        self.assertEqual(r.read_bytes(), old)
        self.assertIn('REVIEW_002 previous_review REVIEW_001', self.cli('reviews', 'history', 'REVIEW_001'))
        archive = self.root / 'reviews/archive'
        archive.mkdir()
        r.parent.rename(archive / r.parent.name)
        self.index('reviews')
        self.checks()
        self.assertEqual((archive / r.parent.name / 'REVIEW.md').read_bytes(), old)
        # Invalidate the historical acceptance without rewriting GREEN or CLOSED.
        self.write(r2.relative_to(self.root), r2.read_text(encoding='utf-8') + addendum(evidence='result.md'))
        self.index('reviews')
        self.assertIn('impact review required', self.cli('tasks', 'check'))
        self.assertIn('impact review required', self.cli('reviews', 'check'))
        self.assertIn('CLOSED', t.read_text(encoding='utf-8'))
        self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='PASS',
                  origin_findings=['REVIEW_001/F001'], validation_gates=[gate(evidence=g2)])
        for tool in ('tasks', 'reviews'):
            self.assertIn('cannot establish new PASS', self.cli(tool, 'check', code=1))

    def test_small_legacy_migration_and_external_review_evidence(self):
        # Hand migration of two legacy records, not an automatic importer.
        old_task = self.write('todos/TODO_007_LEGACY.md', '# Legacy task 007\nDONE in old tracker; no acceptance proof.\nMeasured timeout: 43 ms.\n')
        old_review = self.write('reviews/REVIEW_009_LEGACY.md', '# Legacy review 009\nRED: timeout 43 ms; target SHA unknown.\n')
        raw = old_review.read_bytes()
        journal = self.parent / 'journal_of_reviews'
        run = journal / 'RUN_001'
        run.mkdir(parents=True)
        (run / 'original.md').write_bytes(raw)
        (run / 'run.json').write_text(json.dumps({'run_id': 'RUN_001', 'artifacts': [artifact('original.md', raw)]}), encoding='utf-8')
        for tool in ('tasks', 'reviews'):
            self.assertIn('legacy flat record requires migration', self.cli(tool, 'check', code=1))
        old_task_bytes = old_task.read_bytes()
        old_task.unlink()
        old_review.unlink()
        self.task('TODO_007', body=BODY + '\n## Evidence\n\n[Original task](legacy.md)\n',
                  design='DRAFT', execution='OPEN', verification='NOT_RUN')
        self.write('todos/TODO_007_CACHE/legacy.md', old_task_bytes)
        self.review('REVIEW_009', body=BASE + '\n## Findings\n\nOriginal report: RED; timeout 43 ms. Structured finding details unavailable.\n' + END + '\n## Import Limitations\n\nOriginal target SHA and author unknown; timeout 43 ms.\n' +
                    locator_section({'runs': [run_locator('review_journal')]}),
                    imported_from={'source': 'legacy report', 'original_id': '009', 'original_date': None,
                                   'limitations': ['Unknown target SHA and author']},
                    reviewer=None, review_mode='UNKNOWN', target={'repository': 'fixture', 'commit': None, 'checkout': 'UNKNOWN'})
        self.cli('tasks', 'index')
        self.index('reviews')
        self.checks()
        self.assertIn('Imported / incomplete', (self.root / 'REVIEW_INVENTORY.md').read_text(encoding='utf-8'))
        self.assertIn('NOT_RUN', self.cli('tasks', 'show', 'TODO_007'))
        self.assertIn('43 ms', self.cli('reviews', 'show', 'REVIEW_009'))
        self.cli('reviews', 'evidence', 'REVIEW_009', '--hash', code=2)
        self.write('evidence.local.json', json.dumps({'storages': {'review_journal': str(journal)}}))
        self.assertIn('SHA-256 verified', self.cli('reviews', 'evidence', 'REVIEW_009', '--hash'))
        (run / 'original.md').unlink()  # simulated evidence loss in temp fixture only
        self.checks()
        self.assertIn('ERROR', self.cli('reviews', 'evidence', 'REVIEW_009', '--hash', code=1))
        self.assertIn('RED', self.cli('reviews', 'show', 'REVIEW_009'))
        self.assertEqual((self.root / 'todos/TODO_007_CACHE/legacy.md').read_bytes(), old_task_bytes)

    def test_p7_cross_cli_architecture_and_review_gate(self):
        # Valid declared map, actual files and independently specified profile
        # rows. This tests formal cross-CLI integration, not engineering truth.
        from architecture_fixture import populate, CARD, index_file
        from test_review_architecture import table, INVENTORY, GREEN_BODY
        populate(self.root, self.write, implementation='Implemented')
        adr = 'docs/adr/ADR-001-cache.md'
        self.write(adr, '# Cache decision\n\n- Status: Accepted\n\n## Decision\n\nCore owns cache entries.\n')
        index_file(self.root, adr)
        card = self.root / CARD
        self.write(CARD, card.read_text(encoding='utf-8').replace(
            'N/A: no separate architectural decision', '[Decision](../../adr/ADR-001-cache.md)'))
        review = self.review(body=GREEN_BODY + table() + INVENTORY,
                             type='ARCHITECTURE_REVIEW', verdict='GREEN',
                             audit_profile='ARCHITECTURE_COVERAGE', audit_scope='FULL',
                             related_todos=['TODO_001'])
        ac = {'impact': 'CHANGE', 'mechanisms': [{'id': 'cache', 'action': 'EXTEND'}],
              'result': 'PASS', 'assessment': '#architecture-coverage'}
        assessment_body = BODY + ('\n\n## Architecture Coverage\n\n'
                                  'Synthetic target ' + 'a' * 40 + ': cache lookup scope; L1–L4 and ADR-001 assessed.\n')
        todo = self.task(body=assessment_body, design='ACCEPTED', execution='CLOSED', verification='PASS',
                         architecture_coverage=ac,
                         related_adrs=[{'id': 'ADR-001', 'relation': 'IMPLEMENTS', 'scope': 'Cache lookup'}],
                         validation_gates=[gate(evidence='../../reviews/REVIEW_001_AUDIT/REVIEW.md')])
        self.cli('tasks', 'index')
        self.index('reviews')
        self.checks()
        self.assertIn('TODO_001', self.cli('tasks', 'related-adr', 'ADR-001'))
        # A formally incomplete profiled GREEN cannot establish a review gate.
        original = review.read_bytes()
        self.write(review.relative_to(self.root), original.decode().replace(
            '| CHECKS | Scoped review | COMPLETE |', '| CHECKS | Scoped review | PARTIAL |'))
        before = self.snapshot()
        for tool in ('tasks', 'reviews'):
            out = self.cli(tool, 'check', code=1)
            self.assertIn('ACOV-REVIEW-PROFILE', out)
            self.assertIn('REVIEW_001', out)
        self.assertEqual(before, self.snapshot())
        self.write(review.relative_to(self.root), original)
        # A valid independent review cannot substitute for explicit TODO coverage.
        original = todo.read_bytes()
        changed = Markdown(original.decode()).metadata()
        changed['architecture_coverage']['result'] = 'NOT_RUN'
        self.write(todo.relative_to(self.root), document(changed, assessment_body))
        before = self.snapshot()
        for tool in ('tasks', 'reviews'):
            out = self.cli(tool, 'check', code=1)
            self.assertIn('ACOV-TODO-CLOSURE', out)
            self.assertIn('TODO_001', out)
        self.assertEqual(before, self.snapshot())
        self.write(todo.relative_to(self.root), original)
        self.checks()

    def test_p7_legacy_closed_migration_preserves_review_and_acceptance(self):
        # Synthetic historical fixture: the pre-P7 metadata and body are
        # preserved independently of the migrated representation.
        review = self.review(body=BASE + '\n## Findings\n\nNo findings established.\n' + END,
                             type='ARCHITECTURE_REVIEW', verdict='GREEN')
        original_review = review.read_bytes()
        old = metadata(design='ACCEPTED', execution='CLOSED', verification='PASS',
                       validation_gates=[gate(evidence='../../reviews/REVIEW_001_AUDIT/REVIEW.md')])
        old.pop('architecture_coverage')
        old_body = BODY + '\n\nOriginal acceptance revision: ' + 'a' * 40 + '.\n'
        name = 'todos/TODO_001_CACHE/TODO.md'
        path = self.write(name, document(old, old_body))
        old_bytes = path.read_bytes()
        for tool in ('tasks', 'reviews'):
            out = self.cli(tool, 'check', code=1)
            self.assertIn('ACOV-TODO-SCHEMA', out)
            self.assertIn('TODO_001', out)
        migrated = dict(old, architecture_coverage={
            'impact': 'UNASSESSED', 'mechanisms': [], 'result': 'NOT_RUN',
            'legacy': {'baseline_commit': 'b' * 40, 'reason': 'Closed in fixture baseline before P7'}})
        self.write(name, document(migrated, old_body))
        self.cli('tasks', 'index')
        self.index('reviews')
        self.checks()
        self.assertIn('ACOV-TODO-LEGACY', self.cli('tasks', 'check'))
        restored = Markdown(path.read_text(encoding='utf-8')).metadata()
        restored.pop('architecture_coverage')
        self.assertEqual(restored, old)
        self.assertEqual(document(restored, old_body).encode(), old_bytes)
        self.assertEqual(review.read_bytes(), original_review)
        # A retained legacy exemption is invalid on reopening.
        migrated['execution'] = 'IMPLEMENTED'
        self.write(name, document(migrated, old_body))
        for tool in ('tasks', 'reviews'):
            out = self.cli(tool, 'check', code=1)
            self.assertIn('ACOV-TODO-SCHEMA', out)
            self.assertIn('TODO_001', out)
        self.assertEqual(review.read_bytes(), original_review)

    def test_audit_markdown_usage_and_definitions(self):
        md = Markdown('[`a]b`](real.md)\n`[x](missing.md)`\n[x]`code`(missing.md)\n'
                      '[Label][REF]\n[Ref][]\n[ref]\n![image][ref]\n'
                      '[Ref]: result.md\n[unused]: unused.md\n')
        self.assertEqual(list(md.link_uses()), [(1, 'real.md'), (4, 'result.md'),
                                               (5, 'result.md'), (6, 'result.md')])
        self.assertEqual(list(md.destinations())[-2:], [(8, 'result.md'), (9, 'unused.md')])
        original = (self.root / 'AGENTS.md').read_text(encoding='utf-8')
        self.write('AGENTS.md', original + '\n[`missing`](missing.md)\n')
        self.assertIn('missing target', self.cli('docs', 'check', code=1))
        self.write('AGENTS.md', original + '\n`[x](missing.md)`\n[x]`code`(missing.md)\n')
        self.cli('docs', 'check')

    def test_audit_reference_and_code_label_evidence_integrity(self):
        run = self.parent / 'journal' / 'RUN_001'
        run.mkdir(parents=True)
        raw = run / 'log.txt'
        raw.write_bytes(b'yes')
        (run / 'run.json').write_text(json.dumps({'run_id': 'RUN_001',
            'artifacts': [artifact('log.txt', b'yes')]}), encoding='utf-8')
        for domain, rid, base in [('tasks', 'TODO_001', 'todos/TODO_001_CACHE'),
                                  ('reviews', 'REVIEW_001', 'reviews/REVIEW_001_AUDIT')]:
            for label in ('[Result](result.md)', '[`result`](result.md)', '[Result][ReF]'):
                with self.subTest(domain=domain, label=label):
                    body = ('\n## Evidence\n\n' + label + '\n\n[unused]: unused.md\n'
                            '\n## Notes\n\n[ref]: result.md\n')
                    if domain == 'tasks':
                        self.task(body=BODY + body)
                    else:
                        self.review(body=REVIEW_BODY + body)
                    self.write(base + '/result.md', '# Result\n' + locator_section({'runs': [run_locator()]}))
                    self.write(base + '/unused.md', '# Unused\n' + locator_section({'runs': [run_locator('unrelated')]}))
                    mapping = self.root / 'evidence.local.json'
                    mapping.unlink(missing_ok=True)
                    self.assertIn('storage not configured', self.cli(domain, 'evidence', rid, '--hash', code=2))
                    self.write('evidence.local.json', json.dumps({'storages': {'experiment_journal': str(run.parent)}}))
                    raw.write_bytes(b'yes')
                    self.assertIn('SHA-256 verified', self.cli(domain, 'evidence', rid, '--hash'))
                    raw.write_bytes(b'bad')
                    self.assertIn('SHA-256', self.cli(domain, 'evidence', rid, '--hash', code=1))
                    raw.unlink()
                    self.cli(domain, 'evidence', rid, '--hash', code=1)
                    raw.write_bytes(b'yes')
        # Search uses actual reference usage, not an unused declaration.
        self.assertIn('result.md', self.cli('tasks', 'search', 'result'))
        self.assertNotIn('unused.md', self.cli('tasks', 'search', 'unused'))

    def test_audit_typed_finding_reference_scope(self):
        from test_reviews import finding
        first = finding().replace('Actual test.', 'Actual.\n#### Measurements\n**Run**: [`first`][proof]')
        first = first.replace('Bounded delay.', '[excluded](second.md)')
        second = finding('F002').replace('**Evidence:** Actual test.', '**Evidence:** [second](second.md)')
        self.review(body=BASE + '\n## Findings\n\n' + first + second + END + '\n## Notes\n\n[proof]: first.md\n')
        base = 'reviews/REVIEW_001_AUDIT/'
        self.write(base + 'first.md', '# First\n' + locator_section({'runs': [run_locator('first_journal')]}))
        self.write(base + 'second.md', '# Second\n' + locator_section({'runs': [run_locator('second_journal')]}))
        self.review('REVIEW_002', body=REVIEW_BODY + section('Previous Findings Reassessment',
                    {'REVIEW_001/F001': {'result': 'FIXED', 'evidence': 'REVIEW_001/F001'}}),
                    previous_reviews=['REVIEW_001'])
        out = self.cli('reviews', 'evidence', 'REVIEW_002', '--hash', code=2)
        self.assertIn('first_journal: storage not configured', out)
        self.assertNotIn('second_journal: storage not configured', out)

    def assert_run_chain(self, tool, rid, base):
        self.write(base + '/result.md', '# Result\n' + locator_section({'runs': [run_locator()]}))
        self.index(tool)
        self.checks()
        args = (tool, 'evidence', rid, '--hash')
        self.assertIn('storage not configured', self.cli(*args, code=2))
        run = self.parent / 'journal' / 'RUN_001'
        run.mkdir(parents=True)
        raw = run / 'actual.bin'
        raw.write_bytes(b'good')
        (run / 'run.json').write_text(json.dumps({'run_id': run.name,
            'artifacts': [artifact(raw.name, b'good')]}), encoding='utf-8')
        self.write('evidence.local.json', json.dumps({'storages': {'experiment_journal': str(run.parent)}}))
        self.assertIn('SHA-256 verified', self.cli(*args))
        raw.write_bytes(b'evil')
        self.assertIn('SHA-256', self.cli(*args, code=1))

    def test_recheck_field_scope(self):
        from evidence_support import compact_links
        md = Markdown('## Findings\n**Evidence:** [legacy](old.md)\n'
                      '### F001 — One\n**Evidence:** [first](a.md)\n'
                      '#### Details\n**Run:** [next](b.md)\n**Impact**: [ignored](no.md)\n'
                      '### F002 — Two\n**Evidence**: [other](c.md)\n## Notes\n[x](no.md)')
        self.assertEqual(compact_links(md), ['old.md', 'a.md', 'b.md', 'c.md'])
        self.assertEqual(compact_links(md, 'F001'), ['a.md', 'b.md'])
        self.assertEqual(compact_links(md, 'F002'), ['c.md'])

    def test_recheck_definition_prefix(self):
        self.task(body=BODY + '\n## Evidence\n\n[tag]: result.md [log](result.md)\n')
        self.assert_run_chain('tasks', 'TODO_001', 'todos/TODO_001_CACHE')

    def test_recheck_finding_continuation(self):
        self.review(body=REVIEW_BODY.replace('Actual test.', 'Actual test.\n\n**Run:** [log](result.md)'))
        self.assert_run_chain('reviews', 'REVIEW_001', 'reviews/REVIEW_001_AUDIT')

    def test_recheck_link_boundaries(self):
        for title in ('', ' "title"', " 'title'", ' (title)', ' "[example](ignored.md)"'):
            md = Markdown('[tag]: <a b.md>' + title + '\n\n[tag]')
            self.assertEqual(list(md.link_uses()), [(3, '<a b.md>')])
        for line in ('[tag]: a.md [log](b.md)', '[tag]: a.md [log][ref]',
                     '[](b.md)', '[][ref]', '[unfinished](a.md [log](b.md)'):
            with self.subTest(line=line):
                md = Markdown(line + '\n\n[ref]: b.md')
                self.assertEqual(list(md.link_uses()), [(1, 'b.md')])
        self.assertEqual(list(Markdown('[run](run(1).md) [v](<run (2).md>)').link_uses()),
                         [(1, 'run(1).md'), (1, '<run (2).md>')])
        self.assertEqual(list(Markdown('![](img.md) [x](a.md "[y](b.md)")').link_uses()), [(1, 'a.md')])

    def test_recheck_overlapping_criteria(self):
        body = BODY.replace('- AC-01: no data loss.', '[all](criteria.md) and [section](criteria.md#acceptance-criteria)')
        self.task(body=body, design='ACCEPTED', execution='IMPLEMENTED')
        path = 'todos/TODO_001_CACHE/criteria.md'
        content = '# Criteria\n\n## Acceptance Criteria\n\n- AC-01: ok.\n'
        self.write(path, content)
        self.cli('tasks', 'index')
        self.checks()
        self.write(path, content + '- AC-01: duplicate.\n')
        self.assertIn('unique local AC', self.cli('tasks', 'index', code=1))
        self.write(path, content)
        self.write('todos/TODO_001_CACHE/other.md', content)
        self.task(body=body.replace('[all](criteria.md)', '[all](other.md)'), design='ACCEPTED', execution='IMPLEMENTED')
        self.assertIn('unique local AC', self.cli('tasks', 'index', code=1))

    def test_third_iar_link_token_boundaries(self):
        cases = [
            ('[Log](<result`v1`.md>)', ['<result`v1`.md>']),
            ('[Log](result`v1`.md)', ['result`v1`.md']),
            ('[Log](<result%60v1%60.md>)', ['<result%60v1%60.md>']),
            ('[Log](result.md "`title`") [Other](neighbor.md)', ['result.md', 'neighbor.md']),
            ('[Log](a`v.md) [Other](b`v.md)', ['a`v.md', 'b`v.md']),
            ('[Log](a`v.md) `[literal](missing.md)` [Other](b.md)', ['a`v.md', 'b.md']),
            ('[Log](a`v.md) [Other](b.md "`title`")', ['a`v.md', 'b.md']),
            ('[Log](a`v.md) <!--[hidden](missing.md)--> `code` [Other](b.md)', ['a`v.md', 'b.md']),
            ('[`code <!-- literal -->`](a`v.md) <!--[hidden](missing.md)--> [Other](b.md)', ['a`v.md', 'b.md']),
            ('[`a]b`](<result`v1`.md>)', ['<result`v1`.md>']),
            ('``[literal](<result`v1`.md>)`` [Other](b.md)', ['b.md']),
            ('[x]`code`(missing.md) ![image](<result`v1`.md>) [Other](b.md)', ['b.md']),
            ('[x][ref]\n[ref]: <result`v1`.md>\n[unused]: unused.md', ['<result`v1`.md>']),
        ]
        for source, expected in cases:
            with self.subTest(source=source):
                self.assertEqual([raw for _, raw in Markdown(source).link_uses()], expected)

    def test_comment_link_combinations(self):
        expected = [(1, 'first.md'), (1, 'last.md'), (2, '<result`v1`.md>'), (4, 'label.md')]
        for title in ('"`<!--` [fake](hidden.md)"', "'<!-- [fake](hidden.md)'",
                      '(<!-- literal -->)'):
            with self.subTest(title=title):
                source = (
                    f'[First](first.md {title}) <!-- [fake](hidden.md) --> '
                    '`[fake](hidden.md)` ![image](image.md "<!--") [Last](last.md)\n'
                    f'[Ref][proof] [not a link]<!-- gap -->(missing.md)\n'
                    f'[proof]: <result`v1`.md> {title} <!-- trailing -->\n'
                    '[A<!-- ] [fake](hidden.md) -->label](label.md)\n'
                    '<!--\n[hidden](hidden.md)\n--> ## Real section\n'
                )
                md = Markdown(source)
                self.assertEqual(list(md.link_uses()), expected)
                self.assertEqual(list(md.reference_definitions()), [(3, 'proof', '<result`v1`.md>')])
                self.assertEqual(md.anchors(), {'real-section'})
        self.assertNotIn('Accepted', dict(Markdown('- Status: Ac<!-- hidden -->cepted').visible)[1])
        for prefix in ('<!-- note -->', '<!-- a --><!-- b -->', '  <!-- note --> ',
                       '<!-- open\n-->'):
            with self.subTest(prefix=prefix):
                md = Markdown('[Forward][ref]\n' + prefix + '[ref]: actual.md')
                self.assertEqual(list(md.link_uses()), [(1, 'actual.md')])


    def test_reference_definition_and_uses_share_label_boundaries(self):
        cases = (
            ('proof <!-- note -->', 'proof <!-- note -->', 'proof'),
            ('proof', 'proof <!-- note ] -->', 'proof'),
            ('proof <!-- note -->', 'proof', 'proof'),
            ('proof `<!-- ] -->`', 'proof `<!-- ] -->`', 'proof `<!-- ] -->`'),
        )
        for use, definition, key in cases:
            with self.subTest(use=use, definition=definition):
                document = Markdown(f'[Log][{use}] [{use}][] [{use}]\n'
                                    f'[{definition}]: result.md "<!-- title"\n')
                self.assertEqual(list(document.reference_definitions()), [(2, key, 'result.md')])
                self.assertEqual(list(document.link_uses()), [(1, 'result.md')] * 3)

    def test_comment_title_preserves_evidence_integrity(self):
        storages = {}
        for storage in ('journal', 'other'):
            run = self.parent / storage / 'RUN_001'
            run.mkdir(parents=True)
            (run / 'run.json').write_text(json.dumps({'run_id': run.name,
                'artifacts': [artifact('file.bin', b'yes')]}), encoding='utf-8')
            (run / 'file.bin').write_bytes(b'yes')
            storages[storage] = str(run.parent)
        wanted = self.parent / 'journal/RUN_001/file.bin'
        neighbor = self.parent / 'other/RUN_001/file.bin'
        for tool, rid, base in [('tasks', 'TODO_001', 'todos/TODO_001_CACHE'),
                                ('reviews', 'REVIEW_001', 'reviews/REVIEW_001_AUDIT')]:
            result = self.write(base + '/result.md', '# Result\n' + locator_section({'runs': [run_locator('journal')]}))
            self.write(base + '/other.md', '# Other\n' + locator_section({'runs': [run_locator('other')]}))
            inline = '[Log](result.md "`<!--`")'
            reference = '[Log][proof <!-- note -->]\n[proof <!-- note -->]: result.md "<!-- title"'
            for form, mixed in ((inline, False), (inline, True), (reference, True)):
                with self.subTest(tool=tool, mixed=mixed, form=form):
                    links = ('[Neighbor](other.md)\n' if mixed else '') + form
                    if tool == 'tasks':
                        self.task(body=BODY + '\n## Evidence\n' + links)
                    else:
                        self.review(body=REVIEW_BODY.replace('Actual test.', links))
                    self.index(tool)
                    self.checks()
                    args = (tool, 'evidence', rid, '--hash')
                    self.write('evidence.local.json', json.dumps({'storages': {'other': storages['other']}}))
                    self.assertIn('journal: storage not configured', self.cli(*args, code=2))
                    self.write('evidence.local.json', json.dumps({'storages': storages}))
                    wanted.write_bytes(b'bad')
                    out = self.cli(*args, code=1)
                    self.assertIn(str(wanted) + ': SHA-256 or streamed size mismatch', out)
                    self.assertEqual(str(neighbor) + ': SHA-256 verified' in out, mixed)
                    wanted.write_bytes(b'yes')
                    out = self.cli(*args)
                    self.assertIn(str(wanted) + ': SHA-256 verified', out)
                    self.assertEqual(str(neighbor) + ': SHA-256 verified' in out, mixed)
            result.unlink()
            self.assertIn('missing target', self.cli('docs', 'check', code=1))
            self.write(base + '/result.md', '# Result\n' + locator_section({'runs': [run_locator('journal')]}))

    def test_third_iar_evidence_destination_integrity(self):
        storages = {}
        for storage in ('journal', 'other'):
            run = self.parent / storage / 'RUN_001'
            run.mkdir(parents=True)
            (run / 'run.json').write_text(json.dumps({'run_id': run.name,
                'artifacts': [artifact('file.bin', b'yes')]}), encoding='utf-8')
            (run / 'file.bin').write_bytes(b'yes')
            storages[storage] = str(run.parent)
        raw = self.parent / 'journal/RUN_001/file.bin'
        for tool, rid, base in [('tasks', 'TODO_001', 'todos/TODO_001_CACHE'),
                                ('reviews', 'REVIEW_001', 'reviews/REVIEW_001_AUDIT')]:
            result = self.write(base + '/result`v1`.md', '# Result\n' + locator_section({'runs': [run_locator('journal')]}))
            self.write(base + '/neighbor.md', '# Neighbor\n' + locator_section({'runs': [run_locator('other')]}))
            args = (tool, 'evidence', rid, '--hash')
            for spelling in ('<result`v1`.md>', '<result%60v1%60.md>'):
                for mixed in (False, True):
                    with self.subTest(tool=tool, spelling=spelling, mixed=mixed):
                        links = '[Log](' + spelling + ')' + (' [Other](neighbor.md)' if mixed else '')
                        if tool == 'tasks':
                            self.task(body=BODY + '\n## Evidence\n\n' + links)
                        else:
                            self.review(body=REVIEW_BODY.replace('Actual test.', links))
                        self.index(tool)
                        self.checks()
                        (self.root / 'evidence.local.json').unlink(missing_ok=True)
                        out = self.cli(*args, code=2)
                        self.assertIn('journal: storage not configured', out)
                        self.assertEqual('other: storage not configured' in out, mixed)
                        self.write('evidence.local.json', json.dumps({'storages': storages}))
                        raw.write_bytes(b'yes')
                        out = self.cli(*args)
                        self.assertIn(str(raw) + ': SHA-256 verified', out)
                        other = str(self.parent / 'other/RUN_001/file.bin')
                        self.assertEqual(other + ': SHA-256 verified' in out, mixed)
                        raw.write_bytes(b'bad')
                        out = self.cli(*args, code=1)
                        self.assertIn(str(raw) + ': SHA-256 or streamed size mismatch', out)
                        self.assertEqual(other + ': SHA-256 verified' in out, mixed)
                        raw.unlink()
                        self.assertIn(str(raw), self.cli(*args, code=1))
                        raw.write_bytes(b'yes')
            content = result.read_bytes()
            result.unlink()
            self.assertIn('missing target', self.cli('docs', 'check', code=1))
            result.write_bytes(content)

    def test_third_iar_same_file_criteria(self):
        detail = '\n## Criteria detail\n\n- AC-01: actual.\n'
        body = BODY.replace('- AC-01: no data loss.', '[Details](#criteria-detail)') + detail
        self.task(body=body, design='ACCEPTED', execution='IMPLEMENTED')
        self.cli('tasks', 'index')
        self.checks()
        # Local and anchor scopes overlap, but physical definition is unique.
        overlap = BODY.replace('- AC-01: no data loss.', '- AC-01: actual.\n\n[Same](#acceptance-criteria)')
        self.task(body=overlap, design='ACCEPTED', execution='IMPLEMENTED')
        self.cli('tasks', 'index')
        self.task(body=body.replace('[Details]', '- AC-01: local.\n\n[Details]'),
                  design='ACCEPTED', execution='IMPLEMENTED')
        self.assertIn('unique local AC', self.cli('tasks', 'index', code=1))

    def test_third_iar_shared_finding_scope(self):
        from test_reviews import finding
        first = finding().replace('Actual test.', '[Selected](selected.md)')
        second = finding('F002').replace('Actual test.', '[Sibling](sibling.md)')
        self.review(body=BASE + '\n## Findings\n\n' + first + second + END +
                    '\n## Evidence\n\n[Shared](shared.md)\n' +
                    locator_section({'runs': [run_locator('record_locator')]}))
        for name, storage in [('selected', 'selected'), ('sibling', 'sibling'), ('shared', 'record_link')]:
            self.write('reviews/REVIEW_001_AUDIT/' + name + '.md',
                       '# Result\n' + locator_section({'runs': [run_locator(storage)]}))
        self.review('REVIEW_002', body=REVIEW_BODY + section('Previous Findings Reassessment',
                    {'REVIEW_001/F001': {'result': 'FIXED', 'evidence': 'REVIEW_001/F001'}}),
                    previous_reviews=['REVIEW_001'])
        out = self.cli('reviews', 'evidence', 'REVIEW_002', '--hash', code=2)
        for storage in ('record_locator', 'record_link', 'selected'):
            self.assertIn(storage + ': storage not configured', out)
        self.assertNotIn('sibling: storage not configured', out)

    def test_finding_scope_survives_transitive_backlinks(self):
        from test_reviews import finding
        base = 'reviews/REVIEW_001_AUDIT/'
        first = finding().replace('Actual test.', '[Selected](selected.md)')
        second = finding('F002').replace('Actual test.', '[Sibling](sibling.md)')
        self.review(body=BASE + '\n## Findings\n\n' + first + second + END)
        self.write(base + 'sibling.md', '# Sibling\n' + locator_section({'runs': [run_locator('sibling')]}))
        self.write(base + 'selected.md', '# Selected\n## Evidence\n[Hop](hop.md)\n')
        self.write(base + 'hop.md', '# Hop\n' + locator_section({'runs': [run_locator('selected')]}) +
                   '\n## Evidence\n[Back](REVIEW.md#f001-defect) [Cycle](selected.md)\n')
        body = REVIEW_BODY + section('Previous Findings Reassessment',
                    {'REVIEW_001/F001': {'result': 'FIXED', 'evidence': 'REVIEW_001/F001'}})
        self.review('REVIEW_002', body=body, previous_reviews=['REVIEW_001'])
        run = self.parent / 'selected' / 'RUN_001'
        run.mkdir(parents=True)
        path = run / 'file.bin'
        path.write_bytes(b'yes')
        (run / 'run.json').write_text(json.dumps({'run_id': run.name,
            'artifacts': [artifact(path.name, b'yes')]}), encoding='utf-8')
        self.write('evidence.local.json', json.dumps({'storages': {'selected': str(run.parent)}}))
        self.index('reviews')
        out = self.cli('reviews', 'evidence', 'REVIEW_002', '--hash')
        self.assertEqual(out.count(str(path) + ': SHA-256 verified'), 1)
        self.assertNotIn('sibling: storage not configured', out)
        # A separate whole-record route still opts into the other finding.
        body += '\n## Evidence\n[Full](../REVIEW_001_AUDIT/REVIEW.md)\n'
        self.review('REVIEW_002', body=body, previous_reviews=['REVIEW_001'])
        out = self.cli('reviews', 'evidence', 'REVIEW_002', '--hash', code=2)
        self.assertIn('sibling: storage not configured', out)
        self.assertEqual(out.count(str(path) + ': SHA-256 verified'), 1)

    def test_audit_validation_only_discovery(self):
        # Nothing else reaches this result. Removing Validation from the
        # discovery source list must fail this test (IAR mutation F008).
        raw = self.write('todos/TODO_001_CACHE/actual.bin', b'actual')
        self.task(body=BODY + '\n## Validation\n\n[Only here][proof]\n\n## Notes\n\n[proof]: result.md\n')
        self.write('todos/TODO_001_CACHE/result.md', '# Result\n' +
                   locator_section({'runs': [run_locator()]}))
        self.assertIn('storage not configured', self.cli('tasks', 'evidence', 'TODO_001', '--hash', code=2))
        run = self.parent / 'journal' / 'RUN_001'
        run.mkdir(parents=True)
        (run / 'actual.bin').write_bytes(raw.read_bytes())
        (run / 'run.json').write_text(json.dumps({'run_id': 'RUN_001', 'artifacts': [artifact('actual.bin', raw.read_bytes())]}))
        self.write('evidence.local.json', json.dumps({'storages': {'experiment_journal': str(run.parent)}}))
        self.assertIn('SHA-256 verified', self.cli('tasks', 'evidence', 'TODO_001', '--hash'))
        (run / 'actual.bin').unlink()
        self.cli('tasks', 'evidence', 'TODO_001', '--hash', code=1)

    def test_audit_preflight_new_evidence(self):
        review_args = ('--type', 'CODE_REVIEW', '--reviewer', 'agent', '--mode', 'INDEPENDENT',
                       '--repository', 'fixture', '--commit', 'a' * 40, '--checkout', 'CLEAN', '--contracts', 'Contract')
        for tool, option, extra in [('tasks', '--description', ()), ('reviews', '--scope', review_args)]:
            for text in ('Actual.' + locator_section({'local': [{'path': '../escape'}]}),
                         'Actual.\n\n## Evidence\n\n[`missing`](missing.md)\n',
                         'Actual.' + locator_section({'local': [{'path': 'missing.bin'}]})):
                before = self.snapshot()
                self.cli(tool, 'new', 'New record', *extra, option, text, code=2)
                self.assertEqual(before, self.snapshot())
            # Valid offline locators are allowed, with no fabricated verification.
            out = self.cli(tool, 'new', 'New record', *extra, option,
                           'Actual.' + locator_section({'runs': [run_locator()]}))
            self.assertIn(('TODO' if tool == 'tasks' else 'REVIEW') + '_001 created', out)
            self.index(tool)
        self.checks()
        self.cli('tasks', 'evidence', 'TODO_001', '--hash', code=2)
        self.cli('reviews', 'evidence', 'REVIEW_001', '--hash', code=2)

    def test_audit_retraction_requires_linked_evidence(self):
        disposition = {'disposition': 'RETRACTED', 'reason': 'Rechecked'}
        r = self.review(body=REVIEW_BODY + section('Finding Triage', {'F001': disposition}))
        for tool in ('reviews', 'tasks'):
            self.assertIn('RETRACTED requires evidence', self.cli(tool, 'check', code=1))
        self.assertIn('RETRACTED requires evidence', self.cli('reviews', 'triage', code=1))
        self.review(body=REVIEW_BODY + section('Finding Triage', {'F001': dict(disposition, evidence='missing.md')}))
        self.cli('reviews', 'index', code=1)
        self.review(body=REVIEW_BODY + section('Finding Triage', {'F001': dict(disposition, evidence='proof.md')}))
        self.write(r.parent.relative_to(self.root) / 'proof.md', '# Retraction proof\n' + locator_section({'runs': [run_locator()]}))
        self.index('reviews')
        self.checks()
        self.assertIn('COMPLETE', (self.root / 'REVIEW_INVENTORY.md').read_text())
        self.assertIn('RED', self.cli('reviews', 'show', 'REVIEW_001'))
        self.assertIn('storage not configured', self.cli('reviews', 'evidence', 'REVIEW_001', '--hash', code=2))
        # A linked, identifiable in-record rationale is also allowed.
        self.review(body=REVIEW_BODY + section('Finding Triage', {'F001': dict(disposition, evidence='#retraction-proof')}) +
                    '\n## Retraction proof\n\nObserved the contrary result in test run 7.\n')
        self.index('reviews')
        self.checks()

    def test_audit_complete_requires_structured_or_explicit_none(self):
        for prose in ('TBD', 'A reproducible blocking failure was found.'):
            self.review(body=BASE + '\n## Findings\n\n' + prose + END, verdict='GREEN')
            self.assertIn('explicit no findings', self.cli('reviews', 'index', code=1))
        self.review(body=BASE + '\n## Findings\n\nNo findings established.\n' + END, verdict='GREEN')
        self.index('reviews')
        self.checks()
        # Preserve unstructured historical material, with explicit incomplete coverage.
        self.review(body=BASE + '\n## Findings\n\nOriginal prose finding.\n' + END +
                    '\n## Import Limitations\n\nOriginal exact target unknown.\n',
                    imported_from={'source': 'legacy report', 'original_id': 'old', 'original_date': None,
                                   'limitations': ['Unknown target']},
                    target={'repository': 'fixture', 'commit': None, 'checkout': 'UNKNOWN'})
        self.index('reviews')
        self.assertIn('Structured findings only; original coverage not verified', (self.root / 'REVIEW_INVENTORY.md').read_text())
        self.checks()

    def test_audit_direct_gate_matrix(self):
        from task_model import TaskStore
        ev = '../../reviews/REVIEW_001_AUDIT/REVIEW.md'
        mapping = {'GREEN': 'PASS', 'RED': 'FAIL', 'INCONCLUSIVE': 'INCONCLUSIVE', 'NOT_ISSUED': 'NOT_RUN'}
        for verdict, expected in mapping.items():
            self.review(body=BASE if verdict == 'NOT_ISSUED' else REVIEW_BODY,
                        status='IN_PROGRESS' if verdict == 'NOT_ISSUED' else 'COMPLETE', verdict=verdict)
            for result in mapping.values():
                with self.subTest(verdict=verdict, result=result):
                    self.task(design='ACCEPTED', execution='IMPLEMENTED', verification=result,
                              validation_gates=[dict(gate(result, evidence=ev), evidence=ev)])
                    errors = TaskStore(self.root).diagnostics.messages('ERROR')
                    self.assertEqual(not errors, result == expected, errors)
        # Both production CLI entry points enforce the common matrix.
        self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='INCONCLUSIVE',
                  validation_gates=[gate('INCONCLUSIVE', evidence=ev)])
        for tool in ('tasks', 'reviews'):
            self.assertIn('incompatible review gate', self.cli(tool, 'check', code=1))

    def test_audit_linked_ac_definitions(self):
        body = BODY.replace('- AC-01: no data loss.', '[Detailed criteria](criteria.md#acceptance-criteria)')
        self.task(body=body, design='ACCEPTED', execution='IMPLEMENTED')
        criteria = 'todos/TODO_001_CACHE/criteria.md'
        self.write(criteria, '# Criteria\n\n## Acceptance Criteria\n\n- AC-01: no data loss.\n\n## Unrelated\n\n- AC-01: unrelated.\n')
        self.cli('tasks', 'index')
        self.checks()
        self.task(body=body.replace('[Detailed criteria]', '- AC-01: local.\n\n[Detailed criteria]'),
                  design='ACCEPTED', execution='IMPLEMENTED')
        self.assertIn('unique local AC', self.cli('tasks', 'index', code=1))
        self.task(body=body, design='ACCEPTED', execution='IMPLEMENTED')
        self.write(criteria, '# Criteria\n\n## Acceptance Criteria\n\nNo definitions.\n')
        self.assertIn('unique local AC', self.cli('tasks', 'index', code=1))
        self.write(criteria, '# Criteria\n\n## Acceptance Criteria\n\n- AC-01: actual.\n- AC-01: duplicate.\n')
        self.assertIn('unique local AC', self.cli('tasks', 'index', code=1))

    def test_audit_compact_evidence_symlink(self):
        p = self.task(body=BODY + '\n## Evidence\n\n[Alias](alias.md)\n')
        real = self.write(p.parent.relative_to(self.root) / 'real.md', '# Evidence\n')
        (p.parent / 'alias.md').symlink_to(real.name)
        for tool in ('tasks', 'reviews'):
            self.assertIn('symlink', self.cli(tool, 'check', code=1))
        self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='PASS',
                  validation_gates=[gate(evidence='alias.md')])
        self.assertIn('symlink', self.cli('tasks', 'index', code=1))
        self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='PASS',
                  validation_gates=[gate(evidence='real.md')])
        self.cli('tasks', 'index')
        self.cli('tasks', 'evidence', 'TODO_001', '--hash')

    def test_audit_indirect_invalidation_diagnostic(self):
        r = self.review(body=REVIEW_BODY + addendum(), verdict='GREEN')
        ev = '../../reviews/REVIEW_001_AUDIT/REVIEW.md'
        self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='PASS',
                  validation_gates=[gate(evidence='result.md')])
        self.write('todos/TODO_001_CACHE/result.md', '# Result\n\n## Evidence\n\n[Review](' + ev + ')\n')
        self.assertIn('indirect evidence references invalidated', self.cli('tasks', 'index'))
        self.index('reviews')
        self.assertIn('confirm independent acceptance basis', self.cli('reviews', 'check'))
        self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='PASS', validation_gates=[gate(evidence=ev)])
        self.assertIn('cannot establish new PASS', self.cli('tasks', 'check', code=1))
        self.assertIn('GREEN', r.read_text())


if __name__ == '__main__':
    unittest.main()
