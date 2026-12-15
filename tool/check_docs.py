#!/usr/bin/env python3
"""Check the repository's Markdown: relative links, heading anchors and a few
facts that several pages repeat.

A relative link must point at a file or directory in the repository, and a
`#fragment` must match a heading (or an explicit id/name) of the page it points
at. External links are not fetched. Links inside code spans and fenced code
blocks are ignored, and so are targets that are plainly placeholders (they
contain `...`, `…` or `<`).

    python3 tool/check_docs.py          # exit 1 and list the problems, if any
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]

# Directories that hold generated or third-party files, never our own pages.
SKIPPED_DIRS = {'.git', '.fvm', '.dart_tool', 'build', 'android', 'ios', 'node_modules', '.ci-signing',
                'ci-output', 'smoke-output', 'artifacts'}

FENCE = re.compile(r'^(\s{0,3})(`{3,}|~{3,})')
CODE_SPAN = re.compile(r'(`+)(?!`).*?(?<!`)\1(?!`)')
HEADING = re.compile(r'^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$')
INLINE_LINK = re.compile(r'!?\[(?:[^\]\\]|\\.)*?\]\(\s*(<[^>]*>|(?:[^()\s]|\([^()\s]*\))*)(?:\s+(?:"[^"]*"|\'[^\']*\'))?\s*\)')
REFERENCE_DEF = re.compile(r'^\s{0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)')
HTML_TARGET = re.compile(r'\b(?:href|src)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', re.IGNORECASE)
HTML_ANCHOR = re.compile(r'\b(?:id|name)\s*=\s*(?:"([^"]+)"|\'([^\']+)\')', re.IGNORECASE)
SCHEME = re.compile(r'^[A-Za-z][A-Za-z0-9+.-]*:')
INLINE_MARKUP = re.compile(r'!?\[((?:[^\]\\]|\\.)*?)\]\([^)]*\)')
HTML_TAG = re.compile(r'<[^>]+>')


def markdown_files(root: Path = ROOT) -> list[Path]:
    """Every Markdown file git tracks (or would track) under root."""
    try:
        listed = subprocess.run(
            ['git', '-C', str(root), 'ls-files', '--cached', '--others', '--exclude-standard', '-z', '--', '*.md'],
            check=True, capture_output=True).stdout.decode('utf-8').split('\0')
        files = [root / name for name in listed if name]
        files = [path for path in files if path.is_file()]
    except (OSError, subprocess.CalledProcessError):
        files = [path for path in root.rglob('*.md')
                 if not SKIPPED_DIRS.intersection(path.relative_to(root).parts)]
    return sorted(files)


def visible_lines(text: str):
    """Yields (line number, line) outside fenced code blocks, with code spans
    blanked out."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        match = FENCE.match(line)
        if fence is None:
            if match:
                fence = match.group(2)[0] * len(match.group(2))
                continue
            yield number, CODE_SPAN.sub(lambda found: ' ' * len(found.group(0)), line)
        elif match and match.group(2).startswith(fence) and line.strip() == match.group(2):
            fence = None


def heading_text(raw: str) -> str:
    """The text of a heading as a reader sees it: link and image syntax reduced
    to its label, HTML tags and emphasis markers removed."""
    text = INLINE_MARKUP.sub(lambda found: found.group(1), raw)
    text = HTML_TAG.sub('', text)
    return text.replace('`', '').replace('*', '')


def slugs(raw: str) -> set[str]:
    """The anchors GitHub and GitLab derive from a heading. GitHub keeps
    repeated hyphens, GitLab collapses them, so both forms are accepted."""
    text = heading_text(raw).strip().lower()
    kept = ''.join(ch for ch in text if ch.isalnum() or ch in ' -_')
    github = kept.replace(' ', '-')
    gitlab = re.sub(r'-{2,}', '-', github).strip('-')
    return {github, gitlab}


def anchors(text: str) -> set[str]:
    """Every anchor a page offers: heading slugs (with -1, -2 … for repeats)
    and explicit id/name attributes."""
    found: set[str] = set()
    seen: dict[str, int] = {}
    for _, line in visible_lines(text):
        match = HEADING.match(line)
        if match:
            for slug in slugs(match.group(2)):
                count = seen.get(slug, 0)
                seen[slug] = count + 1
                found.add(slug if count == 0 else f'{slug}-{count}')
        for first, second in HTML_ANCHOR.findall(line):
            found.add(first or second)
    return found


