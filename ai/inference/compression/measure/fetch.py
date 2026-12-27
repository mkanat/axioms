"""Prepare pinned checkpoints for local replication. Check all downloads."""

from __future__ import annotations

import argparse
import json
import subprocess
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, TypedDict

from ai.inference.compression.archive import Archive, new_file, pack

if TYPE_CHECKING:
    from typing import IO


class _Model(TypedDict):
    repo: str
    revision: str
    sha256: dict[str, str]


def _check(file: IO[bytes], expected: str) -> None:
    file.seek(0)
    digest = sha256()
    while chunk := file.read(2**20):
        digest.update(chunk)
    if digest.hexdigest() != expected:
        raise ValueError(f"Wrong file contents, expected SHA256 {expected}")


def _fetch(path: Path, url: str, expected: str) -> None:
    if path.exists():
        with path.open("rb") as existing:
            _check(existing, expected)
        return
    with new_file(path) as target:
        subprocess.run(
            [
                "curl",
                "--disable",
                "--fail",
                "--location",
                "--proto",
                "=https",
                "--show-error",
                "--silent",
                "--retry",
                "3",
                url,
            ],
            stdout=target,
            check=True,
        )
        _check(target, expected)


def prepare(directory: Path, model: _Model, *, compress: bool) -> None:
    """Download the exact files or validate local copies. Optionally pack them."""
    directory.mkdir(parents=True, exist_ok=True)
    base = f"https://huggingface.co/{model['repo']}/resolve/{model['revision']}"
    for name, expected in model["sha256"].items():
        _fetch(directory / name, f"{base}/{name}", expected)
    if compress:
        source = directory / "model.safetensors"
        dest = directory / "model.axwt"
        if dest.exists():
            with source.open("rb") as original, dest.open("rb") as file:
                Archive(file).verify(original=original)
        else:
            pack(source, dest)


def main() -> None:
    """Prepare a named subset or use 'all' for the full experiment."""
    models: dict[str, _Model] = json.loads(
        Path(__file__).with_name("models.json").read_text(encoding="utf-8")
    )
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("models", choices=[*models, "all"], nargs="+")
    parser.add_argument("--pack", action="store_true")
    args = parser.parse_args()
    for name in models if "all" in args.models else args.models:
        directory = args.root / name
        print(directory, flush=True)
        prepare(directory, models[name], compress=args.pack)


if __name__ == "__main__":
    main()
