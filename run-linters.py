#!/usr/bin/env python3
"""Linting orchestration script.

Run a single linter tool by name. Designed to be called by Claude sub-agents in parallel.
Generic machinery lives in ``common_linters.linters_funcs``; this script only defines the
project-specific tool set and per-tool commands.

Usage:
    ./run-linters.py --tool <name> [<name> ...]     Run one or more tools, show a PASS/FAIL summary
    ./run-linters.py --tool <name> --group-by-files Run tool(s), group output by file
    ./run-linters.py --group-by-files               Run all tools, group output by file
    ./run-linters.py --list                         Print all tool names (one per line)
    ./run-linters.py                                Run all tools (raw output + PASS/FAIL summary, radon excluded)
"""

import re
import sys
from pathlib import Path

from common_linters.linters_defs import LINTER_TOOLS
from common_linters.linters_funcs import collect_py_files, main
from project_defs import EXCLUDED_DIRS

# Filter the shared superset to the tools this repo runs.
_FULLY_EXCLUDED: frozenset[str] = frozenset({'deadcode'})  # not used in this repo
_DEFAULT_SKIP: frozenset[str] = frozenset({'skylos'})       # slow; opt-in via --tool skylos only

TOOLS = [t for t in LINTER_TOOLS if t not in _FULLY_EXCLUDED and t not in _DEFAULT_SKIP]

# skylos (slow) and radon/freshness (informational) are excluded from default runs; all stay
# opt-in via --tool <name>. freshness: outdated packages with release age + upgrade scripts
# (needs network; fails only on a CVE with a Stable, installable fix; post-processed by common_linters.run_freshness).
ALL_TOOLS = [*TOOLS, *sorted(_DEFAULT_SKIP), 'radon', 'freshness']

# Hyphenated entry-point scripts. `pylint .` discovers files by directory traversal and skips
# hyphenated ones (they aren't importable submodules), so they must be passed as explicit file
# paths. Their module-name C0103 is suppressed by [tool.pylint.basic] module-naming-style = "any";
# every other check still applies. Snake-case scripts are already covered by the `.` traversal.
_PYLINT_ENTRY_POINTS = [
    'main-ertflix-series.py', 'main-yt-dlp.py', 'run-linters.py', 'webapp-yt-dlp.py',
    'Utils/install-git-hooks.py', 'Utils/main-fetch-mail-urls.py',
    'Utils/main-get-artists-from-trello.py', 'Utils/main-suggest-boost.py',
]


# pylint: disable-next=too-many-branches,too-many-return-statements
def build_cmd(name: str, root: Path) -> tuple[list[str], bool]:
    """Return the command line for a tool, and whether the tool always counts as passing.

    Args:
        name: The tool name, one of ALL_TOOLS.
        root: The project root folder.

    Returns:
        tuple[list[str], bool]: The command arguments, and True when the tool is informational
            (its exit code never fails the run).

    Raises:
        ValueError: When the tool name is unknown.
    """
    if name == 'ruff':
        return ['ruff', 'check', '.'], False
    if name == 'mypy':
        return ['mypy', '.'], False
    if name == 'ty':
        cmd = ['ty', 'check', '--output-format=concise']
        for ex in EXCLUDED_DIRS + ['Tests', 'Tests-Standalone']:
            cmd.extend(['--exclude', ex])
        return cmd, False
    if name == 'bandit':
        return ['bandit', '-r', '.', '-c', 'pyproject.toml'], False
    if name == 'pip-audit':
        # --skip-editable skips common-av (local editable install not on PyPI) and surfaces
        # the skip in the output. --strict is dropped because it treats --skip-editable
        # skips as failures. --format=json is post-processed by run_pip_audit (fix-version stability).
        return ['pip-audit', '--skip-editable', '--format=json'], False
    if name == 'deptry':
        return ['deptry', '.', '--no-ansi'], False
    if name == 'pydoclint':
        # Tests/ and Tests-Standalone/ excluded: pytest fixtures/patterns, split pending
        extra = ['Tests', 'Tests-Standalone']
        exclude_pattern = '|'.join(re.escape(d) for d in EXCLUDED_DIRS + extra)
        return ['pydoclint', '--config=pyproject.toml', f'--exclude={exclude_pattern}', '.'], False
    if name == 'pylint':
        # Tests/ and Tests-Standalone excluded: pytest patterns confuse pylint, split pending
        ignore_str = ','.join(EXCLUDED_DIRS + ['Tests', 'Tests-Standalone'])
        scripts = [s for s in _PYLINT_ENTRY_POINTS if (root / s).exists()]
        return ['pylint', '.'] + scripts + [f'--ignore={ignore_str}'], False
    if name == 'vulture':
        exclude_str = ','.join(EXCLUDED_DIRS)
        return ['vulture', '.', '--exclude', exclude_str, '--min-confidence', '80'], False
    if name == 'skylos':
        cmd = ['skylos', '.', '--category', 'dead_code', '--format', 'concise', '--baseline']
        for folder in EXCLUDED_DIRS + ['JS-files']:
            cmd.extend(['--exclude-folder', folder])
        return cmd, False
    if name == 'radon':
        exclude_str = ','.join(['*.venv*'] + [f'{d}/*' for d in EXCLUDED_DIRS])
        return ['radon', 'cc', '.', '-n', 'C', '--exclude', exclude_str], True
    if name == 'freshness':
        # Informational: list installed packages with a newer (stable) release on PyPI. Mirrors what
        # `pip-compile --upgrade` can actually move (pre-releases excluded). always_pass=True.
        # JSON output is post-processed by run_freshness() (age column, upgrade-script generation).
        return [sys.executable, '-m', 'pip', 'list', '--outdated', '--format=json'], True
    if name == 'pyupgrade':
        py_files = collect_py_files(root=root, excluded=EXCLUDED_DIRS)
        return ['pyupgrade', '--py311-plus'] + py_files, False
    if name == 'eslint':
        return ['node', str(root / 'node_modules' / 'eslint' / 'bin' / 'eslint.js'), 'JS-files/'], False
    if name == 'jshint':
        return ['node', str(root / 'node_modules' / 'jshint' / 'bin' / 'jshint'), 'JS-files/'], False
    raise ValueError(f'Unknown tool: {name}')


if __name__ == '__main__':
    main(root=Path(__file__).parent.resolve(), tools=TOOLS, all_tools=ALL_TOOLS,
         build_cmd=build_cmd, excluded_dirs=EXCLUDED_DIRS)