def link_targets(text: str):
    """Yields (line number, target) for inline links, images, reference
    definitions and HTML href/src attributes."""
    for number, line in visible_lines(text):
        for match in INLINE_LINK.finditer(line):
            yield number, match.group(1).strip('<>')
        match = REFERENCE_DEF.match(line)
        if match:
            yield number, match.group(1).strip('<>')
        for first, second in HTML_TARGET.findall(line):
            yield number, first or second


def is_placeholder(target: str) -> bool:
    return '...' in target or '…' in target or '<' in target or '{' in target


def check_file(path: Path, root: Path = ROOT, cache: dict[Path, set[str]] | None = None) -> list[str]:
    cache = {} if cache is None else cache

    def anchors_of(page: Path) -> set[str]:
        if page not in cache:
            cache[page] = anchors(page.read_text(encoding='utf-8'))
        return cache[page]

    problems: list[str] = []
    shown = path.relative_to(root).as_posix()
    text = path.read_text(encoding='utf-8')
    for number, target in link_targets(text):
        if not target or SCHEME.match(target) or target.startswith('//') or is_placeholder(target):
            continue
        file_part, _, fragment = target.partition('#')
        file_part = unquote(file_part.split('?', 1)[0])
        if file_part.startswith('/'):
            destination = root / file_part.lstrip('/')
        elif file_part:
            destination = path.parent / file_part
        else:
            destination = path
        try:
            destination.resolve().relative_to(root.resolve())
        except ValueError:
            problems.append(f'{shown}:{number}: {target} points outside the repository')
            continue
        if not destination.exists():
            problems.append(f'{shown}:{number}: {target} does not exist')
            continue
        if fragment and destination.is_file() and destination.suffix.lower() == '.md':
            wanted = unquote(fragment).lower()
            if wanted not in anchors_of(destination):
                problems.append(f'{shown}:{number}: {target} has no heading for #{fragment}')
    return problems


def check_links(root: Path = ROOT) -> list[str]:
    cache: dict[Path, set[str]] = {}
    problems: list[str] = []
    for path in markdown_files(root):
        problems.extend(check_file(path, root, cache))
    return problems


def check_index(root: Path = ROOT) -> list[str]:
    """Every page directly under docs/ is reachable from docs/README.md."""
    index = root / 'docs/README.md'
    if not index.is_file():
        return []
    linked = set()
    for _, target in link_targets(index.read_text(encoding='utf-8')):
        if not SCHEME.match(target):
            linked.add((index.parent / unquote(target.split('#', 1)[0])).resolve())
    problems = []
    for page in sorted((root / 'docs').glob('*.md')):
        if page.name != 'README.md' and page.resolve() not in linked:
            problems.append(f'docs/README.md: {page.name} is not listed in the documentation index')
    return problems


def check_facts(root: Path = ROOT) -> list[str]:
    """Facts that several pages repeat must agree with their source."""
    problems: list[str] = []
    pin = root / '.fvmrc'
    if pin.is_file():
        version = json.loads(pin.read_text(encoding='utf-8'))['flutter']
        for name in ('README.md', 'README.zh-TW.md', 'CONTRIBUTING.md', 'docs/DEVELOPMENT.md'):
            page = root / name
            if page.is_file() and version not in page.read_text(encoding='utf-8'):
                problems.append(f'{name}: does not name the pinned Flutter {version} from .fvmrc')
    source = root / 'ci/mr7_attestation.py'
    if source.is_file():
        match = re.search(r'^STABLE_CERT = "([0-9a-f]{64})"', source.read_text(encoding='utf-8'), re.MULTILINE)
        if not match:
            problems.append('ci/mr7_attestation.py: STABLE_CERT not found, the README fingerprint cannot be checked')
        else:
            for name in ('README.md', 'README.zh-TW.md'):
                page = root / name
                if not page.is_file():
                    continue
                printed = set(re.findall(r'\b[0-9a-f]{64}\b', page.read_text(encoding='utf-8')))
                if printed and printed != {match.group(1)}:
                    problems.append(f'{name}: the CI signing certificate differs from STABLE_CERT in ci/mr7_attestation.py')
    return problems


def check_repo(root: Path = ROOT) -> list[str]:
    return check_links(root) + check_index(root) + check_facts(root)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--root', type=Path, default=ROOT, help='repository root (default: this checkout)')
    args = parser.parse_args(argv)
    root = args.root.resolve()
    problems = check_repo(root)
    for problem in problems:
        print(problem)
    count = len(markdown_files(root))
    if problems:
        print(f'{len(problems)} problem(s) in {count} Markdown files', file=sys.stderr)
        return 1
    print(f'OK: {count} Markdown files, links and anchors checked')
    return 0


if __name__ == '__main__':
    sys.exit(main())
