import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.audit_catalog import SOURCE, audit, generated_block


SKILLS = {'alpha', 'beta-test'}
README = """**Two focused workflows for testing.**
| **2 focused commands** | Example |
## Commands

| Command | Outcome |
|---------|---------|
| `/beta-test [target]` | Run `/alpha` |
| `/alpha` | Test |

Example: `/alpha` and `/other`.
| `/unrelated` | Outside the command table |
## Project Structure
├── skills/     # Two short SKILL.md workflows
"""


class CatalogAuditTests(unittest.TestCase):
    def test_only_command_names_in_the_table_count(self):
        self.assertEqual(audit(README, SKILLS), [])
        extra = README.replace('| `/alpha`', '| /legacy | Old name |\n| `/alpha`')
        self.assertEqual(audit(extra, SKILLS), ['unexpected: /legacy'])

    def test_equal_row_count_can_hide_drift(self):
        for name, problem in [('alpha', 'duplicate: /alpha'), ('old', 'unexpected: /old')]:
            with self.subTest(name=name):
                changed = README.replace('/beta-test', '/' + name)
                self.assertEqual(audit(changed, SKILLS), ['missing: /beta-test', problem])

    def test_each_advertised_total_must_match(self):
        for phrase in ('focused workflows', 'focused commands', 'short SKILL.md workflows'):
            with self.subTest(phrase=phrase):
                changed = README.replace('Two ' + phrase, 'One ' + phrase).replace(
                    '2 ' + phrase, '1 ' + phrase
                )
                self.assertEqual(audit(changed, SKILLS), [f'{phrase}: advertised 1, expected 2'])

    def test_incomplete_or_ambiguous_input_fails(self):
        for text in (
            README.replace('Two focused', 'Some focused'),
            README.replace('## Commands', ''),
            README * 2,
        ):
            self.assertTrue(audit(text, SKILLS))
        start, end = '<!-- repo-sync:start -->', '<!-- repo-sync:end -->'
        for note in (README, start + README, end + start, (start + README + end) * 2):
            with self.assertRaises(ValueError):
                generated_block(note)

    def test_checkout_and_explicit_note_are_checked_read_only(self):
        command = [sys.executable, '-m', 'scripts.audit_catalog']
        result = subprocess.run(command, cwd=SOURCE, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        with tempfile.TemporaryDirectory() as temp:
            note = Path(temp).resolve() / 'example note.md'
            command.extend(['--note', str(note)])
            readme = (SOURCE / 'README.md').read_text(encoding='utf-8')
            for name, status in [('pull', 0), ('retired', 1)]:
                block = readme.replace('`/pull`', f'`/{name}`')
                data = (
                    f'{README}\n<!-- repo-sync:start -->\n{block}\n<!-- repo-sync:end -->\n{README}'.encode()
                )
                note.write_bytes(data)
                result = subprocess.run(command, cwd=SOURCE, capture_output=True, text=True)
                self.assertEqual(result.returncode, status, result.stderr)
                if status:
                    self.assertIn('repo note: missing: /pull', result.stderr)
                    self.assertIn('repo note: unexpected: /retired', result.stderr)
                self.assertEqual(note.read_bytes(), data)
