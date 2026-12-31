"""Prepare a training-only view for both the ordinary and extended readers."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.prose.live.local import local
from ai.training.prose.opening.interior.run import WORK, directories
from ai.training.prose.opening.ledger import CODE
from ai.training.prose.opening.run import compile_cpp

if TYPE_CHECKING:
    from collections.abc import Sequence

CACHE = WORK / "live"


def connect(path: Path, dest: Path) -> None:
    """Expose one existing training table without duplicating its bytes."""
    target = path.resolve(strict=True)
    dest.parent.mkdir(exist_ok=True, parents=True)
    try:
        dest.symlink_to(target)
    except FileExistsError:
        if not dest.is_symlink() or not dest.samefile(target):
            raise ValueError(f"Different input at {dest}") from None


def trained(*, pilot: bool = False) -> Path:
    """Allow only named training files. Keep helper binaries and caches local."""
    kind = "pilot" if pilot else "full"
    root, opening, _ = directories(kind)
    view = CACHE / kind
    for path, names in (
        ("links/index", ("text", "counts", "positions", "words", "starts")),
        ("links", ("train.pages",)),
        ("prose/train", ("pages", "letters")),
        ("prose/returns", ("bits", "offset", "earlier")),
    ):
        for name in names:
            connect(root / path / name, view / path / name)
    for name in ("sites", "frames", "train.letters"):
        connect(opening / name, view / "prose" / "opening" / name)
    index = Path("links/train.pages.idx")
    if (root / index).is_file():
        connect(root / index, view / index)
    catalog = Path("prose/literal/catalog")
    if (root / catalog / "info").is_file():
        for name in ("entries", "sites", "info"):
            connect(root / catalog / name, view / catalog / name)
    return view


def custom(files: Sequence[Path], base: Path) -> None:
    """Treat each user-supplied text file as one source document."""
    local(files, base)
    out = base / "prose" / "opening"
    out.mkdir()
    connect(base / "prose" / "train" / "letters", out / "train.letters")
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        scratch = Path(tmp)
        exe = compile_cpp(CODE / "train.cpp", scratch)
        subprocess.run([exe, base, out, scratch], stdout=subprocess.DEVNULL, check=True)
