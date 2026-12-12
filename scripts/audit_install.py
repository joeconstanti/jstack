"""Offline comparison of a project manifest, installed bytes and bundled files."""

import json
import os
import re
from pathlib import Path
import stat

from install import MANIFEST, PROVIDERS, adapters, digest, parse_manifest, plan, record, state
from upstream import MATT_SKILLS, SEO_DEST


def checked_path(path):
    """Reject linked ancestors before inspecting the leaf, including dangling links."""
    try:
        path = path.expanduser().absolute()
    except RuntimeError as error:
        raise ValueError(f'cannot expand home directory: {path}') from error
    for parent in reversed(path.parents):
        if parent.is_symlink():
            raise ValueError(f'unsafe parent symlink: {parent}')
    return path


def read_regular(path):
    path = checked_path(path)
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f'unsafe link or non-regular file: {path}')
    return path.read_text(encoding='utf-8')


def fingerprint(records):
    """Identify the planned or recorded payload independently of the checkout."""
    return digest(json.dumps(records, sort_keys=True, separators=(',', ':')).encode())


def distribution(skills):
    return {key: record(value) for key, value in plan(None, skills=skills).items()}


def audit_project(project, skills, bundle, version):
    root = checked_path(project)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('expected a project directory without links')
    root = Path(os.path.normpath(root))
    if root in (Path.home(), Path(root.anchor)):
        raise ValueError('expected a project directory, not home or filesystem root')
    try:
        manifest = parse_manifest(read_regular(root / MANIFEST))
    except FileNotFoundError:
        raise ValueError('missing manifest (unmanaged or not installed)') from None
    installed = manifest.get('version')
    files = manifest['files']
    seo = manifest.get('seo_files', {})
    if not isinstance(installed, str) or not installed.strip() or not files or files.keys() & seo.keys():
        raise ValueError('invalid manifest version, empty files or overlapping records')

    revisions = manifest.get('upstream', {})
    if not isinstance(revisions, dict):
        raise ValueError('invalid upstream metadata')
    revision = revisions.get('mattpocock/skills')
    if 'mattpocock/skills' in revisions and (
        not isinstance(revision, str) or not re.fullmatch('[0-9a-f]{40}', revision)
    ):
        raise ValueError('invalid mattpocock/skills revision')

    expected = bundle.copy()
    names = {skill.name for skill in skills}
    errors = []
    integrity = []
    imports = []
    unmanaged = []
    # Refresh adds skills with standard adapters. Only their canonical payloads
    # come from upstream. Still check adapter bytes, aliases and required files.
    if revision:
        extras = MATT_SKILLS.keys() - names
        names.update(extras)
        expected.update({key: record(value) for key, value in adapters(None, extras).items()})
        imports.append('recorded mattpocock/skills refresh: ' + revision)
    if installed != version:
        errors.append(f'version mismatch: installed {installed!r}, distribution {version!r}')

    # A single discovery link can replace all individual aliases. Never traverse it.
    for provider in PROVIDERS:
        directory = checked_path(root / provider / 'skills')
        if directory.is_symlink():
            if os.readlink(directory) != '../.agents/skills':
                raise ValueError(f'unsafe discovery link: {directory}')
            for name in names:
                del expected[f'{provider}/skills/{name}']

    managed = {
        path.parent.name
        for path in map(Path, files)
        if path.match('.agents/skills/*/SKILL.md') and len(path.parts) == 4
    }
    if revision:
        for name in sorted(extras & managed):
            imports.append(f'extra imported skill: /{name}')
        for name in sorted(MATT_SKILLS):
            key = f'.agents/skills/{name}/LICENSE'
            if key not in files and key not in expected:
                errors.append(f'missing imported license: {key}')
    for name in sorted(names - managed):
        errors.append(f'missing managed skill: /{name}')
    for name in sorted(managed - names):
        errors.append(f'extra managed skill outside distribution: /{name}')

    for key, saved in sorted((files | seo).items()):
        path = checked_path(root / key)
        actual = state(path)
        if actual is None:
            integrity.append(f'missing: {key}')
        elif actual != saved:
            integrity.append(f'locally modified: {key}')
        if key in seo:
            if saved['kind'] == 'link':
                target = f'{SEO_DEST}/skills/{path.name}'
                if (
                    saved['target'] != os.path.relpath(root / target, path.parent)
                    or target + '/SKILL.md' not in seo
                ):
                    integrity.append(f'unsafe or unknown SEO link: {key}')
        elif revision and key.startswith('.agents/skills/') and Path(key).parts[2] in MATT_SKILLS:
            if saved != expected.get(key):
                imports.append(f'import differs from bundle: {key}')
        elif key not in expected:
            errors.append(f'outside distribution: {key}')
        elif saved != expected[key]:
            errors.append(f'manifest differs from distribution: {key}')

    for key in sorted(expected.keys() - files.keys()):
        path = checked_path(root / key)
        label = 'unmanaged' if path.is_symlink() or path.exists() else 'missing from installation'
        errors.append(f'{label}: {key}')

    directory = checked_path(root / '.agents/skills')
    if directory.is_symlink():
        raise ValueError(f'unsafe skills link: {directory}')
    if directory.is_dir():
        owned = {Path(key).parts[2] for key in files.keys() | seo.keys() if key.startswith('.agents/skills/')}
        for child in sorted(directory.iterdir()):
            if child.name not in owned and (child.is_symlink() or child.is_dir()):
                unmanaged.append(child.name)
    actions = []
    if integrity:
        actions.append('Preserve local edits and review missing paths against the saved manifest.')
    if errors:
        actions.append(
            'Compare with the intended release. Confirm ownership and preserve extras before updating.'
        )
    if imports:
        actions.append(
            'Keep imported skills and review the recorded revision separately. Reinstall can fetch new imports.'
        )
    return {
        'project': str(project),
        'status': 'drift' if errors or integrity else 'review' if imports else 'match',
        'installed': installed,
        'managed_skills': len(managed),
        'seo_records': len(seo),
        'manifest_sha256': fingerprint(files),
        'matt_revision': revision,
        'integrity': integrity,
        'drift': errors,
        'imports': imports,
        'unmanaged': unmanaged,
        'actions': actions,
    }
