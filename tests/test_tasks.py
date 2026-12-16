"""P3 TODO CLI and structural-model regressions on temporary repositories."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'starter/tools'))
from common import ContractError, atomic_replace
from task_model import TaskStore, aggregate, graph_errors, scheduling, validate_metadata


def metadata(tid='TODO_001', **updates):
    m = dict(id=tid, title='Cache', design='DRAFT', execution='OPEN', verification='NOT_RUN',
             created='2026-12-15', updated='2026-12-15')
    m.update(updates)
    # Explicit fixture assessment, independent of production defaults.
    if 'architecture_coverage' not in m:
        if m['execution'] == 'CLOSED' or (m['design'] == 'ACCEPTED' and m['execution'] in {'IN_PROGRESS', 'PARTIAL', 'IMPLEMENTED'}):
            m['architecture_coverage'] = dict(impact='NONE', mechanisms=[], result='PASS' if m['execution'] == 'CLOSED' else 'NOT_RUN', assessment='#architecture-coverage')
        else:
            m['architecture_coverage'] = dict(impact='UNASSESSED', mechanisms=[], result='NOT_RUN')
    return m


def gate(result='PASS', required=True, name='UNIT', evidence='evidence/result.md', **extra):
    g = dict(id=name, required=required, result=result)
    if result != 'NOT_RUN':
        g['evidence'] = evidence
    g.update(extra)
    return g


def document(m, body):
    if m.get('architecture_coverage', {}).get('assessment') == '#architecture-coverage' and '## Architecture Coverage' not in body:
        body += '\n\n## Architecture Coverage\n\nFixture scope: local task behavior; no architecture changes. Scoped fixture assessment.'
    return '# Record\n\n## Metadata\n\n```json\n' + json.dumps(m, ensure_ascii=False) + '\n```\n\n' + body + '\n'


BODY = '## Description\n\nActual problem.\n\n## Scope\n\nCache owner.\n\n## Acceptance Criteria\n\n- AC-01: no data loss.\n\n## Progress\n\nCompleted A; remaining B.\n\n## Result\n\nActual acceptance record and evidence.'


class SchemaTest(unittest.TestCase):
    def test_strict_metadata(self):
        validate_metadata(metadata())
        for change in ({'title': 'x\n'}, {'title': []}, {'design': []}, {'priority': None},
                       {'created': '2026-02-29'}, {'updated': '2025-01-01'}, {'ready': True},
                       {'depends_on': ['TODO_0001']}, {'depends_on': ['TODO_002'] * 2},
                       {'tags': ['a', 'a']}, {'blockers': [{'reason': 'x', 'since': 'bad'}]},
                       {'deferred': {}}, {'execution': 'CANCELLED'}, {'execution': 'SUPERSEDED'},
                       {'origin_findings': ['REVIEW_001/F0001']}, {'verification': 'PASS'},
                       {'validation_gates': [gate(required=1)]},
                       {'validation_gates': [gate('NOT_APPLICABLE')]},
                       {'validation_gates': [gate('NOT_RUN'), gate('NOT_RUN')]}):
            with self.subTest(change=change), self.assertRaises(ContractError):
                validate_metadata(metadata(**change))

    def test_aggregate_priority(self):
        def results(*values):
            return [gate(v, name=str(i)) for i, v in enumerate(values)]
        for values, expected in [((), 'NOT_RUN'), (('NOT_APPLICABLE',), 'NOT_RUN'),
                                 (('PASS', 'NOT_APPLICABLE'), 'PASS'), (('NOT_RUN',), 'NOT_RUN'),
                                 (('PASS', 'NOT_RUN'), 'PARTIAL'), (('PARTIAL', 'NOT_RUN'), 'PARTIAL'),
                                 (('PASS', 'INCONCLUSIVE'), 'INCONCLUSIVE'),
                                 (('FAIL', 'INCONCLUSIVE'), 'FAIL')]:
            self.assertEqual(aggregate(results(*values)), expected)
        self.assertEqual(aggregate([gate('PASS'), gate('FAIL', required=False, name='OPTIONAL')]), 'PASS')
        validate_metadata(metadata(design='ACCEPTED', execution='IMPLEMENTED', verification='FAIL', validation_gates=[gate('FAIL')]))
        with self.assertRaises(ContractError):
            validate_metadata(metadata(execution='CLOSED', verification='PASS', validation_gates=[gate()]))

    def test_graph_large_and_cycle(self):
        graph = {str(n): [str(n + 1)] for n in range(2500)}
        graph['2500'] = []
        self.assertEqual(graph_errors(graph), [])
        graph['2500'] = ['2499']
        self.assertTrue(any('2499 -> 2500 -> 2499' in e for e in graph_errors(graph)))


class StoreTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'проект with spaces'
        shutil.copytree(ROOT / 'starter', self.root)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return path

    def task(self, tid='TODO_001', archive=False, body=BODY, **updates):
        path = ('todos/archive/' if archive else 'todos/') + tid + '_CACHE/TODO.md'
        p = self.write(path, document(metadata(tid, **updates), body))
        self.write(str(p.relative_to(self.root).parent / 'evidence/result.md'), '# Result\n\n## Evidence\nActual result.\n')
        return p

    def review(self, *, verdict='GREEN', triage=None, invalidated=False):
        m = dict(id='REVIEW_001', title='Audit', reviewer='reviewer', status='COMPLETE', verdict=verdict,
                 type='CODE_REVIEW', review_mode='INDEPENDENT', created='2026-12-15', updated='2026-12-15',
                 target=dict(repository='project', commit='a' * 40, checkout='CLEAN'))
        body = '## Scope\nCache.\n\n## Governing Contracts\nCache contract.\n\n## Findings\n\n### F001 — Defect\n\n```json\n{"id":"F001","severity":"HIGH","confidence":"VERIFIED","type":"DEFECT","origin":"PRE_EXISTING","acceptance_blocking":true}\n```\n**Location:** Cache.\n**Governing Contract:** Cache contract.\n**Failure Scenario:** Timeout.\n**Impact:** Delayed work.\n**Evidence:** Actual result.\n**Acceptance Criteria:** Bounded delay.\n\n## Assessment\nScoped historical assessment.\n\n## Limitations\nNone known.\n'
        if triage is not None:
            body += '\n## Finding Triage\n\n```json\n' + json.dumps(triage) + '\n```\n'
        if invalidated:
            body += '\n## Addenda\n\n### A001 — Correction\n\n```json\n{"id":"A001","date":"2026-12-15","author":"reviewer","effect":"INVALIDATED","affected":"VERDICT","evidence":"#findings"}\n```\nOriginal verdict invalid.\n'
        return self.write('reviews/REVIEW_001_AUDIT/REVIEW.md', document(m, body))

    def closed(self, tid='TODO_001', **updates):
        m = dict(design='ACCEPTED', execution='CLOSED', verification='PASS', validation_gates=[gate()])
        m.update(updates)
        return self.task(tid, **m)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(self.root / 'tools/tasks.py'), *args],
                              cwd=self.root, capture_output=True, text=True)

    def assert_ok(self, *args):
        result = self.run_cli(*args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def errors(self):
        return TaskStore(self.root).diagnostics.messages('ERROR')

    def test_empty_new_index_show_search_and_read_only(self):
        self.assert_ok('check')
        out = self.assert_ok('new', 'Кэш | cache', '--description', 'Actual problem', '--slug', 'CACHE')
        self.assertIn('TODO_001 created', out)
        self.assertEqual(self.run_cli('check').returncode, 1)
        self.assert_ok('index')
        self.assert_ok('check')
        self.assertIn('TODO_001 READY [DRAFT]', self.assert_ok('ready'))
        p = self.root / 'todos/TODO_001_CACHE/TODO.md'
        p.write_text(p.read_text() + '\n[Details](DESIGN.md)\n', encoding='utf-8')
        self.write('todos/TODO_001_CACHE/DESIGN.md', '# Design\nRare detail.\n[back](TODO.md)')
        self.assertIn('DESIGN.md', self.assert_ok('search', 'RARE DETAIL'))
        self.assertIn('Actual problem', self.assert_ok('show', 'TODO_001'))
        self.assertEqual(self.run_cli('show', 'TODO_999').returncode, 2)
        self.assertEqual(self.run_cli('evidence', 'TODO_001', '--hash').returncode, 0)
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        for cmd in [('check',), ('graph',), ('ready',), ('blocked',), ('search', 'cache')]:
            self.assert_ok(*cmd)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_scheduling_and_historical_dependency(self):
        self.closed('TODO_001')
        self.closed('TODO_002', depends_on=['TODO_001'], archive=True)
        self.task('TODO_003', depends_on=['TODO_001'])
        self.task('TODO_004', execution='CANCELLED', cancellation_reason='obsolete')
        self.task('TODO_005', depends_on=['TODO_003', 'TODO_004'], blockers=[{'reason': 'lab', 'since': '2026-12-15'}], deferred={'reason': 'owner', 'since': '2026-12-15'})
        self.task('TODO_001', design='ACCEPTED', execution='IN_PROGRESS')
        store = TaskStore(self.root)
        self.assertEqual(store.diagnostics.messages('ERROR'), [])
        self.assertTrue(any('historical CLOSED' in w for w in store.diagnostics.messages('WARNING')))
        self.assertEqual(scheduling(store.records['TODO_003'].metadata, store.records)[0], 'WAITING')
        state, reasons = scheduling(store.records['TODO_005'].metadata, store.records)
        self.assertEqual(state, 'DEFERRED')
        self.assertEqual(len(reasons), 4)
        self.assert_ok('index')
        self.assertIn('todos/archive/TODO_002_CACHE/TODO.md', (self.root / 'TODO_INVENTORY.md').read_text())
        out = self.assert_ok('blocked')
        self.assertIn('TODO_004: CANCELLED', out)
        self.assertIn('external: lab', out)

    def test_cycles_and_missing_disable_readiness(self):
        self.task('TODO_001', depends_on=['TODO_002'])
        self.task('TODO_002', depends_on=['TODO_001', 'TODO_999'])
        result = self.run_cli('ready')
        self.assertEqual(result.returncode, 1)
        self.assertIn('cycle', result.stdout)
        self.assertIn('missing referenced ID', result.stdout)
        self.assertNotIn(' READY ', result.stdout)
        self.task('TODO_001', execution='SUPERSEDED', superseded_by='TODO_002')
        self.task('TODO_002', execution='SUPERSEDED', superseded_by='TODO_001')
        self.assertTrue(any('superseded_by: cycle' in e for e in self.errors()))

    def test_archive_body_and_gate_refs(self):
        self.task(archive=True)
        self.assertTrue(any('terminal' in e for e in self.errors()))
        (self.root / 'todos/archive/TODO_001_CACHE/TODO.md').unlink()
        shutil.rmtree(self.root / 'todos/archive/TODO_001_CACHE')
        self.task(body='## Description\nOnly description.', execution='IMPLEMENTED')
        self.assertTrue(any('Scope' in e for e in self.errors()))
        self.closed(validation_gates=[gate(evidence='evidence/result.md#missing')])
        self.assertTrue(any('anchor' in e for e in self.errors()))
        self.closed(validation_gates=[gate(evidence='https://example.com/log')])
        self.assertTrue(any('local compact' in e for e in self.errors()))
        self.closed(validation_gates=[gate(evidence='evidence/result.md#evidence')])
        self.assertEqual(self.errors(), [])

    def test_triage_reciprocal_and_cancelled_warning(self):
        self.review(triage={'F001': {'disposition': 'TRACKED', 'todos': ['TODO_001']}})
        self.task()
        self.assertTrue(any('reciprocal' in e for e in self.errors()))
        self.task(origin_findings=['REVIEW_001/F001'], execution='CANCELLED', cancellation_reason='owner')
        store = TaskStore(self.root)
        self.assertEqual(store.diagnostics.messages('ERROR'), [])
        self.assertTrue(any('reassess scope' in w for w in store.diagnostics.messages('WARNING')))
        self.review(triage={'F001': {'disposition': 'NO_ACTION', 'reason': 'refuted'}})
        self.assertTrue(any('reciprocal review triage' in e for e in self.errors()))

    def test_review_gate_and_invalidation(self):
        self.review(verdict='RED')
        ev = '../../reviews/REVIEW_001_AUDIT/REVIEW.md'
        self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='PASS', validation_gates=[gate(evidence=ev)])
        self.assertTrue(any('incompatible review gate' in e for e in self.errors()))
        self.review(invalidated=True)
        self.assertTrue(any('cannot establish new PASS' in e for e in self.errors()))
        self.closed(validation_gates=[gate(evidence=ev)])
        store = TaskStore(self.root)
        self.assertEqual(store.diagnostics.messages('ERROR'), [])
        self.assertTrue(any('impact review' in w for w in store.diagnostics.messages('WARNING')))

    def test_inventory_preserves_manual_and_stale_repair(self):
        self.task('TODO_010', title='A | [link](missing.md) \\')
        self.closed('TODO_002', archive=True)
        path = self.root / 'TODO_INVENTORY.md'
        text = path.read_text().replace('No tasks scheduled.', '- TODO_010 — owner order')
        original = text.replace('\n', '\r\n').encode()
        path.write_bytes(original)
        self.assertEqual(self.run_cli('check').returncode, 1)
        self.assert_ok('index')
        actual = path.read_bytes()
        begin = b'<!-- BEGIN GENERATED TODO INVENTORY -->\r\n'
        end = b'<!-- END GENERATED TODO INVENTORY -->'
        self.assertEqual(original.split(begin)[0], actual.split(begin)[0])
        self.assertEqual(original.split(end)[1], actual.split(end)[1])
        self.assertLess(actual.index(b'| [TODO_002]'), actual.index(b'| [TODO_010]'))
        self.assertIn(b'A \\|', actual)
        self.assert_ok('check')
        self.assert_ok('index')
        self.assertEqual(actual, path.read_bytes())
        path.write_bytes(actual + begin)
        before = path.read_bytes()
        self.assertEqual(self.run_cli('index').returncode, 1)
        self.assertEqual(before, path.read_bytes())

    def test_index_detects_changed_sources_and_new_record(self):
        path = self.task()
        store = TaskStore(self.root)
        original, replacement = store.inventory(stale=False)
        path.write_text(path.read_text() + '\nChanged text.', encoding='utf-8')
        with self.assertRaises(ContractError):
            atomic_replace(self.root, self.root / 'TODO_INVENTORY.md', original, replacement, sources=store.snapshot, recheck=store.recheck)
        store = TaskStore(self.root)
        original, replacement = store.inventory(stale=False)
        self.task('TODO_002')
        with self.assertRaises(ContractError):
            atomic_replace(self.root, self.root / 'TODO_INVENTORY.md', original, replacement, sources=store.snapshot, recheck=store.recheck)
        self.assertEqual((self.root / 'TODO_INVENTORY.md').read_bytes(), original)

    def test_progress_order_and_reservation(self):
        self.write('PROGRESS.md', '# Progress\n\n## History\nTODO_999 historical\n\n## Next Action\n`TODO_888`\n<!-- TODO_777 -->\n')
        self.assertTrue(any('TODO_888' in e for e in self.errors()))
        self.write('PROGRESS.md', '# Progress\n\n## History\nTODO_999 historical\n')
        self.write('todos/ID_RESERVATIONS.json', json.dumps({'reservations': [{'from': 50, 'to': 52, 'owner': 'agent', 'created': '2026-12-15'}]}))
        self.assertIn('TODO_050 created', self.assert_ok('new', 'First', '--description', 'actual', '--reservation-owner', 'agent'))
        self.assertIn('TODO_053 created', self.assert_ok('new', 'Second', '--description', 'actual'))
        self.assert_ok('index')
        p = self.root / 'TODO_INVENTORY.md'
        text = p.read_text().replace('No tasks scheduled.', '- TODO_050\n- TODO_050')
        p.write_text(text)
        self.assertEqual(self.run_cli('check').returncode, 1)


if __name__ == '__main__':
    unittest.main()
