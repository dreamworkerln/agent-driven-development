"""P5 evidence schema, offline selection, path safety and CLI regressions."""
import hashlib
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
from common import ContractError, Diagnostics
from evidence_support import ArtifactChecker, CHUNK, parse_locators, parse_manifest
from task_model import TaskStore
from test_tasks import metadata, document, gate, BODY
from test_reviews import metadata as review_meta, document as review_doc, BODY as REVIEW_BODY, section


def locator_section(obj):
    return '\n## Evidence Locators\n\n```json\n' + json.dumps(obj) + '\n```\n'


def run_locator(storage='experiment_journal', **changes):
    result = dict(storage=storage, run_id='RUN_001', manifest='run.json')
    result.update(changes)
    return result


def artifact(path, data):
    return dict(path=path, size=len(data), sha256=hashlib.sha256(data).hexdigest())


class EvidenceSchemaTest(unittest.TestCase):
    def test_strict_locator_and_paths(self):
        parse_locators({'local': [{'path': 'a/file.txt', 'size': 0}], 'runs': [run_locator()]})
        for path in ('../escape', '/absolute', 'x/../y', 'x//y', 'x\\y', 'C:/x', 'x\x00', '.', 'a/CON', 'a.', 'a '):
            with self.subTest(path=path), self.assertRaises(ContractError):
                parse_locators({'local': [{'path': path}]})
        for value in ({'local': [{'path': 'a', 'size': True}]}, {'local': [{'path': 'a', 'sha256': 'x'}]},
                      {'local': [{'absolute_path': 'relative'}]}, {'local': [{'path': 'a', 'absolute_path': '/tmp/a'}]},
                      {'runs': [run_locator(run_id='x/y')]}, {'runs': [run_locator(storage='bad/name')]},
                      {'runs': [run_locator(artifacts=[])]}, {'runs': [run_locator(artifacts=['a', 'a'])]},
                      {'runs': [run_locator(manifest='../run.json')]}, {'unknown': []}):
            with self.subTest(value=value), self.assertRaises(ContractError):
                parse_locators(value)

    def test_manifest(self):
        valid = dict(run_id='RUN_001', artifacts=[artifact('logs/a.log', b'a')], environment={'profile': 'test'})
        self.assertIn('logs/a.log', parse_manifest(valid, 'RUN_001'))
        for obj in (dict(valid, run_id='OTHER'), dict(valid, artifacts=valid['artifacts'] * 2),
                    dict(valid, artifacts=[{'path': 'a', 'size': -1}]), dict(valid, artifacts=[{'path': '../x', 'size': 1}]),
                    dict(valid, artifacts=[{'path': 'a'}]), dict(valid, surprise=True)):
            with self.subTest(obj=obj), self.assertRaises(ContractError):
                parse_manifest(obj, 'RUN_001')


class EvidenceStoreTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name)
        self.root = self.parent / 'проект with spaces'
        shutil.copytree(ROOT / 'starter', self.root)
        self.journal = self.parent / 'journal_of_experiments'
        self.run = self.journal / 'RUN_001'
        self.run.mkdir(parents=True)
        self.payload = b'a' * (2 * CHUNK + 13)
        self.item = artifact('logs/stress.log', self.payload)
        self.write(self.run / self.item['path'], self.payload)
        self.manifest([self.item])

    def write(self, path, value):
        path = self.root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value if isinstance(value, bytes) else value.encode('utf-8'))
        return path

    def manifest(self, items, run_id='RUN_001'):
        return self.write(self.run / 'run.json', json.dumps(dict(run_id=run_id, artifacts=items)))

    def config(self, **mapping):
        self.write('evidence.local.json', json.dumps({'storages': {k: str(v) for k, v in mapping.items()}}))

    def task(self, rid='TODO_001', locators=None, body=BODY, archived=False, **meta):
        path = ('todos/archive/' if archived else 'todos/') + rid + '_CACHE/TODO.md'
        if locators is not None:
            body += locator_section(locators)
        return self.write(path, document(metadata(rid, **meta), body))

    def review(self, locators=None, body=REVIEW_BODY, **meta):
        if locators is not None:
            body += locator_section(locators)
        return self.write('reviews/REVIEW_001_CACHE/REVIEW.md', review_doc(review_meta(**meta), body))

    def cli(self, *args, tool='tasks'):
        return subprocess.run([sys.executable, str(self.root / f'tools/{tool}.py'), *args], cwd=self.root, text=True, capture_output=True)

    def check_code(self, code, *args, tool='tasks'):
        result = self.cli(*args, tool=tool)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def external_task(self, **changes):
        return self.task(locators={'runs': [run_locator(**changes)]})

    def test_structure_never_reads_external_mapping_manifest_or_raw(self):
        self.external_task()
        self.config(experiment_journal=self.journal)
        # Even unreadable or corrupt external files are irrelevant to structure.
        with patch('evidence_support.read_json', side_effect=AssertionError('unexpected external read')), patch('evidence_support.opened_regular', side_effect=AssertionError('unexpected open')):
            store = TaskStore(self.root)
        self.assertEqual(store.diagnostics.exit_code, 0)
        self.assertTrue(store.diagnostics.messages('SKIPPED'))
        self.write(self.run / 'run.json', 'invalid JSON')
        self.check_code(0, 'index')
        self.check_code(0, 'check')
        self.check_code(1, 'evidence', 'TODO_001')

    def test_availability_hash_and_size(self):
        path = self.external_task()
        self.config(experiment_journal=self.journal)
        self.assertIn('available', self.check_code(0, 'evidence', 'TODO_001'))
        self.assertIn('SHA-256 verified', self.check_code(0, 'evidence', 'TODO_001', '--hash'))
        original = path.read_bytes()
        self.write(self.run / self.item['path'], b'b' * len(self.payload))
        self.check_code(0, 'evidence', 'TODO_001')
        self.assertIn('SHA-256', self.check_code(1, 'evidence', 'TODO_001', '--hash'))
        self.write(self.run / self.item['path'], b'bad length')
        self.assertIn('size mismatch', self.check_code(1, 'evidence', 'TODO_001', '--hash'))
        self.assertEqual(path.read_bytes(), original)

    def test_missing_mapping_root_run_and_artifacts(self):
        self.external_task()
        self.check_code(2, 'evidence', 'TODO_001')
        self.config(experiment_journal=self.parent / 'missing')
        self.check_code(2, 'evidence', 'TODO_001')
        self.write('evidence.local.json', '{"storages":[] }')
        self.check_code(2, 'evidence', 'TODO_001')
        self.config(experiment_journal=self.journal)
        self.external_task(run_id='MISSING')
        self.check_code(1, 'evidence', 'TODO_001')
        self.external_task()
        (self.run / self.item['path']).unlink()
        self.check_code(1, 'evidence', 'TODO_001')
        (self.run / 'run.json').unlink()
        self.check_code(1, 'evidence', 'TODO_001')

    def test_selected_artifacts_and_missing_digest_precedence(self):
        self.config(experiment_journal=self.journal)
        missing = dict(path='missing.log', size=0)
        self.manifest([self.item, missing])
        self.external_task(artifacts=[self.item['path']])
        self.check_code(0, 'evidence', 'TODO_001', '--hash')
        self.external_task(artifacts=['unknown.log'])
        self.check_code(1, 'evidence', 'TODO_001')
        self.external_task()
        self.write(self.run / 'missing.log', b'')
        self.assertIn('no declared SHA-256', self.check_code(2, 'evidence', 'TODO_001', '--hash'))
        (self.run / self.item['path']).unlink()
        self.check_code(1, 'evidence', 'TODO_001', '--hash')

    def test_local_and_legacy_external_paths(self):
        path = self.task(locators={'local': [artifact('measurement.json', b'{}'), {'absolute_path': str(self.run / self.item['path']), 'sha256': self.item['sha256']}]})
        self.write(path.parent / 'measurement.json', b'{}')
        self.assertIn('SHA-256 verified', self.check_code(0, 'evidence', 'TODO_001', '--hash'))
        self.assertTrue(TaskStore(self.root).diagnostics.messages('WARNING'))
        (path.parent / 'measurement.json').unlink()
        self.check_code(1, 'evidence', 'TODO_001')

    def test_symlinks_and_special_files(self):
        self.config(experiment_journal=self.journal)
        self.external_task()
        target = self.run / self.item['path']
        target.unlink()
        target.symlink_to(self.parent / 'outside.log')
        self.write(self.parent / 'outside.log', self.payload)
        self.assertIn('symlink', self.check_code(1, 'evidence', 'TODO_001', '--hash'))
        target.unlink()
        target.mkdir()
        self.assertIn('regular file', self.check_code(1, 'evidence', 'TODO_001'))
        self.manifest([dict(path='../outside.log', size=0)])
        self.assertIn('unsafe/nonportable', self.check_code(1, 'evidence', 'TODO_001'))

    def test_discovery_gate_nested_cycle_and_unrelated_runs(self):
        self.config(experiment_journal=self.journal)
        self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='PASS', validation_gates=[gate(evidence='evidence/result.md')])
        base = 'todos/TODO_001_CACHE/evidence/'
        self.write(base + 'result.md', '# Result\n\n## Evidence\n[detail](detail.md)\n\n## Other\n[unrelated](unused.md)\n')
        self.write(base + 'detail.md', '# Detail\n\n## Evidence\n[back](result.md)\n' + locator_section({'runs': [run_locator()]}))
        self.write(base + 'unused.md', '# Unused\n' + locator_section({'runs': [run_locator('unused')]}))
        self.task('TODO_002', locators={'runs': [run_locator('other_journal')]})
        out = self.check_code(0, 'evidence', 'TODO_001', '--hash')
        self.assertIn('SHA-256 verified', out)
        self.assertNotIn('storage not configured', out)
        self.check_code(2, 'evidence', 'TODO_002')

    def test_review_finding_and_snapshot_discovery(self):
        journal = self.parent / 'journal_of_reviews'
        package = journal / 'RUN_001'
        self.write(package / 'original.zip', b'original package fixture')
        self.write(package / 'manifest.json', json.dumps({'run_id': 'RUN_001', 'artifacts': [artifact('original.zip', b'original package fixture')]}))
        self.config(review_journal=journal)
        body = REVIEW_BODY.replace('**Evidence:** Actual test.', '**Evidence:** [Original](evidence/original.md)')
        self.review(body=body, target=dict(repository='project', commit='a'*40, checkout='DIRTY', snapshot_evidence='evidence/snapshot.md'))
        base = 'reviews/REVIEW_001_CACHE/evidence/'
        self.write(base + 'original.md', '# Original package\n' + locator_section({'runs': [run_locator('review_journal', manifest='manifest.json')]}))
        self.write(base + 'snapshot.md', '# Snapshot\n' + locator_section({'local': [artifact('patch.txt', b'patch')]}))
        self.write(base + 'patch.txt', b'patch')
        out = self.check_code(0, 'evidence', 'REVIEW_001', '--hash', tool='reviews')
        self.assertIn('original.zip: SHA-256 verified', out)
        self.assertIn('patch.txt: SHA-256 verified', out)

    def test_typed_finding_ref_does_not_follow_other_findings(self):
        from test_reviews import BASE, END, finding
        self.config(experiment_journal=self.journal)
        body = BASE + '\n## Findings\n\n' + finding().replace('**Evidence:** Actual test.', '**Evidence:** [First](first.md)')
        body += finding('F002').replace('**Evidence:** Actual test.', '**Evidence:** [Second](second.md)') + END
        self.review(body=body)
        self.write('reviews/REVIEW_001_CACHE/first.md', '# First\n' + locator_section({'runs': [run_locator()]}))
        self.write('reviews/REVIEW_001_CACHE/second.md', '# Second\n' + locator_section({'runs': [run_locator('unrelated')]}))
        reassessment = section('Previous Findings Reassessment', {'REVIEW_001/F001': {'result': 'FIXED', 'evidence': 'REVIEW_001/F001'}})
        self.write('reviews/REVIEW_002_CACHE/REVIEW.md', review_doc(review_meta('REVIEW_002', previous_reviews=['REVIEW_001']), REVIEW_BODY + reassessment))
        self.check_code(2, 'evidence', 'REVIEW_001', '--hash', tool='reviews')
        out = self.check_code(0, 'evidence', 'REVIEW_002', '--hash', tool='reviews')
        self.assertIn('SHA-256 verified', out)
        self.assertNotIn('storage not configured', out)

    def test_unavailable_access_and_changed_file(self):
        from evidence_support import opened_regular
        diagnostics = Diagnostics()
        checker = ArtifactChecker(self.root, diagnostics, True)
        with patch('evidence_support.opened_regular', side_effect=PermissionError('not readable')):
            checker.attempt(lambda: checker.file(self.run / self.item['path'], self.item))
        self.assertEqual(diagnostics.exit_code, 2)
        path = self.run / self.item['path']
        with self.assertRaisesRegex(ContractError, 'changed during verification'):
            with opened_regular(path):
                path.write_bytes(b'changed')

    def test_dirty_new_rejects_malformed_snapshot_locator(self):
        self.write('snapshot.md', '# Snapshot\n' + locator_section({'local': [{'path': '../unsafe'}]}))
        args = ('new', 'Dirty audit', '--type', 'CODE_REVIEW', '--reviewer', 'agent', '--mode', 'INDEPENDENT', '--repository', 'project', '--commit', 'a'*40, '--checkout', 'DIRTY', '--scope', 'Cache', '--snapshot-evidence', '../../snapshot.md')
        self.check_code(2, *args, tool='reviews')
        self.assertFalse((self.root / 'reviews/REVIEW_001_DIRTY_AUDIT').exists())

    def test_no_artifacts_and_stream_size(self):
        self.task()
        self.assertIn('no declared artifacts', self.check_code(0, 'evidence', 'TODO_001', '--hash'))
        # Read access only for availability; hash requests bounded chunks.
        from evidence_support import opened_regular
        from contextlib import contextmanager
        reads = []
        @contextmanager
        def tracked(path):
            with opened_regular(path) as real:
                class Stream:
                    def fileno(self):
                        return real.fileno()
                    def read(self, n=-1):
                        reads.append(n)
                        return real.read(n)
                yield Stream()
        with patch('evidence_support.opened_regular', tracked):
            for hashed in (False, True):
                diagnostics = Diagnostics()
                checker = ArtifactChecker(self.root, diagnostics, hashed)
                checker.file(self.run / self.item['path'], self.item)
                self.assertEqual(diagnostics.exit_code, 0)
                if not hashed:
                    self.assertEqual(reads, [])
        self.assertEqual(reads, [CHUNK] * 4)


if __name__ == '__main__':
    unittest.main()
