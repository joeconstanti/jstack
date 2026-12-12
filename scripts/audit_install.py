"""Offline comparison of a project manifest, installed bytes and bundled files."""

import os
from pathlib import Path
import stat

from install import MANIFEST, PROVIDERS, SOURCE, parse_manifest, plan, record, state
from upstream import SEO_DEST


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


def audit_project(project, skills):
    root = checked_path(project)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('expected a project directory without links')
    root = Path(os.path.normpath(root))
    if root in (Path.home(), Path(root.anchor)):
        raise ValueError('expected a project directory, not home or filesystem root')
    try:
        manifest = parse_manifest(read_regular(root / MANIFEST))
    except FileNotFoundError:
        return ['unknown installation: missing manifest (unmanaged or not installed)']
    installed = manifest.get('version')
    files = manifest['files']
    seo = manifest.get('seo_files', {})
    if not isinstance(installed, str) or not installed.strip() or not files or files.keys() & seo.keys():
        raise ValueError('invalid manifest version, empty files or overlapping records')

    version = read_regular(SOURCE / 'VERSION').strip()
    expected = {key: record(value) for key, value in plan(None, skills=skills).items()}
    errors = []
    if installed != version:
        errors.append(f'version mismatch: installed {installed!r}, distribution {version!r}')

    # A single discovery link can replace all individual aliases. Never traverse it.
    for provider in PROVIDERS:
        directory = checked_path(root / provider / 'skills')
        if directory.is_symlink():
            if os.readlink(directory) != '../.agents/skills':
                raise ValueError(f'unsafe discovery link: {directory}')
            for skill in skills:
                del expected[f'{provider}/skills/{skill.name}']

    names = {skill.name for skill in skills}
    managed = {path.parent.name for path in map(Path, files)
               if path.match('.agents/skills/*/SKILL.md') and len(path.parts) == 4}
    for name in sorted(names - managed):
        errors.append(f'missing managed skill: /{name}')
    for name in sorted(managed - names):
        errors.append(f'extra managed skill outside distribution: /{name}')

    for key, saved in sorted((files | seo).items()):
        path = checked_path(root / key)
        actual = state(path)
        if actual is None:
            errors.append(f'missing: {key}')
        elif actual != saved:
            errors.append(f'locally modified: {key}')
        if key in seo:
            if saved['kind'] == 'link':
                target = f'{SEO_DEST}/skills/{path.name}'
                if saved['target'] != os.path.relpath(root / target, path.parent) or target + '/SKILL.md' not in seo:
                    errors.append(f'unsafe or unknown SEO link: {key}')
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
                print(f'{project}: unmanaged skill directory (ignored): {child.name}')
    print(f'{project}: installed {installed!r}, distribution {version!r}, '
          f'{len(managed)} managed skills, {len(seo)} SEO records checked against manifest only')
    return errors
