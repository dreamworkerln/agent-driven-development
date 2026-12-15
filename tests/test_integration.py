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

    def checks(self):
        before = self.snapshot()
        for tool in ('docs', 'tasks', 'reviews'):
            self.cli(tool, 'check')
        self.assertEqual(before, self.snapshot(), 'check must not modify the project')

    def task(self, tid='TODO_001', body=BODY, **updates):
        return self.write(f'todos/{tid}_CACHE/TODO.md', document(metadata(tid, **updates), body))

    def review(self, rid='REVIEW_001', body=REVIEW_BODY, **updates):
        return self.write(f'reviews/{rid}_AUDIT/REVIEW.md', review_doc(review_meta(rid, **updates), body))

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
        self.cli('reviews', 'index')
        self.checks()
        self.assertIn('REVIEW_001 IN_PROGRESS', self.cli('reviews', 'pending'))
        triage = section('Finding Triage', {'F001': {'disposition': 'TRACKED', 'todos': ['TODO_001']}})
        r = self.review(body=REVIEW_BODY + triage)
        gate_ref = '../../reviews/REVIEW_001_AUDIT/REVIEW.md'
        t = self.task(design='ACCEPTED', execution='IMPLEMENTED', verification='FAIL',
                      origin_findings=['REVIEW_001/F001'], validation_gates=[gate('FAIL', evidence=gate_ref)])
        self.cli('tasks', 'index')
        self.cli('reviews', 'index')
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
        self.cli('reviews', 'index')
        self.checks()
        self.assertIn('TODO_002 READY', self.cli('tasks', 'ready'))
        self.assertEqual(r.read_bytes(), old)
        self.assertIn('REVIEW_002 previous_review REVIEW_001', self.cli('reviews', 'history', 'REVIEW_001'))
        archive = self.root / 'reviews/archive'
        archive.mkdir()
        r.parent.rename(archive / r.parent.name)
        self.cli('reviews', 'index')
        self.checks()
        self.assertEqual((archive / r.parent.name / 'REVIEW.md').read_bytes(), old)
        # Invalidate the historical acceptance without rewriting GREEN or CLOSED.
        self.write(r2.relative_to(self.root), r2.read_text(encoding='utf-8') + addendum(evidence='result.md'))
        self.cli('reviews', 'index')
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
        self.cli('reviews', 'index')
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


if __name__ == '__main__':
    unittest.main()
