"""P4 REVIEW structural and CLI regressions on temporary repositories."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'starter/tools'))
from common import ContractError, atomic_create, atomic_replace
from markdown_support import Markdown
from record_support import Record
from review_model import inventory, parse_review
from task_model import TaskStore


def metadata(rid='REVIEW_001', **updates):
    m = dict(id=rid, title='Cache audit', type='CODE_REVIEW', status='COMPLETE', verdict='RED',
             reviewer='agent', review_mode='INDEPENDENT', created='2026-12-15', updated='2026-12-15',
             target=dict(repository='project', commit='a' * 40, checkout='CLEAN'))
    m.update(updates)
    return m


def block(obj):
    return '```json\n' + json.dumps(obj, ensure_ascii=False) + '\n```\n'


def finding(fid='F001', **updates):
    m = dict(id=fid, severity='HIGH', confidence='VERIFIED', type='DEFECT', origin='PRE_EXISTING', acceptance_blocking=True)
    m.update(updates)
    return f'### {fid} — Defect\n\n' + block(m) + '\n**Location:** Cache.\n**Governing Contract:** No data loss.\n**Failure Scenario:** Timeout.\n**Impact:** Delayed work.\n**Evidence:** Actual test.\n**Acceptance Criteria:** Bounded delay.\n'


BASE = '## Scope\n\nCache.\n\n## Governing Contracts\n\nCache contract.\n'
END = '\n## Assessment\n\nScoped assessment.\n\n## Limitations\n\nNo further coverage.\n'
BODY = BASE + '\n## Findings\n\n' + finding() + END


def document(m, body):
    return '# Review\n\n## Metadata\n\n' + block(m) + '\n' + body + '\n'


def section(name, obj):
    return '\n## ' + name + '\n\n' + block(obj)


def addendum(affected='VERDICT', evidence='#findings', **updates):
    m = dict(id='A001', date='2026-12-15', author='agent', affected=affected, effect='INVALIDATED', evidence=evidence)
    m.update(updates)
    return '\n## Addenda\n\n### A001 — Correction\n\n' + block(m) + '\nReasoned correction.\n'


def parsed(m, body=BODY, archived=False):
    return parse_review(Record(m['id'], Path('REVIEW.md'), archived, m), Markdown(document(m, body)))


class SchemaTest(unittest.TestCase):
    def test_metadata_status_and_target(self):
        parsed(metadata())
        parsed(metadata(status='IN_PROGRESS', verdict='NOT_ISSUED'), BASE)
        for change in ({'status': 'COMPLETE', 'verdict': 'NOT_ISSUED'}, {'status': 'BLOCKED', 'verdict': 'NOT_ISSUED'},
                       {'status': 'CANCELLED', 'verdict': 'NOT_ISSUED'}, {'review_mode': []}, {'reviewer': None},
                       {'created': '2026-02-29'}, {'updated': '2025-01-01'}, {'type': 'AUDIT'}, {'title': 'x\ny'},
                       {'target': {'repository': 'project', 'commit': 'abc', 'checkout': 'CLEAN'}},
                       {'target': {'repository': 'project', 'commit': 'a' * 40, 'checkout': 'DIRTY'}},
                       {'base': {'commit': 'b' * 40}}, {'previous_reviews': ['REVIEW_001'] * 2}, {'extra': 1}):
            with self.subTest(change=change), self.assertRaises(ContractError):
                parsed(metadata(**change))
        parsed(metadata(status='BLOCKED', verdict='NOT_ISSUED', blockers=[{'reason': 'waiting', 'since': '2026-12-15'}]), BASE)
        parsed(metadata(status='CANCELLED', verdict='NOT_ISSUED', cancellation_reason='owner'), BASE, archived=True)
        with self.assertRaises(ContractError):
            parsed(metadata(status='IN_PROGRESS', verdict='NOT_ISSUED'), BASE, archived=True)

    def test_historical_import_requires_explicit_limits(self):
        imported = dict(source='external report', original_id=None, original_date=None, limitations=['Old report missing provenance'])
        m = metadata(reviewer=None, target=dict(repository=None, commit=None, checkout='UNKNOWN'), imported_from=imported, type='IMPLEMENTATION_ENGINEERING_AUDIT')
        b = BASE + '\n## Findings\n\n' + finding(severity=None, confidence=None, acceptance_blocking=None) + END
        with self.assertRaises(ContractError):
            parsed(m, b)
        info = parsed(m, b + '\n## Import Limitations\n\nOriginal revision and coverage unknown.\n', archived=True)
        self.assertTrue(info.incomplete)
        self.assertIsNone(info.findings['F001']['confidence'])
        self.assertEqual(m['verdict'], 'RED')
        unknown = dict(m, status=None, verdict=None)
        self.assertTrue(parsed(unknown, b + '\n## Import Limitations\n\nOriginal status and verdict unknown.\n').incomplete)
        with self.assertRaises(ContractError):
            parsed(metadata(), b)

    def test_findings_and_addenda(self):
        for bad in (BODY.replace('**Location:** Cache.', ''), BODY.replace('**Impact:** Delayed work.', '**Impact:**'),
                    BODY.replace('"id": "F001"', '"id": "F002"'), BODY.replace('"acceptance_blocking": true', '"acceptance_blocking": 1'),
                    BODY.replace('### F001 — Defect\n\n', '### F001 — Defect\n\nUnexpected introduction.\n'),
                    BASE + '\n## Findings\n\n' + finding() + finding() + END,
                    BODY + addendum(affected='F999'), BODY + addendum(effect='FIXED')):
            with self.subTest(bad=bad), self.assertRaises(ContractError):
                parsed(metadata(), bad)
        self.assertFalse(parsed(metadata(), BODY + addendum(affected='F001')).invalidated)
        self.assertTrue(parsed(metadata(), BODY + addendum()).invalidated)

    def test_audit_coverage_and_no_findings(self):
        m = metadata(type='IMPLEMENTATION_ENGINEERING_AUDIT', verdict='INCONCLUSIVE')
        table = '\n## Audit Coverage\n\n| Direction | Method / scope | Status | Evidence / limitations |\n| --- | --- | --- | --- |\n| Timing | Source review | PARTIAL | Hardware unavailable |\n'
        self.assertEqual(parsed(m, BASE + '\n## Findings\n\nNo findings established.\n' + END + table).triage_state(), 'NOT_REQUIRED')
        for body in (BODY, BODY + table.replace('PARTIAL', 'PASS')):
            with self.assertRaises(ContractError):
                parsed(m, body)

    def test_triage_states_and_conditions(self):
        self.assertEqual(parsed(metadata()).triage_state(), 'NOT_STARTED')
        for disposition, expected in [('DEFERRED', 'PARTIAL'), ('DISPUTED', 'PARTIAL'), ('NO_ACTION', 'COMPLETE'), ('RETRACTED', 'COMPLETE')]:
            item = {'disposition': disposition, 'reason': 'Actual rationale'}
            if disposition == 'RETRACTED':
                item['evidence'] = 'result.md'
            self.assertEqual(parsed(metadata(), BODY + section('Finding Triage', {'F001': item})).triage_state(), expected)
        for obj in ({'F999': {'disposition': 'PENDING'}}, {'F001': {'disposition': 'TRACKED'}},
                    {'F001': {'disposition': 'NO_ACTION'}}, {'F001': {'disposition': 'PENDING', 'todos': ['TODO_001']}}):
            with self.subTest(obj=obj), self.assertRaises(ContractError):
                parsed(metadata(), BODY + section('Finding Triage', obj))


class StoreTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / 'проект with spaces'
        shutil.copytree(ROOT / 'starter', self.root)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return path

    def review(self, rid='REVIEW_001', body=BODY, archive=False, **updates):
        return self.write(('reviews/archive/' if archive else 'reviews/') + rid + '_CACHE/REVIEW.md', document(metadata(rid, **updates), body))

    def cli(self, *args, tool='reviews'):
        env = os.environ.copy()
        env.pop('PYTHONDONTWRITEBYTECODE', None)
        return subprocess.run([sys.executable, str(self.root / f'tools/{tool}.py'), *args], cwd=self.root, text=True, capture_output=True, env=env)

    def ok(self, *args, tool='reviews'):
        result = self.cli(*args, tool=tool)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def errors(self):
        return TaskStore(self.root).diagnostics.messages('ERROR')

    def test_activation_new_index_and_read_only(self):
        self.assertIn('not activated', self.ok('check'))
        index = self.root / 'REVIEW_INVENTORY.md'
        self.assertFalse(index.exists())
        self.ok('index')
        self.assertTrue(index.exists())
        self.ok('check')
        index.unlink()
        self.ok('new', 'Cache audit', '--type', 'CODE_REVIEW', '--reviewer', 'agent', '--mode', 'INDEPENDENT', '--repository', 'project', '--commit', 'a' * 40, '--checkout', 'CLEAN', '--scope', 'Cache', '--contracts', 'Cache contract')
        self.assertFalse(index.exists())
        self.assertEqual(self.cli('check').returncode, 1)
        self.ok('index')
        self.ok('check')
        self.assertIn('REVIEW_001 IN_PROGRESS', self.ok('pending'))
        self.assertIn('Cache contract', self.ok('show', 'REVIEW_001'))
        self.assertEqual(self.cli('show', 'REVIEW_999').returncode, 2)
        self.assertEqual(self.cli('evidence', 'REVIEW_001', '--hash').returncode, 0)
        self.assertIn('REVIEW_001', self.ok('search', 'CACHE'))
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        for args in [('check',), ('pending',), ('triage',), ('history', 'REVIEW_001'), ('search', 'cache')]:
            self.ok(*args)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_dirty_new_and_reservations(self):
        self.write('reviews/ID_RESERVATIONS.json', json.dumps({'reservations': [{'from': 50, 'to': 52, 'owner': 'agent', 'created': '2026-12-15'}]}))
        args = ('new', 'Dirty audit', '--type', 'IMPLEMENTATION_ENGINEERING_AUDIT', '--reviewer', 'agent', '--mode', 'INDEPENDENT', '--repository', 'project', '--commit', 'b' * 40, '--checkout', 'DIRTY', '--scope', 'Cache', '--reservation-owner', 'agent')
        self.assertEqual(self.cli(*args).returncode, 2)
        self.assertFalse((self.root / 'reviews/REVIEW_050_DIRTY_AUDIT').exists())
        self.write('snapshot.md', '# Actual snapshot\n\nPatch identity.\n')
        self.assertIn('REVIEW_050 created', self.ok(*args, '--snapshot-evidence', '../../snapshot.md'))
        self.assertIn('NOT_CHECKED', self.ok('show', 'REVIEW_050'))
        self.ok('index')
        self.ok('check')

    def test_branching_history_and_reassessment(self):
        self.review(archive=True)
        reassess = section('Previous Findings Reassessment', {'REVIEW_001/F001': {'result': 'STILL_PRESENT', 'finding': 'F001'}})
        self.review('REVIEW_002', previous_reviews=['REVIEW_001'], body=BODY + reassess)
        self.review('REVIEW_003', previous_reviews=['REVIEW_001'])
        self.review('REVIEW_004', previous_reviews=['REVIEW_002', 'REVIEW_003'], body=BODY + section('Previous Findings Reassessment', {'REVIEW_001/F001': {'result': 'FIXED', 'evidence': 'REVIEW_002/F001'}}))
        self.assertEqual(self.errors(), [])
        out = self.ok('history', 'REVIEW_002')
        for edge in ('REVIEW_002 previous_review REVIEW_001', 'REVIEW_003 previous_review REVIEW_001', 'REVIEW_004 previous_review REVIEW_002', 'REVIEW_004 previous_review REVIEW_003'):
            self.assertIn(edge, out)
        self.review('REVIEW_003', previous_reviews=['REVIEW_004'])
        self.assertTrue(any('cycle' in e for e in self.errors()))
        self.review('REVIEW_003', previous_reviews=['REVIEW_999'])
        self.assertTrue(any('missing referenced ID' in e for e in self.errors()))

    def test_reassessment_and_addendum_evidence(self):
        self.review()
        for item in ({'result': 'FIXED'}, {'result': 'STILL_PRESENT', 'finding': 'F999'}, {'result': 'NOT_CHECKED'}, {'result': 'FIXED', 'evidence': 'missing.md'}):
            self.review('REVIEW_002', previous_reviews=['REVIEW_001'], body=BODY + section('Previous Findings Reassessment', {'REVIEW_001/F001': item}))
            self.assertTrue(self.errors())
        self.review('REVIEW_002', body=BODY + section('Previous Findings Reassessment', {'REVIEW_001/F001': {'result': 'NOT_CHECKED', 'reason': 'not prior'}}))
        self.assertTrue(any('prior review' in e for e in self.errors()))
        self.review('REVIEW_002', body=BODY + addendum(evidence='REVIEW_001/F999'))
        self.assertTrue(any('unknown evidence finding' in e for e in self.errors()))
        self.review('REVIEW_002', body=BODY + addendum(evidence='REVIEW_001/F001'))
        self.assertEqual(self.errors(), [])

    def test_inventory_archive_import_and_crlf(self):
        self.review('REVIEW_010', title='A | cache', body=BODY + addendum())
        old = dict(source='old report', original_id=None, original_date=None, limitations=['Unknown SHA'])
        self.review('REVIEW_002', archive=True, imported_from=old, target=dict(repository='project', commit=None, checkout='UNKNOWN'), body=BODY + '\n## Import Limitations\n\nSHA unknown.\n')
        self.ok('index')
        p = self.root / 'REVIEW_INVENTORY.md'
        text = p.read_text().replace('## Generated Review Inventory', 'Manual note.\n\n## Generated Review Inventory') + '\nTail.\n'
        p.write_bytes(text.replace('\n', '\r\n').encode())
        original = p.read_bytes()
        self.review('REVIEW_010', title='New | title', body=BODY + addendum())
        self.assertEqual(self.cli('check').returncode, 1)
        self.ok('index')
        actual = p.read_bytes()
        begin = b'<!-- BEGIN GENERATED REVIEW INVENTORY -->\r\n'
        end = b'<!-- END GENERATED REVIEW INVENTORY -->'
        self.assertEqual(actual.split(begin)[0], original.split(begin)[0])
        self.assertEqual(actual.split(end)[1], original.split(end)[1])
        self.assertLess(actual.index(b'| [REVIEW_002]'), actual.index(b'| [REVIEW_010]'))
        for value in (b'reviews/archive/REVIEW_002_CACHE/REVIEW.md', b'Imported / incomplete', b'Invalidated', b'New \\| title'):
            self.assertIn(value, actual)
        self.ok('check')
        self.ok('index')
        self.assertEqual(p.read_bytes(), actual)
        p.write_bytes(actual + begin)
        self.assertEqual(self.cli('index').returncode, 1)
        self.assertEqual(p.read_bytes(), actual + begin)

    def test_index_races(self):
        path = self.review()
        store = TaskStore(self.root)
        original, replacement = inventory(store, stale=False, activate=True)
        self.assertIsNone(original)
        index = self.root / 'REVIEW_INVENTORY.md'
        index.write_text('other creator', encoding='utf-8')
        with self.assertRaises(ContractError):
            atomic_create(self.root, index, replacement, sources=store.snapshot, recheck=store.recheck)
        self.assertEqual(index.read_text(), 'other creator')
        index.unlink()
        self.ok('index')
        store = TaskStore(self.root)
        original, replacement = inventory(store, stale=False, activate=True)
        path.write_text(path.read_text() + '\nChanged text.', encoding='utf-8')
        with self.assertRaises(ContractError):
            atomic_replace(self.root, index, original, replacement, sources=store.snapshot, recheck=store.recheck)
        self.assertEqual(index.read_bytes(), original)

    def test_shared_parser_and_triage(self):
        self.review(body=BODY + section('Finding Triage', {'F001': {'disposition': 'TRACKED', 'todos': ['TODO_999']}}))
        for tool in ('tasks', 'reviews'):
            result = self.cli('check', tool=tool)
            self.assertEqual(result.returncode, 1)
            self.assertIn('missing reciprocal TODO link', result.stdout)
        self.review(body=BODY + section('Finding Triage', {'F001': {'disposition': 'DISPUTED', 'reason': 'Review needed'}}))
        self.assertIn('REVIEW_001/F001 DISPUTED', self.ok('triage'))
        self.review(body=BODY + section('Finding Triage', {'F001': {'disposition': 'NO_ACTION', 'reason': 'Actual rationale'}}))
        self.assertNotIn('REVIEW_001/F001', self.ok('triage'))
        self.review(body=BODY.replace('**Impact:** Delayed work.', ''))
        for tool in ('tasks', 'reviews'):
            result = self.cli('check', tool=tool)
            self.assertEqual(result.returncode, 1)
            self.assertIn('missing finding label Impact', result.stdout)


if __name__ == '__main__':
    unittest.main()
