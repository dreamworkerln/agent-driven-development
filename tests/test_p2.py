"""P2 regression tests: production helpers and actual CLI subprocesses."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TEMPLATE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TEMPLATE / 'starter/tools'))
import common
import docs
from markdown_support import Markdown
import record_support as records


class TempRoot(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / 'проект with spaces'
        self.root.mkdir()

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return path

    def record(self, value, slug='TASK', archived=False, domain='TODO'):
        prefix = records.DOMAINS[domain] + ('/archive/' if archived else '/')
        return self.write(f'{prefix}{value}_{slug}/{domain}.md', self.record_text(value))

    @staticmethod
    def record_text(value):
        return '# Record\n\n## Metadata\n\n\x60\x60\x60json\n' + json.dumps({'id': value}) + '\n\x60\x60\x60\n\n## Description\nActual problem.\n'


class CommonTest(TempRoot):
    def test_strict_json(self):
        self.assertEqual(common.strict_object('{"x":{"y":true}}'), {'x': {'y': True}})
        for value in ('{"x":1,"x":2}', '{"x":{"y":1,"y":2}}', '[]',
                      '{"x":NaN}', '{"x":Infinity}', '{"x":1e999}',
                      '{"x":1,}', '{"x":/* hi */1}'):
            with self.subTest(value=value), self.assertRaises(common.ContractError):
                common.strict_object(value)

    def test_fields_dates_types(self):
        common.fields({'x': 1}, ('x',), ('y',))
        for obj in ({}, {'x': 1, 'z': 2}, []):
            with self.subTest(obj=obj), self.assertRaises(common.ContractError):
                common.fields(obj, ('x',))
        self.assertTrue(common.valid_date('2024-02-29'))
        for value in ('2026-02-29', '2026-2-01', '0000-01-01', None):
            self.assertFalse(common.valid_date(value))
        self.assertFalse(common.positive_int(True))
        self.assertTrue(common.positive_int(1))

    def test_diagnostics(self):
        d = common.Diagnostics()
        d.add('WARNING', 'warning')
        d.add('SKIPPED', 'ordinary external')
        self.assertEqual(d.exit_code, 0)
        d.add('SKIPPED', 'explicit unavailable', incomplete=True)
        self.assertEqual(d.exit_code, 2)
        d.add('ERROR', 'integrity')
        self.assertEqual(d.exit_code, 1)

    def test_generated_preserves_crlf_and_manual_bytes(self):
        before = b'head\r\nmanual text  \r\n<!-- BEGIN GENERATED TODO INVENTORY -->\r\n'
        after = b'<!-- END GENERATED TODO INVENTORY -->\r\nmanual tail\n'
        original = before + b'old\r\n' + after
        actual = common.replace_generated(original, 'TODO', 'row 1\nrow 2\n')
        self.assertEqual(actual, before + b'row 1\r\nrow 2\r\n' + after)
        self.assertEqual(common.replace_generated(actual, 'TODO', 'row 1\nrow 2\n'), actual)
        for malformed in (b'', original + before, after + before):
            with self.subTest(malformed=malformed), self.assertRaises(common.ContractError):
                common.replace_generated(malformed, 'TODO', 'new')

    def test_atomic_replace_stale_and_recheck(self):
        dest = self.write('inventory.md', 'old')
        source = self.write('source.md', 'before')
        snapshot = common.read_snapshot(self.root, [source])
        source.write_text('changed', encoding='utf-8')
        with self.assertRaises(common.ContractError):
            common.atomic_replace(self.root, dest, b'old', b'new', sources=snapshot)
        self.assertEqual(dest.read_bytes(), b'old')
        snapshot = common.read_snapshot(self.root, [source])
        def late_change():
            source.write_text('late', encoding='utf-8')
        with self.assertRaises(common.ContractError):
            common.atomic_replace(self.root, dest, b'old', b'new',
                                  sources=snapshot, recheck=late_change)
        self.assertEqual(dest.read_bytes(), b'old')
        self.assertEqual(list(self.root.glob('.inventory.md.*')), [])
        self.assertTrue(common.atomic_replace(self.root, dest, b'old', b'new'))
        self.assertFalse(common.atomic_replace(self.root, dest, b'new', b'new'))
        with self.assertRaises(common.ContractError):
            common.atomic_replace(self.root, dest, b'old', b'other')
        self.assertEqual(dest.read_bytes(), b'new')

    def test_atomic_replace_detects_last_callback_change(self):
        dest = self.write('inventory.md', 'old')
        source = self.write('source.md', 'before')
        snapshot = common.read_snapshot(self.root, [source])
        calls = 0
        def late_change():
            nonlocal calls
            calls += 1
            if calls == 2:
                source.write_text('late', encoding='utf-8')
        with self.assertRaises(common.ContractError):
            common.atomic_replace(self.root, dest, b'old', b'new',
                                  sources=snapshot, recheck=late_change)
        self.assertEqual(dest.read_bytes(), b'old')
        self.assertEqual(list(self.root.glob('.inventory.md.*')), [])

    def test_managed_paths(self):
        with self.assertRaises(common.ContractError):
            common.managed_path(self.root, '../escape')
        outside = self.root.parent / 'outside'
        outside.mkdir()
        (self.root / 'link').symlink_to(outside, target_is_directory=True)
        with self.assertRaises(common.ContractError):
            common.managed_path(self.root, 'link/file')


class MarkdownTest(unittest.TestCase):
    def test_designated_sections_ignore_examples(self):
        text = '# Title\n\n## Metadata\n\n\x60\x60\x60json\n{"id":"TODO_001"}\n\x60\x60\x60\n\n## Description\n~~~md\n## Metadata\n[x](missing)\n~~~\n<!--\n## Metadata\n-->\n'
        md = Markdown(text)
        self.assertEqual(md.metadata(), {'id': 'TODO_001'})
        self.assertEqual(list(md.destinations()), [])
        self.assertNotIn('metadata-1', md.anchors())

    def test_bad_sections(self):
        template = '# T\n\n## Metadata\n\n~~~json\n{"id":"TODO_001"}\n~~~\n'
        for bad in (template + '\n## Metadata\n~~~json\n{}\n~~~',
                    template.replace('~~~json', '~~~text'),
                    template.replace('\n~~~\n', '\n~~~not-a-close\n'),
                    'outside\n' + template, template + '\n~~~json\n{}\n~~~'):
            with self.subTest(bad=bad), self.assertRaises(common.ContractError):
                Markdown(bad).metadata()

    def test_inline_comment_markers_and_multiple_comments(self):
        md = Markdown('`<!--`\n[one](one.md)\n<!-- hide -->[two](two.md)'
                      '<!-- hide -->[three](three.md)\n')
        self.assertEqual(list(md.destinations()),
                         [(2, 'one.md'), (3, 'two.md'), (3, 'three.md')])

    def test_second_h1_is_not_a_record(self):
        with self.assertRaises(common.ContractError):
            Markdown('# T\n## Metadata\n~~~json\n{}\n~~~\n# Another\n').metadata()

    def test_headings_and_comments(self):
        md = Markdown('# Title\n## Some _name_!\n## Some _name_!\n## Some _name_!-1\n'
                      '~~~\n## Fake\n~~~\n<!-- [x](bad) -->\n## A \x60code\x60\n')
        self.assertEqual(md.anchors(), {'title', 'some-_name_', 'some-_name_-1',
                                       'some-_name_-1-1', 'a-code'})
        self.assertEqual(list(md.destinations()), [])


class RecordTest(TempRoot):
    def test_canonical_identity(self):
        self.assertEqual(records.format_id('TODO', 1000), 'TODO_1000')
        for bad in ('TODO_000', 'TODO_1', 'TODO_0001', 'REVIEW_001', 'TODO_001_EXTRA'):
            with self.subTest(bad=bad), self.assertRaises(common.ContractError):
                records.id_number('TODO', bad)
        self.assertEqual(records.make_slug('Some task!'), 'SOME_TASK')
        with self.assertRaises(common.ContractError):
            records.make_slug('только кириллица')

    def test_discovery_archive_duplicate_and_malformed(self):
        first = self.record('TODO_001')
        self.write('todos/TODO_001_TASK/evidence/TODO_099/TODO.md', '# Not a record')
        self.record('TODO_002', archived=True)
        found, issues = records.discover(self.root, 'TODO')
        self.assertEqual(issues, [])
        self.assertEqual(set(found), {'TODO_001', 'TODO_002'})
        self.assertTrue(found['TODO_002'].archived)
        self.record('TODO_001', 'OTHER', archived=True)
        self.write('todos/TODO_003_MISSING/DESIGN.md', '# Details')
        self.write('todos/TODO_004_LEGACY.md', '# Legacy')
        self.write('todos/TODO_005_WRONG/TODO.md', self.record_text('TODO_006'))
        _, issues = records.discover(self.root, 'TODO')
        for expected in ('duplicate ID', 'missing main file', 'legacy flat', 'does not match'):
            self.assertTrue(any(expected in s for s in issues), issues)
        self.assertTrue(first.exists())

    def test_reservations_allocate(self):
        self.record('TODO_001')
        self.record('TODO_050')
        found, issues = records.discover(self.root, 'TODO')
        self.assertEqual(issues, [])
        payload = {'retired': [{'id': 'TODO_051', 'reason': 'old'}],
                   'reservations': [{'from': 50, 'to': 59, 'owner': 'agent',
                                     'created': '2026-12-15'}]}
        p = self.write('todos/ID_RESERVATIONS.json', json.dumps(payload))
        retired, ranges = records.reservations(self.root, 'TODO', found)
        self.assertEqual(records.allocate('TODO', found, retired, ranges), 'TODO_060')
        self.assertEqual(records.allocate('TODO', found, retired, ranges, 'agent'), 'TODO_052')
        with self.assertRaises(common.ContractError):
            records.allocate('TODO', found, retired, ranges, 'other')
        payload['reservations'].append({'from': 58, 'to': 61, 'owner': 'other',
                                        'created': '2026-12-15'})
        p.write_text(json.dumps(payload), encoding='utf-8')
        with self.assertRaises(common.ContractError):
            records.reservations(self.root, 'TODO', found)

    def test_exclusive_create_and_duplicate(self):
        text = self.record_text('TODO_001')
        path = records.create_record(self.root, 'TODO', 'TODO_001', 'TASK', text)
        self.assertEqual(path.read_text(encoding='utf-8'), text)
        with self.assertRaises(common.ContractError):
            records.create_record(self.root, 'TODO', 'TODO_001', 'OTHER', text)
        self.assertFalse((self.root / 'todos/TODO_001_OTHER').exists())
        self.assertEqual(path.read_text(encoding='utf-8'), text)

    def test_creation_rechecks_reservation_owner(self):
        self.write('todos/ID_RESERVATIONS.json', json.dumps({'reservations': [
            {'from': 1, 'to': 3, 'owner': 'other', 'created': '2026-12-15'}]}))
        text = self.record_text('TODO_001')
        with self.assertRaises(common.ContractError):
            records.create_record(self.root, 'TODO', 'TODO_001', 'TASK', text)
        self.assertFalse((self.root / 'todos/TODO_001_TASK').exists())
        records.create_record(self.root, 'TODO', 'TODO_001', 'TASK', text,
                              owner='other')

    def test_post_create_race_detected(self):
        original = records.discover
        calls = 0
        def race(root, domain):
            nonlocal calls
            calls += 1
            if calls == 2:
                self.record('TODO_001', 'OTHER')
            return original(root, domain)
        with patch.object(records, 'discover', side_effect=race):
            with self.assertRaisesRegex(common.ContractError, 'partial creation'):
                records.create_record(self.root, 'TODO', 'TODO_001', 'TASK',
                                      self.record_text('TODO_001'))
        self.assertTrue((self.root / 'todos/TODO_001_OTHER/TODO.md').exists())
        self.assertTrue((self.root / 'todos/TODO_001_TASK/TODO.md').exists())

    def test_symlink_record(self):
        target = self.root.parent / 'target'
        target.mkdir()
        (self.root / 'todos').mkdir()
        (self.root / 'todos/TODO_001_LINK').symlink_to(target, target_is_directory=True)
        found, issues = records.discover(self.root, 'TODO')
        self.assertEqual(found, {})
        self.assertTrue(any('symlink' in s for s in issues))


class DocsExtendedTest(TempRoot):
    def setUp(self):
        super().setUp()
        shutil.copytree(TEMPLATE / 'starter', self.root, dirs_exist_ok=True)

    def append(self, name, content):
        path = self.root / name
        self.write(name, path.read_text(encoding='utf-8') + '\n' + content)

    def test_unused_definition_does_not_establish_navigation(self):
        self.write('docs/detail.md', '# Detail\n')
        self.append('docs/README.md', '\n[route]: detail.md\n')
        errors, _, _ = docs.check(self.root)
        self.assertTrue(any('detail.md: unreachable' in e for e in errors), errors)
        self.append('docs/README.md', '[Details][route]\n')
        self.assertEqual(docs.check(self.root)[0], [])
        self.append('docs/README.md', '\n[unused]: missing.md\n')
        self.assertTrue(any('missing target' in e for e in docs.check(self.root)[0]))

    def test_anchor_checks(self):
        self.write('docs/detail.md', '# Title\n## Some heading\n## Some heading\n')
        self.append('docs/README.md', '[ok](detail.md#some-heading-1)\n[bad](detail.md#absent)')
        errors, _, _ = docs.check(self.root)
        self.assertTrue(any('missing heading anchor' in e for e in errors))
        self.assertFalse(any('some-heading-1' in e for e in errors))

    def test_records_and_inventory_links(self):
        self.write('todos/archive/TODO_001_TASK/TODO.md', '# Record\n[bad](missing.md)')
        self.append('TODO_INVENTORY.md', '[bad](todos/absent/TODO.md)')
        self.write('reviews/REVIEW_001_TEST/REVIEW.md', '# Review\n[bad](missing.md)')
        errors, _, _ = docs.check(self.root)
        for name in ('TODO_INVENTORY.md', 'todos/archive/TODO_001_TASK/TODO.md',
                     'reviews/REVIEW_001_TEST/REVIEW.md'):
            self.assertTrue(any(name in e and 'missing target' in e for e in errors))
        self.assertFalse(any('unreachable' in e for e in errors))

    def test_symlink_tree_and_source_fragment(self):
        outside = self.root.parent / 'outside'
        outside.mkdir()
        (outside / 'orphan.md').write_text('[bad](missing.md)', encoding='utf-8')
        (self.root / 'docs/external').symlink_to(outside, target_is_directory=True)
        self.write('src/my file.cpp', '// source')
        self.append('docs/README.md', '[source](<../src/my file.cpp#L1>)')
        errors, warnings, _ = docs.check(self.root)
        self.assertEqual(errors, [])
        self.assertTrue(any('symlink' in w for w in warnings))

    def test_cli_exit_codes_read_only(self):
        command = [sys.executable, str(self.root / 'tools/docs.py')]
        env = os.environ.copy()
        env.pop('PYTHONDONTWRITEBYTECODE', None)
        def run(*args):
            return subprocess.run(command + list(args), cwd=self.root,
                                  text=True, capture_output=True, env=env)
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        result = run('check')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})
        self.assertEqual(run('--root', str(self.root), 'check').returncode, 0)
        self.assertEqual(run('--root', str(self.root / 'missing'), 'check').returncode, 2)
        self.assertEqual(run().returncode, 2)
        self.append('docs/README.md', '[bad](missing.md)')
        self.assertEqual(run('check').returncode, 1)


if __name__ == '__main__':
    unittest.main()
