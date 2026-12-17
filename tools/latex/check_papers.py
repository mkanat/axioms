#!/usr/bin/env python3
"""Check that each committed paper's .tex and .pdf match its Markdown source.

Regenerates the .tex of every paper whose .tex is tracked and compares it with
the file on disk. Also requires a paper's .pdf to be staged whenever its .tex
is, because the .tex alone cannot show whether the .pdf was rebuilt.

Rendering every paper with pandoc is slow, so the check renders papers in
parallel and remembers, in a cache under the git directory, the hash of the
.tex that each exact set of inputs produced. A paper whose Markdown, template,
filter, build script, pandoc binary and repository URL are all unchanged is not
rendered again.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from build import (
    DEFAULT_PAPERS,
    FILTER_PATH,
    REPO_ROOT,
    TEMPLATE_PATH,
    TOOLS_DIR,
    detect_repo_blob_url,
    render_tex,
)

CACHE_VERSION = 1


def _git_lines(*args: str) -> set[str]:
    out = subprocess.check_output(["git", *args], cwd=REPO_ROOT, text=True)
    return set(out.splitlines())


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _shared_inputs_digest() -> str:
    """Hash everything besides the Markdown itself that shapes the .tex."""
    h = hashlib.sha256(f"v{CACHE_VERSION}\0".encode())
    for path in (TEMPLATE_PATH, FILTER_PATH, TOOLS_DIR / "build.py"):
        h.update(path.read_bytes())
        h.update(b"\0")
    pandoc = Path(shutil.which("pandoc") or "pandoc").resolve()
    try:
        st = pandoc.stat()
        h.update(f"{pandoc}:{st.st_size}:{st.st_mtime_ns}".encode())
    except OSError:
        h.update(str(pandoc).encode())
    h.update(b"\0")
    h.update(detect_repo_blob_url().encode())
    return h.hexdigest()


def _cache_path() -> Path:
    out = subprocess.check_output(
        ["git", "rev-parse", "--git-path", "axioms-check-papers.json"],
        cwd=REPO_ROOT,
        text=True,
    ).strip()
    return REPO_ROOT / out


def _load_cache(path: Path) -> dict[str, str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _save_cache(path: Path, cache: dict[str, str]) -> None:
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    try:
        tmp.write_text(json.dumps(cache, sort_keys=True), encoding="utf-8")
        tmp.replace(path)
    except OSError:
        tmp.unlink(missing_ok=True)


def main() -> int:
    """Report each out-of-date paper and return 1 if there are any."""
    tracked = _git_lines("ls-files")
    staged = _git_lines("diff", "--cached", "--name-only")
    problems: list[str] = []

    shared = _shared_inputs_digest()
    cache_path = _cache_path()
    cache = _load_cache(cache_path)

    # Each paper to check: (md_path, tex_name, input key, committed .tex hash).
    papers: list[tuple[Path, str, str, str]] = []
    for md_path in DEFAULT_PAPERS:
        tex_path = md_path.with_suffix(".tex")
        tex_name = tex_path.relative_to(REPO_ROOT).as_posix()
        if tex_name not in tracked:
            continue
        key = _sha256(f"{shared}\0{tex_name}\0".encode() + md_path.read_bytes())
        papers.append((md_path, tex_name, key, _sha256(tex_path.read_bytes())))

        pdf_name = md_path.with_suffix(".pdf").relative_to(REPO_ROOT).as_posix()
        if tex_name in staged and pdf_name not in staged:
            problems.append(f"{tex_name} is staged but {pdf_name} is not.")

    to_render = [p for p in papers if p[2] not in cache]
    with tempfile.TemporaryDirectory(prefix="axioms-check-") as tmp:
        tmp_dir = Path(tmp)

        def render(paper: tuple[Path, str, str, str]) -> str:
            md_path, tex_name, _, _ = paper
            fresh = tmp_dir / tex_name
            fresh.parent.mkdir(parents=True, exist_ok=True)
            render_tex(md_path, fresh)
            return _sha256(fresh.read_bytes())

        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
            rendered = dict(
                zip(
                    (p[2] for p in to_render),
                    pool.map(render, to_render),
                    strict=True,
                )
            )

    new_cache: dict[str, str] = {}
    for _, tex_name, key, committed in papers:
        expected = rendered.get(key) or cache[key]
        new_cache[key] = expected
        if expected != committed:
            problems.append(f"{tex_name} does not match its Markdown source.")
    _save_cache(cache_path, new_cache)

    if not problems:
        return 0

    for problem in problems:
        print(problem, file=sys.stderr)
    print("Rebuild with: python3 tools/latex/build.py --all", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
