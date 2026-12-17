"""Smoke and negative tests of the portable documentation checker."""
import sys
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

TEMPLATE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TEMPLATE / 'starter/tools'))
import docs as checker
from architecture_fixture import populate, CARD


class CheckDocsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'project'
        shutil.copytree(TEMPLATE / 'starter', self.root)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')

    def append(self, name, content):
        path = self.root / name
        self.write(name, path.read_text(encoding='utf-8') + '\n' + content)

    def errors(self):
        return checker.check(self.root)[0]

    def test_starter(self):
        self.assertEqual(self.errors(), [])

    def test_broken_and_orphan(self):
        self.write('docs/orphan.md', '# Not indexed')
        self.append('docs/README.md', '[source](../src/missing.cpp)')
        errors = self.errors()
        self.assertTrue(any('missing target' in item for item in errors))
        self.assertTrue(any('orphan.md: unreachable' in item for item in errors))

    def test_links_and_fences(self):
        self.write('src/my file.cpp', '// example')
        self.append('docs/README.md', '[source](../src/my%20file.cpp)\n\n```md\n[x](missing.md)\n```\n`[x](missing.md)`\n[x]: ../src/my%20file.cpp')
        self.assertEqual(self.errors(), [])

    def test_status_fields(self):
        populate(self.root, self.write)
        card = (self.root / CARD).read_text(encoding='utf-8')
        self.write(CARD, card.replace('Verification: Not tested', 'Verification: Bad'))
        self.assertTrue(any('invalid Verification' in item for item in self.errors()))
        self.write(CARD, card)
        self.assertEqual(self.errors(), [])

    def test_adr_duplicate_and_supersession(self):
        self.write('docs/adr/ADR-001-old.md', '# Old\n- Status: Superseded\n- Superseded by: none')
        self.write('docs/adr/ADR-01-new.md', '# New\n- Status: Accepted')
        self.append('docs/adr/README.md', '[Old](ADR-001-old.md)\n[New](ADR-01-new.md)')
        errors = self.errors()
        self.assertTrue(any('duplicate ADR ID' in item for item in errors))
        self.assertTrue(any('replacement ADR link' in item for item in errors))
        (self.root / 'docs/adr/ADR-01-new.md').rename(self.root / 'docs/adr/ADR-002-new.md')
        self.write('docs/adr/README.md', '[Old](ADR-001-old.md)\n[New](ADR-002-new.md)')
        self.write('docs/adr/ADR-001-old.md', '# Old\n- Status: Superseded\n- Superseded by: [New](ADR-002-new.md)')
        self.assertEqual(self.errors(), [])


    def test_unavailable_adr_replacement_is_incomplete(self):
        successor = 'docs/adr/ADR-002-new.md'
        self.append('docs/adr/README.md', '[Old](ADR-001-old.md)\n[New](ADR-002-new.md)')
        self.write('docs/adr/ADR-001-old.md',
                   '# Old\n- Status: Superseded\n- Superseded by: [New](ADR-002-new.md)')
        self.write(successor, '# New\n- Status: Accepted')
        self.assertEqual(self.errors(), [])
        original = Path.read_text

        def read(path, *args, **kwargs):
            if path == self.root / successor:
                raise PermissionError('fixture unreadable')
            return original(path, *args, **kwargs)

        with patch.object(Path, 'read_text', read):
            diagnostics, _ = checker.inspect(self.root)
            self.assertEqual(diagnostics.exit_code, 2, diagnostics.items)
            self.assertFalse(diagnostics.messages('ERROR'))
            self.assertTrue(any(successor in message for message in diagnostics.messages('SKIPPED')))
        (self.root / successor).unlink()
        self.assertTrue(any('replacement ADR link' in error for error in self.errors()))

    def test_l2_subsections_require_visible_content(self):
        populate(self.root, self.write)
        original = (self.root / CARD).read_text(encoding='utf-8')
        for body in ('- TBD', '[unused]: #' + 'purpose-and-capabilities'):
            with self.subTest(body=body):
                self.write(CARD, original.replace('Lookup of existing entries.', body))
                self.assertTrue(any('ACOV-L2-SCHEMA' in error and 'empty Purpose' in error
                                    for error in self.errors()))
        self.write(CARD, original.replace('Lookup of existing entries.', '- Lookup of existing entries.'))
        self.assertEqual(self.errors(), [])

    def test_third_iar_status_token_boundaries(self):
        adr = 'docs/adr/ADR-001-cache.md'
        self.append('docs/adr/README.md', '[Cache](ADR-001-cache.md)')
        populate(self.root, self.write)
        system = CARD
        card = (self.root / system).read_text(encoding='utf-8')
        for invalid in ('Ac`pending`cepted', 'Accepted `pending`', '`pending`Accepted', 'AcPendingcepted'):
            with self.subTest(value=invalid):
                self.write(adr, '# Cache\n- Status: ' + invalid)
                self.assertTrue(any('missing/invalid ADR Status' in e for e in self.errors()))
        self.write(adr, '# Cache\n- Status: Accepted\n`- Status: Bad`\n```md\n- Status: Bad\n```')
        self.assertEqual(self.errors(), [])
        for field, value in [('Design', 'Ac`pending`cepted'), ('Implementation', 'Par`pending`tial'),
                             ('Verification', 'Not `pending`tested')]:
            self.write(system, card.replace(
                field + ': ' + {'Design': 'Accepted', 'Implementation': 'Partial', 'Verification': 'Not tested'}[field], field + ': ' + value))
            self.assertTrue(any('invalid ' + field in e for e in self.errors()))

    def test_agents_warning(self):
        self.append('AGENTS.md', 'x' * 11000)
        errors, warnings, _ = checker.check(self.root)
        self.assertEqual(errors, [])
        self.assertTrue(warnings)

    def test_escape_and_missing_entry(self):
        self.append('docs/README.md', '[escape](../../outside.md)')
        (self.root / 'ROADMAP.md').unlink()
        errors = self.errors()
        self.assertTrue(any('escapes project root' in item for item in errors))
        self.assertTrue(any('ROADMAP.md: missing entry' in item for item in errors))


if __name__ == '__main__':
    unittest.main()
