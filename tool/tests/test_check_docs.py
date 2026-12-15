"""Checks for the Markdown link and fact checker (tool/check_docs.py), and
that the repository's own pages pass it."""
from __future__ import annotations

import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_docs  # noqa: E402


def write(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    return path


class SlugTest(unittest.TestCase):
    def test_plain_heading(self) -> None:
        self.assertIn('build-from-source', check_docs.slugs('Build from source'))

    def test_punctuation_is_dropped(self) -> None:
        self.assertIn('what-mergeline-is-not', check_docs.slugs('What Mergeline is not?'))
        self.assertIn('claudemd', check_docs.slugs('`CLAUDE.md`'))

    def test_github_keeps_and_gitlab_collapses_repeated_hyphens(self) -> None:
        found = check_docs.slugs('Run / build')
        self.assertIn('run--build', found)
        self.assertIn('run-build', found)

    def test_link_in_heading_uses_its_label(self) -> None:
        self.assertIn('see-the-plan', check_docs.slugs('See [the plan](docs/PLAN_STATUS.md)'))

    def test_chinese_heading(self) -> None:
        self.assertIn('隱私與安全', check_docs.slugs('隱私與安全'))

    def test_repeated_headings_get_a_number(self) -> None:
        found = check_docs.anchors('# Notes\n\n## Notes\n')
        self.assertTrue({'notes', 'notes-1'} <= found)

    def test_explicit_ids_count(self) -> None:
        self.assertIn('top', check_docs.anchors('<a id="top"></a>\n'))
        self.assertIn('old', check_docs.anchors("<a name='old'></a>\n"))


class ExtractionTest(unittest.TestCase):
    def targets(self, text: str) -> list[str]:
        return [target for _, target in check_docs.link_targets(text)]

    def test_inline_links_images_and_html(self) -> None:
        text = '[a](one.md) ![b](two.png "title") <img src="three.jpg"> <a href=\'four.md#x\'>x</a>\n'
        self.assertEqual(self.targets(text), ['one.md', 'two.png', 'three.jpg', 'four.md#x'])

    def test_reference_definition(self) -> None:
        self.assertEqual(self.targets('[ref]: docs/CI.md#runners\n'), ['docs/CI.md#runners'])

    def test_parentheses_inside_a_target(self) -> None:
        self.assertEqual(self.targets('[a](page_(old).md)\n'), ['page_(old).md'])

    def test_code_is_ignored(self) -> None:
        text = 'See `[x](missing.md)`.\n\n```sh\n[y](also-missing.md)\n```\n\n~~~\n[z](gone.md)\n~~~\n[kept](here.md)\n'
        self.assertEqual(self.targets(text), ['here.md'])

    def test_a_longer_fence_is_not_closed_by_a_shorter_one(self) -> None:
        text = '````md\n```\n[inside](missing.md)\n```\n````\n[after](here.md)\n'
        self.assertEqual(self.targets(text), ['here.md'])

    def test_heading_inside_a_fence_is_not_an_anchor(self) -> None:
        self.assertNotIn('not-a-heading', check_docs.anchors('```\n# Not a heading\n```\n'))


class CheckFileTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def problems(self, text: str, name: str = 'README.md') -> list[str]:
        return check_docs.check_file(write(self.root, name, text), self.root)

    def test_good_links_pass(self) -> None:
        write(self.root, 'docs/CI.md', '# CI\n\n## Android signing lanes\n')
        write(self.root, 'docs/media/a.png', 'x')
        text = ('# Title\n\n## Install\n\n[ci](docs/CI.md#android-signing-lanes) [up](#install) '
                '[dir](docs/) ![i](docs/media/a.png) [web](https://example.com/x#y) [mail](mailto:a@example.com)\n')
        self.assertEqual(self.problems(text), [])

    def test_missing_file_is_reported_with_its_line(self) -> None:
        found = self.problems('# T\n\n[gone](docs/GONE.md)\n')
        self.assertEqual(found, ['README.md:3: docs/GONE.md does not exist'])

    def test_missing_anchor_is_reported(self) -> None:
        write(self.root, 'docs/CI.md', '# CI\n')
        found = self.problems('[ci](docs/CI.md#runners)\n[self](#nowhere)\n')
        self.assertEqual(len(found), 2)
        self.assertIn('#runners', found[0])
        self.assertIn('#nowhere', found[1])

    def test_relative_to_the_page_not_the_root(self) -> None:
        write(self.root, 'CHANGELOG.md', '# Changelog\n')
        self.assertEqual(self.problems('[c](../CHANGELOG.md)\n[bad](CHANGELOG.md)\n', 'docs/README.md'),
                         ['docs/README.md:2: CHANGELOG.md does not exist'])

    def test_link_out_of_the_repository_is_reported(self) -> None:
        found = self.problems('[out](../elsewhere.md)\n')
        self.assertEqual(len(found), 1)
        self.assertIn('outside the repository', found[0])

    def test_placeholders_and_encoded_names(self) -> None:
        write(self.root, 'docs/My page.md', '# P\n')
        text = '[p](/uploads/...) [q](path/….md) [r](<docs/My page.md>) [s](docs/My%20page.md)\n'
        self.assertEqual(self.problems(text), [])

    def test_anchor_case_and_gitlab_form(self) -> None:
        write(self.root, 'docs/A.md', '# A\n\n## Run / build\n')
        self.assertEqual(self.problems('[a](docs/A.md#run--build) [b](docs/A.md#run-build) [c](docs/A.md#Run-Build)\n'), [])


class IndexAndFactsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def test_unlisted_page_is_reported(self) -> None:
        write(self.root, 'docs/README.md', '# Docs\n\n[CI](CI.md)\n')
        write(self.root, 'docs/CI.md', '# CI\n')
        write(self.root, 'docs/NEW.md', '# New\n')
        write(self.root, 'docs/plans/deep.md', '# Deep\n')
        self.assertEqual(check_docs.check_index(self.root),
                         ['docs/README.md: NEW.md is not listed in the documentation index'])

    def test_flutter_pin_must_appear(self) -> None:
        write(self.root, '.fvmrc', '{"flutter": "9.9.9"}')
        write(self.root, 'README.md', 'Flutter is pinned to 9.9.9.\n')
        write(self.root, 'CONTRIBUTING.md', 'Flutter 1.2.3.\n')
        self.assertEqual(check_docs.check_facts(self.root),
                         ['CONTRIBUTING.md: does not name the pinned Flutter 9.9.9 from .fvmrc'])

    def test_fingerprint_must_match_the_code(self) -> None:
        good, bad = 'a' * 64, 'b' * 64
        write(self.root, 'ci/mr7_attestation.py', f'STABLE_CERT = "{good}"\n')
        write(self.root, 'README.md', f'```text\n{good}\n```\n')
        write(self.root, 'README.zh-TW.md', f'```text\n{bad}\n```\n')
        self.assertEqual(check_docs.check_facts(self.root),
                         ['README.zh-TW.md: the CI signing certificate differs from STABLE_CERT in ci/mr7_attestation.py'])

    def test_missing_constant_is_reported_not_skipped(self) -> None:
        write(self.root, 'ci/mr7_attestation.py', 'OTHER = 1\n')
        found = check_docs.check_facts(self.root)
        self.assertEqual(len(found), 1)
        self.assertIn('STABLE_CERT not found', found[0])


class RepositoryTest(unittest.TestCase):
    def test_repository_pages_pass(self) -> None:
        self.assertEqual(check_docs.check_repo(), [], 'run python3 tool/check_docs.py and fix what it lists')

    def test_the_checker_sees_the_main_pages(self) -> None:
        names = {path.relative_to(check_docs.ROOT).as_posix() for path in check_docs.markdown_files()}
        for name in ('README.md', 'README.zh-TW.md', 'CONTRIBUTING.md', 'SECURITY.md', 'docs/README.md',
                     'docs/ARCHITECTURE.md', 'docs/DEVELOPMENT.md'):
            self.assertIn(name, names)

    def test_the_readme_prints_the_fingerprint_the_fact_check_compares(self) -> None:
        # Guards the fact check against passing because it found nothing to compare.
        text = (check_docs.ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertEqual(len(set(check_docs.re.findall(r'\b[0-9a-f]{64}\b', text))), 1)

    def test_both_readmes_have_the_same_sections(self) -> None:
        def sections(name: str) -> int:
            text = (check_docs.ROOT / name).read_text(encoding='utf-8')
            return sum(1 for _, line in check_docs.visible_lines(text) if line.startswith('## '))
        self.assertEqual(sections('README.md'), sections('README.zh-TW.md'),
                         'README.md and README.zh-TW.md should change together')

    def test_main_exit_codes(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(check_docs.main([]), 0)
            with tempfile.TemporaryDirectory() as temp:
                write(Path(temp), 'README.md', '[gone](GONE.md)\n')
                self.assertEqual(check_docs.main(['--root', temp]), 1)
        self.assertIn('README.md:1: GONE.md does not exist', out.getvalue())
        self.assertIn('1 problem(s)', err.getvalue())


if __name__ == '__main__':
    unittest.main()
