"""P7.2 normative-route regressions (fixture expectations independent of checker)."""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'starter/tools'))
import docs
from architecture_fixture import CARD, populate

AGENTS = 'AGENTS.md'
PLAYBOOK = 'docs/development/PLAYBOOK.md'
DEV_INDEX = 'docs/development/README.md'
DOC_INDEX = 'docs/README.md'
PERFORMANCE = 'docs/development/PERFORMANCE.md'
WF21_ROW = '| Архитектурная и документационная ревизия | [WF-21](#wf-21-architecture-and-documentation-audit) |\n'


class NormativeCoverageTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'project'
        shutil.copytree(ROOT / 'starter', self.root)

    def read(self, name):
        return (self.root / name).read_text(encoding='utf-8')

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def change(self, name, old, new):
        text = self.read(name)
        self.assertIn(old, text)
        self.write(name, text.replace(old, new, 1))

    def check(self, code=0, diagnostic=None, path=None, detail=None, level='ERROR'):
        result, _ = docs.inspect(self.root)
        self.assertEqual(result.exit_code, code, result.items)
        if diagnostic:
            self.assertTrue(any(diagnostic in msg and (path is None or path in msg)
                                and (detail is None or detail in msg)
                                for msg in result.messages(level)), result.items)
        return result

    def test_b01_baseline(self):
        self.check()

    def test_b02_missing_document(self):
        (self.root / PERFORMANCE).unlink()
        self.check(1, 'ACOV-NORM-MISSING', PERFORMANCE)

    def test_b03_delete_document_and_all_link_uses(self):
        (self.root / PERFORMANCE).unlink()
        # Remove links, not the independent requirement, from all real docs.
        for path in self.root.rglob('*.md'):
            text = path.read_text(encoding='utf-8')
            edited = re.sub(r'\[[^\]\n]+\]\((?:[^)\n]*/)?PERFORMANCE\.md(?:#[^)]*)?\)', 'PERFORMANCE', text)
            if text != edited:
                path.write_text(edited, encoding='utf-8')
        self.check(1, 'ACOV-NORM-MISSING', PERFORMANCE)

    def remove_wf21(self):
        text = self.read(PLAYBOOK)
        start = text.index('## WF-21 Architecture and documentation audit')
        end = text.index('## Граница методологии', start)
        self.write(PLAYBOOK, text[:start] + text[end:])

    def test_b04_missing_wf(self):
        self.remove_wf21()
        self.check(1, 'ACOV-WF-MISSING', PLAYBOOK, 'WF-21')

    def test_b05_missing_wf_and_selection(self):
        self.remove_wf21()
        self.change(PLAYBOOK, WF21_ROW, '')
        self.check(1, 'ACOV-WF-MISSING', PLAYBOOK, 'WF-21')

    def test_b06_duplicate_wf_and_row(self):
        original = self.read(PLAYBOOK)
        self.change(PLAYBOOK, WF21_ROW, WF21_ROW * 2)
        self.check(1, 'ACOV-WF-DUP', PLAYBOOK, 'WF-21')
        self.write(PLAYBOOK, original.replace('## Граница методологии',
                                             '## WF-21 Duplicate\n\n## Граница методологии'))
        self.check(1, 'ACOV-WF-DUP', PLAYBOOK, 'WF-21')

    def test_b07_other_entrypoints_do_not_replace_l0(self):
        # Keep all files and their other indexes; remove the sole agent entry.
        self.write(AGENTS, '# Agent instructions\n\n## Project normative routes\n\n'
                   '| Scope | Required document |\n| --- | --- |\n')
        self.check(1, 'ACOV-L0-ROUTE', AGENTS, 'unreachable from AGENTS.md')

    def test_b08_indirect_normative_route(self):
        self.assertNotIn('PERFORMANCE.md', self.read(AGENTS))
        self.check()

    def test_b09_unreadable_mandatory_document(self):
        original = Path.read_text
        unavailable = self.root / PERFORMANCE
        def read(path, *args, **kwargs):
            if path == unavailable:
                raise PermissionError('fixture unreadable')
            return original(path, *args, **kwargs)
        with patch.object(Path, 'read_text', read):
            result = self.check(2, 'ACOV-UNAVAILABLE', PERFORMANCE, level='SKIPPED')
            self.assertFalse(result.messages('ERROR'))

    def test_required_reading_scope_and_fake_link(self):
        original = self.read(PLAYBOOK)
        start = original.index('## WF-21 ')
        part = original[start:]
        actual = '[DOCUMENTATION](DOCUMENTATION.md)'
        self.assertIn(actual, part)
        for fake in ('`' + actual + '`', '<!-- ' + actual + ' -->', 'DOCUMENTATION'):
            with self.subTest(fake=fake):
                self.write(PLAYBOOK, original[:start] + part.replace(actual, fake, 1))
                self.check(1, 'ACOV-WF-SCHEMA', PLAYBOOK, 'WF-21: required link to docs/development/DOCUMENTATION.md')
        # A link elsewhere in the same workflow is not Required reading.
        self.write(PLAYBOOK, original[:start] + part.replace(actual, 'DOCUMENTATION', 1)
                   .replace('### Procedure', '### Procedure\n\n' + actual, 1))
        self.check(1, 'ACOV-WF-SCHEMA', PLAYBOOK, 'WF-21: required link to docs/development/DOCUMENTATION.md')

    def test_required_heading_and_selection_anchor(self):
        original = self.read(PLAYBOOK)
        start = original.index('## WF-21 ')
        self.write(PLAYBOOK, original[:start] + original[start:].replace('### Permissions', '### Rights', 1))
        self.check(1, 'ACOV-WF-SCHEMA', PLAYBOOK, 'WF-21: expected one Permissions')
        self.write(PLAYBOOK, original.replace(WF21_ROW, WF21_ROW.replace('#wf-21-architecture-and-documentation-audit', '#wf-20-evidence-unavailable')))
        self.check(1, 'ACOV-WF-SCHEMA', PLAYBOOK, 'WF-21: wrong workflow selection anchor')

    def test_l0_actual_link_required(self):
        original = self.read(AGENTS)
        token = '[TODO policy](docs/development/TODO_MANAGEMENT_POLICY.md)'
        self.assertIn(token, original)
        for substitute in ('`' + token + '`', '<!-- ' + token + ' -->',
                           'TODO policy\n\n   [unused]: docs/development/TODO_MANAGEMENT_POLICY.md'):
            with self.subTest(substitute=substitute):
                self.write(AGENTS, original.replace(token, substitute))
                self.check(1, 'ACOV-L0-ROUTE', AGENTS, 'TODO_MANAGEMENT_POLICY.md')

    def test_indented_code_does_not_supply_l0_playbook_entry(self):
        original = self.read(AGENTS)
        entry = '[PLAYBOOK](docs/development/PLAYBOOK.md#выбор-сценария)'
        self.assertIn(entry, original)
        without_entry = original.replace(entry, 'PLAYBOOK')
        for indent in ('    ', '\t'):
            with self.subTest(indent=indent):
                self.write(AGENTS, without_entry.rstrip() + '\n\n' + indent + entry + '\n')
                self.check(1, 'ACOV-L0-ROUTE', AGENTS, 'workflow selection:')
        # Four spaces in a list item can still introduce a real link.
        self.write(AGENTS, without_entry + '\n- Workflow reference:\n\n    ' + entry + '\n')
        self.check()

    def test_indented_code_table_does_not_supply_l2_references(self):
        populate(self.root, self.write)
        original = self.read(CARD)
        start = original.index('| Role | Reference |')
        self.write(CARD, original[:start] + '\n'.join('    ' + line for line in original[start:].splitlines()) + '\n')
        self.check(1, 'ACOV-L2-SCHEMA', CARD, 'expected one table')

    def test_project_route_and_extensions(self):
        original = self.read(AGENTS)
        self.write('project/BUILD.md', '# Actual project build rule\n')
        self.write(AGENTS, original + '| Project build | [Build](project/BUILD.md) |\n')
        self.check()
        self.write(AGENTS, original + '| Project build | [Build](https://example.invalid/build) |\n')
        self.check(1, 'ACOV-L0-ROUTE', AGENTS, 'local Markdown')
        self.write(AGENTS, original + '| Project build | [Build](project/BUILD.md) |\n')
        (self.root / 'project/BUILD.md').unlink()
        self.check(1, 'ACOV-L0-ROUTE', AGENTS)


    def test_required_project_document_checks_links_and_fences(self):
        self.write(AGENTS, self.read(AGENTS) + '| Project build | [Build](project/BUILD.md) |\n')
        self.write('project/compiler.md', '# Compiler\n')
        self.write('project/BUILD.md', '# Build\n\n[Compiler](compiler.md)\n')
        self.check()
        for content, diagnostic in (('[Compiler](MISSING.md)', 'MISSING.md'),
                                    ('```text', 'unclosed Markdown fence')):
            with self.subTest(content=content):
                self.write('project/BUILD.md', '# Build\n\n' + content + '\n')
                self.check(1, diagnostic, 'project/BUILD.md')

    def test_workflow_requires_visible_procedure(self):
        original = self.read(PLAYBOOK)
        start = original.index('### Procedure', original.index('## WF-21 '))
        end = original.index('### Checkpoints', start)
        for body in ('[unused]: DOCUMENTATION.md', '- TBD'):
            with self.subTest(body=body):
                self.write(PLAYBOOK, original[:start] + '### Procedure\n\n' + body + '\n\n' + original[end:])
                self.check(1, 'ACOV-WF-SCHEMA', PLAYBOOK, 'WF-21: empty Procedure')
        self.write(PLAYBOOK, original[:start] + '### Procedure\n\n[Method][used]\n\n'
                   '[used]: DOCUMENTATION.md\n\n' + original[end:])
        self.check()

    def test_project_extra_workflow(self):
        original = self.read(PLAYBOOK)
        extra = ('## WF-22 Project build\n\n### Trigger\n\nBuild request.\n\n'
                 '### Required reading\n\n[Build](BUILD.md)\n\n'
                 '### Preconditions\n\nKnown target.\n\n### Permissions\n\nAuthorized build.\n\n'
                 '### Procedure\n\nUse configured build.\n\n### Checkpoints\n\nRecord result.\n\n'
                 '### Result\n\nBuild record.\n\n### Exceptions\n\nUnavailable means blocker.\n\n')
        updated = original.replace(WF21_ROW, WF21_ROW + '| Project build | [WF-22](#wf-22-project-build) |\n').replace('## Граница методологии', extra + '## Граница методологии')
        self.write(PLAYBOOK, updated)
        self.check()
        self.write(PLAYBOOK, updated.replace('[Build](BUILD.md)', 'Build'))
        self.check(1, 'ACOV-WF-SCHEMA', PLAYBOOK, 'WF-22: no confirmed local reading link')

    def test_index_membership(self):
        populate(self.root, self.write)
        self.check()
        index = 'docs/architecture/systems/README.md'
        self.change(index, '[CACHE](CACHE.md)', 'CACHE')
        self.check(1, 'ACOV-INDEX', index, CARD)

    def test_activated_review_inventory_needs_route(self):
        self.write('REVIEW_INVENTORY.md', '# Reviews\n')
        self.check(1, 'ACOV-L0-ROUTE', AGENTS, 'REVIEW_INVENTORY.md unreachable')
        self.write(DOC_INDEX, self.read(DOC_INDEX) + '\n[Reviews](../REVIEW_INVENTORY.md)\n')
        self.check()

    def test_l0_playbook_link_must_reach_selection(self):
        original = self.read(AGENTS)
        entry = PLAYBOOK + '#выбор-сценария'
        self.assertIn(entry, original)
        self.check()
        self.write(AGENTS, original.replace(entry, PLAYBOOK))
        self.check()
        for fragment in ('#wf-08-validate-and-close', '#общий-вход-и-checkpoint'):
            with self.subTest(fragment=fragment):
                self.write(AGENTS, original.replace(entry, PLAYBOOK + fragment))
                self.check(1, 'ACOV-L0-ROUTE', AGENTS, 'PLAYBOOK.md')

    def test_unreadable_playbook_preserves_route_uncertainty(self):
        original_read = Path.read_text
        playbook = self.root / PLAYBOOK
        original_agents = self.read(AGENTS)

        def read(path, *args, **kwargs):
            if path == playbook:
                raise PermissionError('fixture unreadable')
            return original_read(path, *args, **kwargs)

        with patch.object(Path, 'read_text', read):
            normal = self.check(2, 'ACOV-UNAVAILABLE', AGENTS, 'workflow selection:', level='SKIPPED')
            self.assertFalse(normal.messages('ERROR'))

            without_entry = re.sub(r'\[([^\]]+)\]\(docs/development/PLAYBOOK\.md(?:#[^)]+)?\)',
                                   r'\1', original_agents)
            self.assertNotEqual(without_entry, original_agents)
            self.write(AGENTS, without_entry)
            no_route = self.check(1, 'ACOV-L0-ROUTE', AGENTS, 'workflow selection:')
            self.assertTrue(any(PLAYBOOK in item for item in no_route.messages('SKIPPED')))

            self.write(AGENTS, original_agents)
            (self.root / PERFORMANCE).unlink()
            mixed = self.check(1, 'ACOV-NORM-MISSING', PERFORMANCE)
            self.assertTrue(any('workflow selection:' in item for item in mixed.messages('SKIPPED')))
            self.assertFalse(any('workflow selection:' in item for item in mixed.messages('ERROR')))

    def test_unrelated_tentative_link_does_not_hide_unreachable_review_index(self):
        self.write('REVIEW_INVENTORY.md', '# Reviews\n')
        self.write('README.md', self.read('README.md') + '\n[Reviews](REVIEW_INVENTORY.md)\n')
        self.check(1, 'ACOV-L0-ROUTE', AGENTS, 'REVIEW_INVENTORY.md unreachable')
        self.write('PROGRESS.md', self.read('PROGRESS.md') +
                   '\n[Optional complex anchor](docs/README.md#overview%2Eextra)\n')
        self.check(1, 'ACOV-L0-ROUTE', AGENTS, 'REVIEW_INVENTORY.md unreachable')

    def test_tentative_route_can_reach_only_its_downstream_targets(self):
        self.write('REVIEW_INVENTORY.md', '# Reviews\n')
        self.write('project/BRIDGE.md', '# Bridge\n\n[Reviews](../REVIEW_INVENTORY.md)\n')
        self.write('PROGRESS.md', self.read('PROGRESS.md') +
                   '\n[Possible route](project/BRIDGE.md#overview%2Eextra)\n')
        self.check(2, 'ACOV-UNAVAILABLE', AGENTS, 'REVIEW_INVENTORY.md unknown', level='SKIPPED')

    def test_unsupported_required_anchor_is_incomplete(self):
        self.change(AGENTS, '[TODO policy](docs/development/TODO_MANAGEMENT_POLICY.md)',
                    '[TODO policy](docs/development/TODO_MANAGEMENT_POLICY.md#some%20heading)')
        result = self.check(2, 'ACOV-UNAVAILABLE', AGENTS, 'TODO_MANAGEMENT_POLICY.md', level='SKIPPED')
        self.assertFalse(result.messages('ERROR'))

    def test_read_only(self):
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.check()
        after = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)


if __name__ == '__main__':
    unittest.main()
