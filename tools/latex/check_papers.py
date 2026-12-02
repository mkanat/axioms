#!/usr/bin/env python3
"""Check that each committed paper's .tex and .pdf match its Markdown source.

Regenerates the .tex of every paper whose .tex is tracked and compares it with
the file on disk. Also requires a paper's .pdf to be staged whenever its .tex
is, because the .tex alone cannot show whether the .pdf was rebuilt.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

from build import DEFAULT_PAPERS, REPO_ROOT, render_tex


def _git_lines(*args: str) -> set[str]:
    out = subprocess.check_output(["git", *args], cwd=REPO_ROOT, text=True)
    return set(out.splitlines())


def main() -> int:
    """Report each out-of-date paper and return 1 if there are any."""
    tracked = _git_lines("ls-files")
    staged = _git_lines("diff", "--cached", "--name-only")
    problems: list[str] = []

    with tempfile.TemporaryDirectory(prefix="axioms-check-") as tmp:
        tmp_dir = Path(tmp)
        for md_path in DEFAULT_PAPERS:
            tex_path = md_path.with_suffix(".tex")
            tex_name = tex_path.relative_to(REPO_ROOT).as_posix()
            if tex_name not in tracked:
                continue

            fresh = tmp_dir / tex_name
            fresh.parent.mkdir(parents=True, exist_ok=True)
            render_tex(md_path, fresh)
            if fresh.read_bytes() != tex_path.read_bytes():
                problems.append(f"{tex_name} does not match its Markdown source.")

            pdf_name = md_path.with_suffix(".pdf").relative_to(REPO_ROOT).as_posix()
            if tex_name in staged and pdf_name not in staged:
                problems.append(f"{tex_name} is staged but {pdf_name} is not.")

    if not problems:
        return 0

    for problem in problems:
        print(problem, file=sys.stderr)
    print("Rebuild with: python3 tools/latex/build.py --all", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
