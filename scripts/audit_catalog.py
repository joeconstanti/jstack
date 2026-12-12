"""Compare the bundled jstack catalog with its README and optional repo note and projects."""

import argparse
import json
from collections import Counter
from pathlib import Path
import re
import sys

from install import SOURCE, validate_release
from scripts.audit_install import audit_project, distribution, fingerprint, read_regular


NUMBERS = (
    'zero one two three four five six seven eight nine ten eleven twelve '
    'thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'
).split()


def generated_block(note):
    start, end = '<!-- repo-sync:start -->', '<!-- repo-sync:end -->'
    if note.count(start) != 1 or note.count(end) != 1 or note.index(start) > note.index(end):
        raise ValueError('Expected one complete repo-sync block.')
    return note.partition(start)[2].partition(end)[0]


def audit(text, skills):
    """Check only the command table and the three advertised totals."""
    sections = re.split(r'^## Commands[ \t]*$', text, flags=re.M)
    if len(sections) != 2:
        return ['expected one Commands section']
    commands = sections[1].lstrip().partition('\n\n')[0]
    rows = Counter(re.findall(r'^[ \t]*\|[ \t]*`?/([^\s`|]+)', commands, re.M))
    errors = []
    for label, names in (
        ('missing', skills - rows.keys()),
        ('duplicate', {name for name, count in rows.items() if count > 1}),
        ('unexpected', rows.keys() - skills),
    ):
        if names:
            errors.append(f'{label}: ' + ', '.join('/' + name for name in sorted(names)))

    for phrase in ('focused workflows', 'focused commands', 'short SKILL.md workflows'):
        counts = re.findall(r'(?:\*\*|# )(\S+) ' + re.escape(phrase) + r'\b', text)
        if len(counts) != 1:
            errors.append(f'expected one count for "{phrase}"')
            continue
        value = counts[0].lower()
        count = NUMBERS.index(value) if value in NUMBERS else value
        if str(count) != str(len(skills)):
            errors.append(f'{phrase}: advertised {count}, expected {len(skills)}')
    return errors


def project_list(path):
    roots = []
    for row in read_regular(path).splitlines():
        row = row.strip()
        if row and not row.startswith('#'):
            roots.append(path.expanduser().parent / row)
    if not roots:
        raise ValueError('empty project list')
    return roots


def print_project(result, version):
    project = result['project']
    if result['status'] == 'unknown':
        print(f"{project}: unknown installation: {result['error']}", file=sys.stderr)
        return
    print(
        f"{project}: {result['status']}, installed {result['installed']!r}, distribution {version!r}, "
        f"{result['managed_skills']} managed skills, {result['seo_records']} SEO records checked against manifest only"
    )
    for name in result['unmanaged']:
        print(f'{project}: unmanaged skill directory (ignored): {name}')
    for category in ('integrity', 'drift', 'imports', 'actions'):
        for item in result[category]:
            print(f'{project}: {item}', file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--note', type=Path, help='Also read the repo-sync block in this file')
    parser.add_argument(
        '--project',
        type=Path,
        action='append',
        default=[],
        help='Compare an installed project root (repeat for more projects)',
    )
    parser.add_argument('--projects-file', type=Path, help='One project per line, relative to this list')
    parser.add_argument('--json', action='store_true', help='Print a deterministic JSON report')
    args = parser.parse_args()
    try:
        catalog = validate_release()
        skills = {skill.name for skill in catalog}
        version = read_regular(SOURCE / 'VERSION').strip()
        bundle = distribution(catalog)
        errors = ['README.md: ' + error for error in audit(read_regular(SOURCE / 'README.md'), skills)]
    except (OSError, ValueError) as error:
        if args.json:
            print(json.dumps({'errors': [str(error)], 'projects': []}))
        else:
            print(error, file=sys.stderr)
        return 1
    if args.note:
        try:
            block = generated_block(read_regular(args.note))
            errors.extend('repo note: ' + error for error in audit(block, skills))
        except (OSError, ValueError) as error:
            errors.append(f'repo note: {error}')
    if args.projects_file:
        try:
            listed = dict.fromkeys(project_list(args.projects_file))
            args.project.extend(root for root in listed if root not in args.project)
        except (OSError, ValueError) as error:
            errors.append(f'project list: {error}')
    results = []
    for project in args.project:
        try:
            results.append(audit_project(project, catalog, bundle, version))
        except (OSError, ValueError, RecursionError) as error:
            results.append({'project': str(project), 'status': 'unknown', 'error': str(error)})

    failed = bool(errors) or any(item['status'] != 'match' for item in results)
    identity = fingerprint(bundle)
    if args.json:
        print(
            json.dumps(
                {
                    'version': version,
                    'bundle_sha256': identity,
                    'skills': sorted(skills),
                    'errors': errors,
                    'projects': results,
                },
                sort_keys=True,
                indent=2,
            )
        )
    else:
        print(f'Bundle {version} SHA-256 {identity}')
        for result in results:
            print_project(result, version)
        for error in errors:
            print(error, file=sys.stderr)
        if not failed:
            sources = 'README.md and repo note' if args.note else 'README.md'
            print(f'Catalog matches {sources} ({len(skills)} skills).')
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
