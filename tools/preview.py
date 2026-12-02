#!/usr/bin/env python3
"""Browse the repository locally, rendering Markdown and math on each refresh."""

from __future__ import annotations

import argparse
import io
import re
import shutil
import subprocess
from contextlib import suppress
from functools import partial
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import TYPE_CHECKING, override
from urllib.parse import quote

if TYPE_CHECKING:
    import os
    from collections.abc import Callable
    from typing import BinaryIO

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_HOSTS = frozenset({"localhost", "127.0.0.1"})
ASSETS = frozenset(
    {".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".lean"},
)
PREVIEWABLE = ASSETS | {".md"}
HOST = "127.0.0.1"
DEFAULT_PORT = 8000


def _visible_path(path: Path, root: Path) -> Path | None:
    """Resolve path and return it only if it stays within root with no hidden parts."""
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        return None
    if any(part.startswith(".") for part in resolved.relative_to(root).parts):
        return None
    return resolved


def _error_detail(error: OSError | UnicodeError | subprocess.CalledProcessError) -> str:
    """Format a rendering error for the HTTP 500 explanation body."""
    if isinstance(error, subprocess.CalledProcessError) and isinstance(
        error.stderr, bytes
    ):
        return error.stderr.decode(errors="replace")
    return str(error)


def render_markdown(path: Path) -> bytes:
    """Convert a Markdown file to standalone HTML5 with native MathML."""
    markdown = path.read_text(encoding="utf-8")
    heading = re.search(r"^# (.+)$", markdown, re.MULTILINE)
    title = heading[1] if heading else path.stem
    return subprocess.run(
        [
            "pandoc",
            "--from=markdown+gfm_auto_identifiers",
            "--to=html5",
            "--standalone",
            "--mathml",
            "--metadata",
            f"pagetitle={title}",
        ],
        cwd=path.parent,
        input=markdown.encode("utf-8"),
        capture_output=True,
        check=True,
    ).stdout


def render_directory_index(path: Path, root: Path) -> bytes:
    """List the visible subdirectories and previewable files at a repository path."""
    links: list[str] = []
    for entry in sorted(path.iterdir()):
        if entry.name.startswith(".") or _visible_path(entry, root) is None:
            continue
        if entry.is_dir():
            suffix = "/"
        elif entry.is_file() and entry.suffix.lower() in PREVIEWABLE:
            suffix = ""
        else:
            continue
        url = "/" + quote(entry.relative_to(root).as_posix()) + suffix
        links.append(f'<li><a href="{url}">{escape(entry.name)}{suffix}</a></li>')
    location = "/" if path == root else "/" + escape(path.relative_to(root).as_posix())
    return (
        f'<!doctype html><meta charset="utf-8"><title>Preview {location}</title>'
        f"<h1>Preview {location}</h1><ul>{''.join(links)}</ul>"
    ).encode()


class PreviewHandler(SimpleHTTPRequestHandler):
    """Render Markdown and directory indexes, and serve linked assets directly."""

    def _is_local_request(self) -> bool:
        host = self.headers.get("Host", "").partition(":")[0].lower()
        return host in ALLOWED_HOSTS

    def _render_html(self, render: Callable[[], bytes]) -> io.BytesIO | None:
        try:
            html = render()
        except (OSError, UnicodeError, subprocess.CalledProcessError) as error:
            self.send_error(500, "Could not render preview", _error_detail(error))
            return None
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        return io.BytesIO(html)

    @override
    def guess_type(self, path: str | os.PathLike[str]) -> str:
        """Serve Lean source files as UTF-8 plain text."""
        if Path(path).suffix.lower() == ".lean":
            return "text/plain; charset=utf-8"
        return super().guess_type(path)

    @override
    def send_head(self) -> BinaryIO | None:
        """Send response headers and return the content stream for a GET request."""
        if not self._is_local_request():
            self.send_error(403)
            return None
        root = Path(self.directory).resolve()
        path = _visible_path(Path(self.translate_path(self.path)), root)
        if path is None:
            self.send_error(404)
            return None
        if path.is_dir():
            return self._render_html(partial(render_directory_index, path, root))
        if path.is_file():
            suffix = path.suffix.lower()
            if suffix == ".md":
                return self._render_html(partial(render_markdown, path))
            if suffix in ASSETS:
                return super().send_head()
        self.send_error(404)
        return None


def main() -> None:
    """Start the repository preview server on the local loopback address."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"local port (default {DEFAULT_PORT})",
    )
    args = parser.parse_args()
    if not shutil.which("pandoc"):
        parser.error("install pandoc to render Markdown and math")

    handler = partial(PreviewHandler, directory=str(ROOT))
    try:
        server = ThreadingHTTPServer((HOST, args.port), handler)
    except (OSError, OverflowError) as error:
        parser.exit(1, f"Could not start preview on port {args.port}: {error}\n")
    with server:
        print(f"http://{HOST}:{server.server_port}/", flush=True)
        with suppress(KeyboardInterrupt):
            server.serve_forever()


if __name__ == "__main__":
    main()
