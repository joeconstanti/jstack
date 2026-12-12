"""Compare the bundled jstack catalog with its README and optional repo note and projects."""

import argparse
from collections import Counter
from pathlib import Path
import re
import sys

from install import SOURCE, validate_release
from scripts.audit_install import audit_project, read_regular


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--note', type=Path, help='Also read the repo-sync block in this file')
    parser.add_argument('--project', type=Path, action='append', default=[],
                        help='Compare an installed project root (repeat for more projects)')
    args = parser.parse_args()
    try:
        catalog = validate_release()
        skills = {skill.name for skill in catalog}
        errors = ['README.md: ' + error for error in audit(read_regular(SOURCE / 'README.md'), skills)]
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    if args.note:
        try:
            block = generated_block(read_regular(args.note))
            errors.extend('repo note: ' + error for error in audit(block, skills))
        except (OSError, ValueError) as error:
            errors.append(f'repo note: {error}')
    for project in args.project:
        try:
            errors.extend(f'{project}: {error}' for error in audit_project(project, catalog))
        except (OSError, ValueError, RecursionError) as error:
            errors.append(f'{project}: unknown installation: {error}')
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    sources = 'README.md and repo note' if args.note else 'README.md'
    print(f'Catalog matches {sources} ({len(skills)} skills).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
