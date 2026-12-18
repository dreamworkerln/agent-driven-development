"""P7.3 regression candidates; independent fixtures, not a result of a run."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_tasks import ROOT, BODY, metadata, gate
from task_model import TaskStore, validate_metadata
from common import ContractError
from architecture_fixture import populate, MAP, CARD


def coverage(impact='NONE', result='PASS', mechanisms=None, assessment='#architecture-coverage'):
    value = {'impact': impact, 'result': result, 'mechanisms': mechanisms or []}
    if assessment is not None:
        value['assessment'] = assessment
    return value


ASSESSMENT = '\n\n## Architecture Coverage\n\nFixture: scoped target; no architecture changes.\n'


def record_text(m, body):
    return '# Record\n\n## Metadata\n\n```json\n' + json.dumps(m) + '\n```\n\n' + body + '\n'


class TaskArchitectureTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'project'
        shutil.copytree(ROOT / 'starter', self.root)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return path

    def task(self, tid='TODO_001', body=BODY + ASSESSMENT, archived=False, omit=False, **updates):
        m = metadata(tid, **updates)
        if omit:
            m.pop('architecture_coverage', None)
        path = ('todos/archive/' if archived else 'todos/') + tid + '_CACHE/TODO.md'
        self.write(str(Path(path).parent / 'evidence/result.md'), '# Evidence\nActual scoped fixture.\n')
        return self.write(path, record_text(m, body))

    def adr(self, aid='ADR-001', status='Accepted'):
        return self.write(f'docs/adr/{aid}-cache.md', '# Decision\n\n- Status: ' + status + '\n')

    def cli(self, *args, expected=0):
        out = subprocess.run([sys.executable, str(self.root / 'tools/tasks.py'), *args],
                             cwd=self.root, capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, expected, out.stdout + out.stderr)
        self.assertNotIn('Traceback', out.stderr)
        return out.stdout

    def diagnostics(self, code, target, level='ERROR'):
        messages = TaskStore(self.root).diagnostics.messages(level)
        self.assertTrue(any(code in m and target in m for m in messages), messages)

    def closed(self, **updates):
        m = dict(design='ACCEPTED', execution='CLOSED', verification='PASS', validation_gates=[gate()], architecture_coverage=coverage())
        m.update(updates)
        return self.task(**m)

    def test_new_and_missing_metadata(self):
        self.cli('new', 'Actual task', '--description', 'Real fixture.')
        text = (self.root / 'todos/TODO_001_ACTUAL_TASK/TODO.md').read_text()
        self.assertIn('"impact": "UNASSESSED"', text)
        self.assertIn('"result": "NOT_RUN"', text)
        shutil.rmtree(self.root / 'todos/TODO_001_ACTUAL_TASK')
        self.task(omit=True)
        self.diagnostics('ACOV-TODO-SCHEMA', 'TODO_001')

    def test_closure_pass_and_not_run(self):
        self.closed()
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 0)
        self.closed(architecture_coverage=coverage(result='NOT_RUN'))
        self.diagnostics('ACOV-TODO-CLOSURE', 'TODO_001')

    def test_impact_enums_and_duplicate_mechanisms(self):
        for ac in (coverage(impact='UNASSESSED'), coverage(mechanisms=[{'id': 'cache', 'action': 'NEW'}]),
                   coverage(impact='CHANGE', mechanisms=[{'id': 'cache', 'action': 'NEW'}] * 2),
                   coverage(result='NOT_APPLICABLE'), coverage(assessment=None)):
            with self.subTest(ac=ac), self.assertRaisesRegex(ContractError, 'ACOV-TODO-SCHEMA'):
                validate_metadata(metadata(architecture_coverage=ac))

    def test_assessment_is_not_blank_wrong_or_external(self):
        for ref, body in (('#architecture-coverage', BODY + '\n## Architecture Coverage\n\nTBD\n'),
                          ('#scope', BODY), ('https://example.com/a#architecture-coverage', BODY)):
            with self.subTest(ref=ref, body=body):
                self.task(body=body, architecture_coverage=coverage(assessment=ref))
                self.diagnostics('ACOV-TODO-SCHEMA', 'TODO_001')


    def test_closed_assessment_requires_visible_content(self):
        for body in ('- TBD', '[unused]: evidence/result.md'):
            with self.subTest(body=body):
                self.closed(body=BODY + '\n## Architecture Coverage\n\n' + body)
                self.diagnostics('ACOV-TODO-SCHEMA', 'TODO_001')
        self.closed(body=BODY + '\n## Architecture Coverage\n\n- [Details](evidence/result.md)')
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 0)

    def test_assessment_evidence_unavailable_missing_and_mixed(self):
        task = self.task(architecture_coverage=coverage(assessment='DETAIL.md#architecture-coverage'))
        self.write(task.parent / 'DETAIL.md', '# Detail\n' + ASSESSMENT +
                   '\n### Evidence\n\n[Child](evidence/child.md)\n')
        child = self.write(task.parent / 'evidence/child.md', '# Evidence\n')
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 0)
        original = TaskStore.read

        def read(store, path, *args, **kwargs):
            if path == child:
                raise PermissionError(f'{path}: fixture unreadable')
            return original(store, path, *args, **kwargs)

        with patch.object(TaskStore, 'read', read):
            diagnostics = TaskStore(self.root).diagnostics
            self.assertEqual(diagnostics.exit_code, 2, diagnostics.items)
            self.assertTrue(any('ACOV-UNAVAILABLE' in message and 'child.md' in message
                                for message in diagnostics.messages('SKIPPED')))
            other = self.task('TODO_002', architecture_coverage=coverage(assessment='DETAIL.md#architecture-coverage'))
            self.write(other.parent / 'DETAIL.md', '# Detail\n' + ASSESSMENT +
                       '\n### Evidence\n\n[Missing](missing.md)\n')
            diagnostics = TaskStore(self.root).diagnostics
            self.assertEqual(diagnostics.exit_code, 1, diagnostics.items)
            self.assertTrue(diagnostics.messages('SKIPPED'))
            self.assertTrue(any('TODO_002' in message and 'missing target' in message
                                for message in diagnostics.messages('ERROR')))
        child.unlink()
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 1)

    def test_unavailable_gate_child_does_not_cascade_to_error(self):
        task = self.closed()
        self.write(task.parent / 'evidence/result.md', '# Result\n\n## Evidence\n\n[Child](child.md)\n')
        child = self.write(task.parent / 'evidence/child.md', '# Child\n\nActual scoped evidence.\n')
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 0)
        original = TaskStore.read

        def read(store, path, *args, **kwargs):
            if path == child:
                raise PermissionError(f'{path}: fixture unreadable')
            return original(store, path, *args, **kwargs)

        with patch.object(TaskStore, 'read', read):
            diagnostics = TaskStore(self.root).diagnostics
            self.assertEqual(diagnostics.exit_code, 2, diagnostics.items)
            self.assertFalse(diagnostics.messages('ERROR'))
            self.assertTrue(any('child.md' in message for message in diagnostics.messages('SKIPPED')))

    def test_linked_assessment_and_typed_evidence(self):
        task = self.task(architecture_coverage=coverage(assessment='DETAIL.md#architecture-coverage'))
        self.write(task.parent / 'DETAIL.md', '# Detail\n' + ASSESSMENT + '\n### Evidence\n\n[Result](evidence/result.md)\n')
        store = TaskStore(self.root)
        self.assertEqual(store.diagnostics.exit_code, 0)
        self.assertIn(task.parent / 'DETAIL.md', store.evidence.collect(task))
        self.assertIn(task.parent / 'evidence/result.md', store.evidence.collect(task))

    def test_legacy_requires_exact_shape_and_reopen(self):
        legacy = coverage('UNASSESSED', 'NOT_RUN', assessment=None)
        legacy['legacy'] = {'baseline_commit': 'a' * 40, 'reason': 'Historical before migration'}
        self.closed(architecture_coverage=legacy)
        self.diagnostics('ACOV-TODO-LEGACY', 'TODO_001', 'WARNING')
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 0)
        self.task(architecture_coverage=legacy)
        output = self.cli('index', expected=1)
        self.assertIn('TODO_001: ACOV-TODO-SCHEMA', output)
        self.assertNotIn('ACOV-TODO-CLOSURE', output)
        self.task()
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 0)

    def test_mechanism_lookup_and_linked_view(self):
        populate(self.root, self.write)
        self.task(architecture_coverage=coverage('CHANGE', mechanisms=[{'id': 'cache', 'action': 'EXTEND'}]))
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 0)
        (self.root / CARD).unlink()
        self.diagnostics('ACOV-L2-MISSING', 'cache')
        self.task(architecture_coverage=coverage('CHANGE', mechanisms=[{'id': 'absent', 'action': 'NEW'}]))
        self.diagnostics('ACOV-TODO-MECHANISM', 'absent')

    def test_retired_reference_scope(self):
        path = self.root / MAP
        self.write(path, path.read_text() + '\n## Retired mechanisms\n\n| ID | Reason | Historical record | Replacement |\n| --- | --- | --- | --- |\n| cache | Removed | [History](history.md) | N/A: no replacement |\n')
        self.write(path.parent / 'history.md', '# Retired cache\n')
        self.task(architecture_coverage=coverage('CHANGE', mechanisms=[{'id': 'cache', 'action': 'NEW'}]))
        self.diagnostics('ACOV-TODO-MECHANISM', 'cache')
        self.task(architecture_coverage=coverage('CHANGE', mechanisms=[{'id': 'cache', 'action': 'REMOVE'}]))
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 0)

    def test_related_adr_active_archive_order_and_origin(self):
        self.adr()
        self.adr('ADR-002')
        relation = {'id': 'ADR-001', 'relation': 'IMPLEMENTS', 'scope': 'Cache lookup'}
        self.closed(tid='TODO_002', archived=True, related_adrs=[relation])
        self.task('TODO_001', origin_adrs=['ADR-001'])
        self.task('TODO_003', origin_adrs=['ADR-002'])
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        out = self.cli('related-adr', 'ADR-001')
        self.assertLess(out.index('TODO_001 OPEN ORIGIN'), out.index('TODO_002 CLOSED IMPLEMENTS'))
        self.assertIn('archive todos/archive/', out)
        self.assertNotIn('TODO_003', out)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_adr_no_relations_unknown_and_noncanonical(self):
        self.adr()
        self.assertIn('INFO: no related TODO', self.cli('related-adr', 'ADR-001'))
        self.assertIn('ACOV-ADR-REF', self.cli('related-adr', 'ADR-002', expected=1))
        self.assertIn('ACOV-ADR-REF', self.cli('related-adr', 'ADR-01', expected=1))
        self.task(origin_adrs=['ADR-999'])
        self.diagnostics('ACOV-ADR-REF', 'ADR-999')

    def test_relation_shape_duplicate_and_scope(self):
        item = {'id': 'ADR-001', 'relation': 'IMPLEMENTS', 'scope': 'Cache'}
        for relations in ([item, item], [dict(item, relation='UNKNOWN')], [dict(item, scope='TBD')]):
            with self.subTest(relations=relations), self.assertRaisesRegex(ContractError, 'ACOV-ADR-REL'):
                validate_metadata(metadata(related_adrs=relations))

    def test_superseded_historical_vs_active(self):
        self.adr(status='Superseded')
        relation = {'id': 'ADR-001', 'relation': 'IMPLEMENTS', 'scope': 'Cache'}
        self.closed(related_adrs=[relation])
        self.assertEqual(TaskStore(self.root).diagnostics.messages('WARNING'), [])
        self.task(related_adrs=[relation])
        self.diagnostics('ACOV-ADR-IMPACT', 'ADR-001', 'WARNING')

    def test_draft_adr_implementation(self):
        self.adr(status='Draft')
        relation = {'id': 'ADR-001', 'relation': 'IMPLEMENTS', 'scope': 'Cache'}
        self.task(related_adrs=[relation])
        self.assertEqual(TaskStore(self.root).diagnostics.exit_code, 0)
        self.task(design='ACCEPTED', execution='IN_PROGRESS', related_adrs=[relation])
        self.diagnostics('ACOV-ADR-REL', 'ADR-001')

    def test_unavailable_catalog(self):
        self.adr()
        self.task(origin_adrs=['ADR-001'])
        read = TaskStore.read
        def unavailable(store, path, *args, **kwargs):
            if str(path).endswith('ADR-001-cache.md'):
                raise PermissionError('fixture unreadable ADR')
            return read(store, path, *args, **kwargs)
        with patch.object(TaskStore, 'read', unavailable):
            d = TaskStore(self.root).diagnostics
            self.assertEqual(d.exit_code, 2, d.items)
            self.assertTrue(any('ACOV-UNAVAILABLE' in m for m in d.messages('SKIPPED')))
            self.assertFalse(any('unknown ADR' in m for m in d.messages('ERROR')))

    def test_adr_catalog_changed_before_write(self):
        self.adr()
        self.task(origin_adrs=['ADR-001'])
        store = TaskStore(self.root)
        self.adr('ADR-002')
        with self.assertRaisesRegex(ContractError, 'catalog changed'):
            store.recheck()
