"""P7.4 architecture review profile; expected directions independent of CLI."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_reviews import BASE, BODY, END, ROOT, metadata, document, parsed
from common import ContractError
from markdown_support import Markdown

DIRECTIONS = (
    'DOC_TO_CODE', 'CODE_TO_DOC', 'L1_L4', 'CONTRACT_SEMANTICS',
    'STATUS_EVIDENCE', 'NORMATIVE_ROUTES', 'ADR_TODO', 'CHECKS',
)
HEADER = '\n## Audit Coverage\n\n| Direction | Method / scope | Status | Evidence / limitations |\n| --- | --- | --- | --- |\n'
INVENTORY = '\n## Mechanism inventory\n\nMap: Cache. Production entry point: Cache; comparison in reviewed scope; no other paths inspected.\n'
GREEN_BODY = BASE + '\n## Findings\n\nNo findings established.\n' + END


def profile(**updates):
    m = metadata(type='ARCHITECTURE_REVIEW', audit_profile='ARCHITECTURE_COVERAGE', audit_scope='FULL')
    m.update(updates)
    return m


def table(overrides=None, directions=DIRECTIONS):
    overrides = overrides or {}
    return HEADER + ''.join(f'| {direction} | Scoped review | {overrides.get(direction, "COMPLETE")} | Actual scope and limits |\n' for direction in directions)


class ArchitectureProfileTest(unittest.TestCase):
    def invalid(self, m, body):
        with self.assertRaisesRegex(ContractError, 'ACOV-REVIEW-PROFILE'):
            parsed(m, body)

    def test_complete_profile_and_project_extension(self):
        parsed(profile(verdict='GREEN'), GREEN_BODY + table(directions=DIRECTIONS + ('PROJECT_DIRECTION',)) + INVENTORY)

    def test_missing_and_duplicate_direction(self):
        for directions in (DIRECTIONS[1:], DIRECTIONS + ('DOC_TO_CODE',)):
            self.invalid(profile(), BODY + table(directions=directions) + INVENTORY)

    def test_green_rejects_incomplete(self):
        for status in ('PARTIAL', 'NOT_CHECKED'):
            self.invalid(profile(verdict='GREEN'), GREEN_BODY + table({'CHECKS': status}) + INVENTORY)
        self.invalid(profile(verdict='GREEN'), GREEN_BODY + table({'PROJECT_DIRECTION': 'PARTIAL'}, DIRECTIONS + ('PROJECT_DIRECTION',)) + INVENTORY)

    def test_red_and_inconclusive_keep_incomplete_coverage(self):
        parsed(profile(), BODY + table({'CHECKS': 'PARTIAL'}) + INVENTORY)
        parsed(profile(verdict='INCONCLUSIVE'), GREEN_BODY + table({'CHECKS': 'NOT_CHECKED'}) + INVENTORY)

    def test_full_scope_rejects_exclusions(self):
        self.invalid(profile(), BODY + table({'CHECKS': 'OUT_OF_SCOPE'}) + INVENTORY)
        parsed(profile(verdict='GREEN'), GREEN_BODY + table({'ADR_TODO': 'NOT_APPLICABLE'}) + INVENTORY)

    def test_scoped_audit_cannot_exclude_either_direction(self):
        for scope in ('DELTA', 'SUBSYSTEM', 'FULL'):
            for direction in DIRECTIONS[:2]:
                for status in ('OUT_OF_SCOPE', 'NOT_APPLICABLE'):
                    with self.subTest(scope=scope, direction=direction, status=status):
                        self.invalid(profile(audit_scope=scope), BODY + table({direction: status}) + INVENTORY)
        parsed(profile(audit_scope='DELTA', verdict='GREEN'), GREEN_BODY + table({'CHECKS': 'OUT_OF_SCOPE'}) + INVENTORY)

    def test_metadata_pair_and_type(self):
        for key in ('audit_scope', 'audit_profile'):
            m = profile()
            del m[key]
            self.invalid(m, BODY + table() + INVENTORY)
        for updates in ({'type': 'CODE_REVIEW'}, {'audit_profile': 'OTHER'}, {'audit_scope': 'GLOBAL'}, {'audit_scope': None}):
            self.invalid(profile(**updates), BODY + table() + INVENTORY)

    def test_required_table_and_inventory(self):
        self.invalid(profile(), BODY + INVENTORY)
        self.invalid(profile(), BODY + table())
        self.invalid(profile(), BODY + table() + '\n## Mechanism inventory\n\n<!-- empty -->\n')
        self.invalid(profile(), BODY + table().replace('Method / scope', 'Other') + INVENTORY)
        self.invalid(profile(), BODY + table().replace('Actual scope and limits', '') + INVENTORY)
        parsed(profile(status='IN_PROGRESS', verdict='NOT_ISSUED'), BASE + table(dict.fromkeys(DIRECTIONS, 'NOT_CHECKED')))


    def test_profile_requires_visible_inventory_and_exclusion_reason(self):
        m = profile(verdict='GREEN')
        for body in ('### Registered mechanisms\n### Discovered mechanisms', '- TBD', '[unused]: detail.md'):
            with self.subTest(body=body):
                self.invalid(m, GREEN_BODY + table() + '\n## Mechanism inventory\n\n' + body)
        parsed(m, GREEN_BODY + table() + '\n## Mechanism inventory\n\n[Inventory](detail.md)')

    def test_profile_requires_exclusion_reason(self):
        m = profile(verdict='GREEN')
        self.invalid(m, GREEN_BODY + table({'ADR_TODO': 'NOT_APPLICABLE'}).replace(
            '| ADR_TODO | Scoped review | NOT_APPLICABLE | Actual scope and limits |',
            '| ADR_TODO | - | NOT_APPLICABLE | - |') + INVENTORY)

    def test_profile_rejects_malformed_duplicate_row(self):
        duplicate = 'DOC_TO_CODE | Scoped review | NOT_CHECKED | Actual limits |\n'
        self.invalid(profile(verdict='GREEN'), GREEN_BODY + table() + duplicate + INVENTORY)

    def test_ordinary_architecture_review_remains_compatible(self):
        parsed(metadata(type='ARCHITECTURE_REVIEW'), BODY)
        parsed(metadata(type='ARCHITECTURE_REVIEW'), BODY, archived=True)


class ArchitectureProfileCLITest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / 'project'
        shutil.copytree(ROOT / 'starter', self.root)

    def cli(self, *args):
        return subprocess.run([sys.executable, str(self.root / 'tools/reviews.py'), *args], cwd=self.root, text=True, capture_output=True)

    def args(self, kind):
        return ('new', 'Architecture audit', '--type', kind, '--reviewer', 'agent', '--mode', 'SELF_REVIEW', '--repository', 'project', '--commit', 'a' * 40, '--checkout', 'CLEAN', '--scope', 'Cache', '--contracts', 'Cache contract')

    def test_new_profile_initializes_all_rows(self):
        result = self.cli(*self.args('ARCHITECTURE_REVIEW'), '--audit-scope', 'SUBSYSTEM')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        path, = self.root.glob('reviews/*/REVIEW.md')
        text = path.read_text(encoding='utf-8')
        m = Markdown(text).metadata()
        self.assertEqual((m['audit_profile'], m['audit_scope']), ('ARCHITECTURE_COVERAGE', 'SUBSYSTEM'))
        rows = [line.split('|')[1].strip() for line in text.splitlines() if '| NOT_CHECKED |' in line]
        self.assertEqual(tuple(rows), DIRECTIONS)
        self.assertEqual(m['verdict'], 'NOT_ISSUED')
        for command in ('index', 'check'):
            r = self.cli(command)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_wrong_type_does_not_create_record(self):
        result = self.cli(*self.args('CODE_REVIEW'), '--audit-scope', 'FULL')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('--audit-scope requires --type ARCHITECTURE_REVIEW', result.stdout)
        self.assertFalse(list(self.root.glob('reviews/*/REVIEW.md')))

    def test_check_reports_specific_profile_error(self):
        path = self.root / 'reviews/REVIEW_001_CACHE/REVIEW.md'
        path.parent.mkdir(parents=True)
        path.write_text(document(profile(), BODY + table(directions=DIRECTIONS[1:]) + INVENTORY), encoding='utf-8')
        result = self.cli('check')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('ACOV-REVIEW-PROFILE', result.stdout)
        self.assertIn('DOC_TO_CODE', result.stdout)
        self.assertIn('REVIEW_001', result.stdout)
