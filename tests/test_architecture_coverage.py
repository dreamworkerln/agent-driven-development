"""P7.1 positive and targeted negative checks of the architecture contract."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'starter/tools'))
import docs
from architecture_fixture import MAP, CARD, SPEC, row, view, add_row, populate, index_file


class ArchitectureCoverageTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'project'
        shutil.copytree(ROOT / 'starter', self.root)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def read(self, name):
        return (self.root / name).read_text(encoding='utf-8')

    def change(self, name, old, new):
        text = self.read(name)
        self.assertIn(old, text)
        self.write(name, text.replace(old, new, 1))

    def check(self, code=0, diagnostic=None, path=None, level='ERROR'):
        result, _ = docs.inspect(self.root)
        self.assertEqual(result.exit_code, code, result.items)
        if diagnostic:
            self.assertTrue(any(diagnostic in msg and (path is None or path in msg)
                                for msg in result.messages(level)), result.items)
        return result

    def base(self, implementation='Partial', verification='Not tested'):
        populate(self.root, self.write, implementation, verification)
        self.check()

    def test_a01_planned(self):
        self.base('Planned')

    def test_a02_partial(self):
        self.base()

    def test_a03_implemented(self):
        self.base('Implemented', 'Verified')

    def test_a04_missing_l2(self):
        self.base()
        self.change(CARD, '## L2 cache', '## Overview')
        self.check(1, 'ACOV-L2-MISSING', MAP)

    def test_a05_missing_specification(self):
        self.base()
        self.change(CARD, '| Specification | [Contract](../specifications/CACHE.md) |\n', '')
        self.check(1, 'ACOV-REF', CARD)

    def test_a06_missing_source(self):
        self.base('Implemented')
        self.change(CARD, '| Source | [Source](../../../src/cache.py) |\n', '')
        self.check(1, 'ACOV-REF', CARD)

    def test_a07_scope(self):
        self.base()
        self.change(CARD, '- Scope: Core cache lookup\n', '')
        self.check(1, 'ACOV-L2-SCHEMA', CARD)

    def test_a08_duplicate_id(self):
        self.base()
        add_row(self.root, row())
        self.check(1, 'ACOV-ID-DUP', MAP)

    def test_a09_status(self):
        self.base()
        self.change(MAP, ' | Partial | ', ' | Implemented | ')
        self.check(1, 'ACOV-STATUS', CARD)

    def test_a10_combined(self):
        self.write(CARD, '# Cache\n\n' + view(implementation='Planned', spec='[Contract](#l3-contract)') +
                   '\n## L3 contract\n\nActual planned contract.\n')
        add_row(self.root, row(implementation='Planned'))
        index_file(self.root, CARD)
        self.check()
        original = self.read(CARD)
        for anchor in ('#l2-cache', '#cache'):
            with self.subTest(anchor=anchor):
                self.write(CARD, original.replace('#l3-contract', anchor))
                self.check(1, 'ACOV-REF', CARD)

    def test_a11_shared_contract(self):
        self.base()
        self.write('docs/architecture/systems/QUEUE.md', '# Queue\n\n' + view('queue', 'Planned'))
        add_row(self.root, row('queue', 'Planned'))
        index_file(self.root, 'docs/architecture/systems/QUEUE.md')
        self.check()

    def test_a12_source_na(self):
        self.base('Implemented')
        self.change(CARD, '[Source](../../../src/cache.py)', 'N/A: cannot find source')
        self.check(1, 'ACOV-REF', CARD)

    def test_a13_removed_card_and_empty_link(self):
        self.base()
        (self.root / CARD).unlink()
        self.change(MAP, '[Overview](systems/CACHE.md#l2-cache)', '')
        self.check(1, 'ACOV-L2-MISSING', MAP)

    def test_x01_multiple_views(self):
        self.base()
        self.write(CARD, self.read(CARD) + '\n' + view('queue', 'Planned'))
        add_row(self.root, row('queue', 'Planned', '[Overview](systems/CACHE.md#l2-queue)'))
        self.check()
        # Single file with multiple L2 views and a separate L3 needs its own status axes.
        self.write(CARD, self.read(CARD) + '\n## L3 contract\n\nShared contract.\n')
        self.change(CARD, '[Contract](../specifications/CACHE.md)', '[Contract](#l3-contract)')
        self.check(1, 'ACOV-L2-SCHEMA', CARD)
        self.change(CARD, '# Cache\n', '# Cache\n\n- Design: Accepted\n- Implementation: Partial\n- Verification: Not tested\n')
        self.check()

    def test_x02_orphan(self):
        self.base()
        self.change(MAP, row() + '\n', '')
        self.check(1, 'ACOV-L2-ORPHAN', CARD)

    def test_x03_retirement_cycle_and_reuse(self):
        self.base()
        self.write('docs/history/cache.md', '# Former cache\nRetirement reasons and scope.\n')
        self.write(MAP, self.read(MAP) + '\n## Retired mechanisms\n\n'
                   '| ID | Reason | Historical record | Replacement |\n| --- | --- | --- | --- |\n'
                   '| old-cache | Replaced | [History](../history/cache.md) | cache |\n'
                   '| older-cache | Replaced | [History](../history/cache.md) | old-cache |\n')
        self.check()
        original = self.read(MAP)
        self.change(MAP, '[History](../history/cache.md) | cache |', '[History](../history/cache.md) | older-cache |')
        self.check(1, 'ACOV-RETIRED', MAP)
        self.write(MAP, original.replace('| old-cache | Replaced', '| cache | Replaced'))
        self.check(1, 'ACOV-ID-DUP', MAP)

    def test_x04_hidden_reference(self):
        self.base()
        original = self.read(CARD)
        for fake in ('`[Contract](../specifications/CACHE.md)`', '<!-- [Contract](../specifications/CACHE.md) -->',
                     '[Contract]: ../specifications/CACHE.md', '![Contract](../specifications/CACHE.md)'):
            with self.subTest(fake=fake):
                self.write(CARD, original.replace('[Contract](../specifications/CACHE.md)', fake))
                self.check(1, 'ACOV-REF', CARD)
        self.write(CARD, original.replace('[Contract](../specifications/CACHE.md)', '[Contract][contract-ref]') +
                   '\n[contract-ref]: ../specifications/CACHE.md\n')
        self.check()

    def test_x05_unsupported_and_missing_anchor(self):
        self.base()
        original = self.read(CARD)
        self.change(CARD, '../specifications/CACHE.md)', '../specifications/CACHE.md#some%20heading)')
        self.check(2, 'ACOV-UNAVAILABLE', CARD, 'SKIPPED')
        self.write(CARD, original.replace('../specifications/CACHE.md)', '../specifications/CACHE.md#absent)'))
        self.check(1, 'ACOV-REF', CARD)

    def test_x06_tests_gap_and_verified(self):
        self.base('Implemented', 'Partial')
        self.change(CARD, '[Tests](../../../tests/cache.py)', 'None: tests not written')
        self.check(0, 'ACOV-TEST-GAP', CARD, 'WARNING')
        self.change(CARD, 'Verification: Partial', 'Verification: Verified')
        self.check(1, 'ACOV-REF', CARD)

    def test_x11_strict_file_and_symlink(self):
        self.base()
        self.write('src/README.md', '# Source index')
        original = self.read(CARD)
        for target in ('../../../src', '../../../../outside.py', '../../../src/README.md'):
            with self.subTest(target=target):
                self.write(CARD, original.replace('../../../src/cache.py', target))
                self.check(1, 'ACOV-REF', CARD)
        (self.root / 'src/alias.py').symlink_to(self.root / 'src/cache.py')
        self.write(CARD, original.replace('../../../src/cache.py', '../../../src/alias.py'))
        self.check(1, 'ACOV-REF', CARD)

    def test_x12_unregistered_source_is_not_proof_of_coverage(self):
        self.write('src/hidden.py', '# undisclosed mechanism; semantic audit needed\n')
        self.check()  # expected limitation, not semantic PASS

    def test_unavailable_card_no_missing_cascade(self):
        self.base()
        real_read = Path.read_text
        unavailable = self.root / CARD
        def read(path, *args, **kwargs):
            if path == unavailable:
                raise PermissionError('fixture unreadable')
            return real_read(path, *args, **kwargs)
        with patch.object(Path, 'read_text', read):
            result = self.check(2, 'ACOV-UNAVAILABLE', MAP, 'SKIPPED')
            self.assertFalse(result.messages('ERROR'))

    def test_duplicate_l2_and_invalid_heading(self):
        self.base()
        original = self.read(CARD)
        self.write(CARD, original + '\n' + view())
        self.check(1, 'ACOV-ID-DUP', CARD)
        self.write(CARD, original.replace('## L2 cache', '## L2 CACHE'))
        self.check(1, 'ACOV-L2-SCHEMA', CARD)

    def test_malformed_row_is_not_ignored(self):
        self.base()
        original = self.read(MAP)
        self.write(MAP, original.replace(row(), row()[1:]))
        self.check(1, 'ACOV-MAP-SCHEMA', MAP)
        self.write(MAP, original.replace(row(), row()[:-1]))
        self.check(1, 'ACOV-MAP-SCHEMA', MAP)

    def test_unavailable_evidence_without_anchor(self):
        self.base('Implemented', 'Verified')
        self.change(CARD, 'cache.md#result)', 'cache.md)')
        real_read = Path.read_text
        unavailable = self.root / 'docs/evidence/cache.md'
        def read(path, *args, **kwargs):
            if path == unavailable:
                raise PermissionError('fixture unreadable')
            return real_read(path, *args, **kwargs)
        with patch.object(Path, 'read_text', read):
            self.check(2, 'ACOV-UNAVAILABLE', CARD, 'SKIPPED')

    def test_read_only(self):
        self.base()
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.check()
        after = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)


if __name__ == '__main__':
    unittest.main()
