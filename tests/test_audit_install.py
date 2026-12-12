import json
import subprocess
import sys
import unittest

import test_installer as helpers
from install import MANIFEST, SOURCE, digest


class InstallationAuditTests(unittest.TestCase):
    setUp = helpers.InstallerTests.setUp
    run_installer = helpers.InstallerTests.run_installer

    def install(self):
        self.run_installer()
        self.manifest = self.root / MANIFEST
        return json.loads(self.manifest.read_text())

    def audit(self, status=1, *extra):
        result = subprocess.run(
            [sys.executable, '-m', 'scripts.audit_catalog', '--project', self.root.resolve(), *extra],
            cwd=SOURCE, capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        return result.stdout + result.stderr

    def snapshot(self):
        return {path: (path.lstat().st_mtime_ns, path.readlink() if path.is_symlink()
                       else path.read_bytes() if path.is_file() else None)
                for path in self.root.rglob('*')}

    def test_current_install_and_unrelated_custom_skill(self):
        directory = self.root / '.claude/skills'
        directory.parent.mkdir()
        directory.symlink_to('../.agents/skills')
        self.install()
        custom = self.root / '.agents/skills/local/SKILL.md'
        custom.parent.mkdir()
        custom.write_text('local')
        before = self.snapshot()
        output = self.audit(0)
        self.assertIn('unmanaged skill directory (ignored): local', output)
        self.assertEqual(before, self.snapshot())

    def test_version_stale_bytes_local_edit_and_missing_are_independent(self):
        saved = self.install()
        self.audit(0)
        key = '.agents/skills/grill/SKILL.md'
        (self.root / key).write_bytes(b'previous release')
        saved['files'][key]['sha256'] = digest(b'previous release')
        saved['version'] = '0.5.0'
        self.manifest.write_text(json.dumps(saved))
        (self.root / '.agents/jstack/rules.md').write_text('local changes')
        (self.root / '.cursor/commands/check.md').unlink()
        before = self.snapshot()
        output = self.audit()
        self.assertIn("version mismatch: installed '0.5.0'", output)
        self.assertIn('manifest differs from distribution: ' + key, output)
        self.assertNotIn('locally modified: ' + key, output)
        self.assertIn('locally modified: .agents/jstack/rules.md', output)
        self.assertIn('missing: .cursor/commands/check.md', output)
        self.assertEqual(before, self.snapshot())

    def test_same_version_changed_catalog_and_unmanaged_collision(self):
        saved = self.install()
        old = '.agents/skills/retired/SKILL.md'
        key = '.agents/skills/grill/SKILL.md'
        saved['files'][old] = saved['files'].pop(key)
        self.manifest.write_text(json.dumps(saved))
        output = self.audit()
        self.assertIn('missing managed skill: /grill', output)
        self.assertIn('extra managed skill outside distribution: /retired', output)
        self.assertIn('unmanaged: ' + key, output)
        self.assertIn('missing: ' + old, output)

    def test_unknown_and_invalid_projects_do_not_hide_other_results(self):
        before = self.snapshot()
        self.assertIn('missing manifest', self.audit())
        self.assertEqual(before, self.snapshot())
        saved = self.install()
        empty = self.root / 'other'
        empty.mkdir()
        for data in ['{', '[]', '{}', json.dumps(dict(saved, version=None)),
                     json.dumps(dict(saved, schema=True)), json.dumps(dict(saved, schema=1.0)),
                     json.dumps(dict(saved, files={'.agents/skills/check/../../../outside': {}}))]:
            self.manifest.write_text(data)
            output = self.audit(1, '--project', empty.resolve())
            self.assertIn(f'{self.root.resolve()}: unknown installation', output)
            self.assertIn(f'{empty.resolve()}: unknown installation: missing manifest', output)
            self.assertEqual(self.manifest.read_text(), data)

    def test_unknown_home_does_not_hide_later_projects(self):
        output = self.audit(1, '--project', '~jstack-no-such-user-99999/project',
                            '--project', self.root.resolve())
        self.assertIn('cannot expand', output)
        self.assertEqual(output.count('missing manifest'), 2)

    def test_links_are_never_used_as_file_sources(self):
        self.install()
        link = self.root / '.claude/skills/check'
        link.unlink()
        link.symlink_to('/outside')
        self.assertIn('locally modified: .claude/skills/check', self.audit())
        file = self.root / '.agents/jstack/LICENSE'
        file.unlink()
        file.symlink_to(SOURCE / 'LICENSE')
        self.assertIn('locally modified: .agents/jstack/LICENSE', self.audit())
        directory = self.root / '.agents/skills/check'
        directory.rename(self.root / 'moved')
        directory.symlink_to(SOURCE / 'skills/check')
        self.assertIn('unsafe parent symlink', self.audit())
        self.manifest.rename(self.root / 'saved')
        self.manifest.symlink_to('../../saved')
        self.assertIn('unsafe link', self.audit())
        project = self.root / 'alias'
        project.symlink_to(self.root)
        self.assertIn('expected a project directory', self.audit(1, '--project', self.root.resolve() / 'alias'))

    def test_imported_seo_records_are_checked_separately(self):
        saved = self.install()
        key = '.agents/skills/claude-seo/skills/seo/SKILL.md'
        path = self.root / key
        path.parent.mkdir(parents=True)
        path.write_bytes(b'import')
        saved['seo_files'] = {
            key: {'kind': 'file', 'sha256': digest(b'import'), 'executable': False},
            '.agents/skills/seo': {'kind': 'link', 'target': 'claude-seo/skills/seo'},
        }
        (self.root / '.agents/skills/seo').symlink_to('claude-seo/skills/seo')
        self.manifest.write_text(json.dumps(saved))
        self.assertIn('2 SEO records', self.audit(0))
        path.write_bytes(b'custom')
        self.assertIn('locally modified: ' + key, self.audit())

    def test_fingerprint_tracks_content_and_modes_independently_of_order(self):
        from scripts.audit_install import fingerprint

        records = {'b': {'target': 'skill', 'kind': 'link'}, 'a': {'executable': False, 'sha256': 'a' * 64}}
        original = fingerprint(records)
        self.assertEqual(original, fingerprint(json.loads(json.dumps(records, sort_keys=True))))
        for key, field, value in [
            ('a', 'sha256', 'b' * 64),
            ('a', 'executable', True),
            ('b', 'target', 'other'),
        ]:
            changed = {**records, key: {**records[key], field: value}}
            self.assertNotEqual(original, fingerprint(changed))

    def test_project_list_mixed_results_repeat_without_writes(self):
        import shutil

        saved = self.install()
        clean = self.root / 'matching project'
        shutil.copytree(self.root / '.agents', clean / '.agents', symlinks=True)
        for provider in ('.claude', '.gemini', '.cursor', '.opencode'):
            shutil.copytree(self.root / provider, clean / provider, symlinks=True)
        # Same version, earlier payload. No new manifest fields required.
        key = '.agents/jstack/rules.md'
        (self.root / key).write_bytes(b'old')
        saved['files'][key]['sha256'] = digest(b'old')
        self.manifest.write_text(json.dumps(saved))
        inventory = self.root.resolve() / 'roots.txt'
        inventory.write_text('# projects\n\nmissing\nmatching project\n.\nmatching project\n')
        before = self.snapshot()
        args = ('--projects-file', inventory, '--json')
        output = self.audit(1, *args)
        self.assertEqual(output, self.audit(1, *args))
        self.assertEqual(before, self.snapshot())
        report = json.loads(output)
        stale, unknown, clean = report['projects']
        self.assertEqual([stale['status'], unknown['status'], clean['status']], ['drift', 'unknown', 'match'])
        self.assertEqual(clean['manifest_sha256'], report['bundle_sha256'])
        self.assertNotEqual(stale['manifest_sha256'], report['bundle_sha256'])
        self.assertEqual(stale['integrity'], [])
        self.assertIn('manifest differs from distribution: ' + key, stale['drift'])
        self.assertTrue(stale['actions'])

    def test_invalid_inventory_cannot_pass_or_hide_explicit_root(self):
        self.install()
        inventory = self.root.resolve() / 'roots.txt'
        inventory.write_text('# no projects')
        link = self.root.resolve() / 'linked'
        link.symlink_to(inventory)
        for path in (inventory, link, self.root.resolve() / 'missing'):
            report = json.loads(self.audit(1, '--projects-file', path, '--json'))
            self.assertIn('project list:', report['errors'][0])
            self.assertEqual(report['projects'][0]['status'], 'match')

    def test_refresh_requires_evidence_and_does_not_mask_other_changes(self):
        from install import adapters, record
        from upstream import MATT_SKILLS

        saved = self.install()
        files = saved['files']
        for name in MATT_SKILLS:
            for leaf in ('LICENSE', 'SKILL.md'):
                key = f'.agents/skills/{name}/{leaf}'
                path = self.root / key
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b'import')
                files[key] = {'kind': 'file', 'sha256': digest(b'import'), 'executable': False}
        for key, entry in adapters(None, ['grilling', 'domain-modeling']).items():
            if entry['kind'] == 'link':
                (self.root / key).symlink_to(entry['target'])
            else:
                (self.root / key).write_bytes(entry['data'])
            files[key] = record(entry)

        def report():
            self.manifest.write_text(json.dumps(saved))
            before = self.snapshot()
            result = json.loads(self.audit(1, '--json'))['projects'][0]
            self.assertEqual(before, self.snapshot())
            return result

        self.assertEqual(report()['status'], 'drift')
        saved['upstream'] = {'mattpocock/skills': 'invalid'}
        self.assertEqual(report()['status'], 'unknown')
        saved['upstream'] = {'mattpocock/skills': 'a' * 40}
        refreshed = report()
        self.assertEqual(refreshed['status'], 'review')
        self.assertEqual(refreshed['integrity'] + refreshed['drift'], [])
        self.assertEqual(refreshed['managed_skills'], 19)
        self.assertIn('extra imported skill: /grilling', refreshed['imports'])
        self.assertIn('import differs from bundle: .agents/skills/grill/SKILL.md', refreshed['imports'])
        (self.root / '.agents/skills/grill/SKILL.md').write_text('edit')
        (self.root / '.agents/skills/grilling/LICENSE').unlink()
        key = '.cursor/commands/grilling.md'
        files[key]['sha256'] = digest(b'other')
        (self.root / key).write_bytes(b'other')
        files['.agents/skills/extra/SKILL.md'] = files[key]
        changed = report()
        self.assertEqual(changed['status'], 'drift')
        self.assertIn('locally modified: .agents/skills/grill/SKILL.md', changed['integrity'])
        self.assertIn('missing: .agents/skills/grilling/LICENSE', changed['integrity'])
        self.assertIn('manifest differs from distribution: ' + key, changed['drift'])
        self.assertIn('extra managed skill outside distribution: /extra', changed['drift'])
