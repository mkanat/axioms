"""Build and independently check one position index for all training prose."""

from __future__ import annotations

import argparse
import hashlib
import mmap
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion import build_large
from ai.training.completion.index import Index
from ai.training.corpus.links.fetch import DEST

HERE = Path(__file__).parent
BASE = ("words", "counts", "text", "starts")
BATCH = 100_000_000
WINDOW = 64_000_000


def fingerprint(path: Path) -> tuple[str, str]:
    """Return source and folded digests with the original paragraph boundaries."""
    raw = hashlib.sha256()
    folded = hashlib.sha256()
    with path.open("rb") as stream:
        for line in stream:
            raw.update(line)
            folded.update((" ".join(line.decode().casefold().split()) + "\n").encode())
    return raw.hexdigest(), folded.hexdigest()


def compile_helper(name: str, directory: Path) -> Path:
    """Compile a local C++20 pass using only the standard library."""
    exe = directory / name
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / (name + ".cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def decode(program: Path, root: Path, expected: str) -> None:
    """Reconstitute every source row, checking the spelling map and counts."""
    with subprocess.Popen([program, root], stdout=subprocess.PIPE) as p:
        if p.stdout is None:
            raise RuntimeError("Missing reconstruction stream")
        evidence = hashlib.sha256()
        while block := p.stdout.read(1 << 20):
            evidence.update(block)
        digest = evidence.hexdigest()
        if p.wait() != 0 or digest != expected:
            raise ValueError("Incomplete or incorrect reconstruction")
    print(digest, "case-folded prose", flush=True)


def source_digest() -> str:
    """Check the original file and return its normalized digest."""
    raw, folded = fingerprint(DEST / "train.txt")
    manifest = (
        (HERE.parent / "prepared.sha256").read_text(encoding="ascii").splitlines()
    )
    if f"{raw}  {DEST}/train.txt" not in manifest:
        raise ValueError("Source differs from the complete prose release")
    return folded


def encode(root: Path, work: Path) -> None:
    """Assign IDs as in the shared index, exposing files only after validation."""
    with TemporaryDirectory(dir=work) as tmp:
        stage = Path(tmp)
        output = stage / "rows"
        build_large.prepare(DEST / "train.txt", output)
        decode(compile_helper("decode", stage), output, source_digest())
        output.rename(root)


def sort(
    program: Path, root: Path, work: Path, output: Path, batch: int = BATCH
) -> None:
    """Write positions, dropping the temporary sort records before verification."""
    with TemporaryDirectory(dir=work) as tmp:
        subprocess.run([program, root, tmp, output, str(batch)], check=True)


def verify(
    program: Path, root: Path, work: Path, output: Path, window: int = WINDOW
) -> None:
    """Check cardinality, spelling, order and complete coverage."""
    with TemporaryDirectory(dir=work) as tmp:
        subprocess.run([program, root, tmp, output, str(window)], check=True)


def open_index(root: Path) -> Index:
    """Limit read-ahead during sparse, scattered lookups."""
    index = Index(root)
    for v in (index.positions, index.text):
        data = v.obj
        if isinstance(data, mmap.mmap) and hasattr(mmap, "MADV_RANDOM"):
            data.madvise(mmap.MADV_RANDOM)
    return index


def spread(root: Path) -> None:
    """Repeat the original public lookup checks across the complete index."""
    build_large.audit(open_index(root))


def postings(root: Path, work: Path) -> None:
    """Keep the completed list private until all independent checks pass."""
    with TemporaryDirectory(dir=work) as tmp:
        stage = Path(tmp)
        for name in BASE:
            (stage / name).hardlink_to(root / name)
        output = stage / "positions"
        sort(compile_helper("order", stage), stage, work, output)
        verify(compile_helper("verify", stage), stage, work, output)
        spread(stage)
        output.replace(root / "positions")


def check(root: Path, work: Path) -> None:
    """Repeat every audit without replacing any files."""
    with TemporaryDirectory(dir=work) as tmp:
        stage = Path(tmp)
        decode(compile_helper("decode", stage), root, source_digest())
        verify(compile_helper("verify", stage), root, work, root / "positions")
        spread(root)


def run(action: str) -> None:
    """Resume once the integer rows are ready, or verify a complete build."""
    work = DEST / "index-build"
    work.mkdir(parents=True, exist_ok=True)
    root = DEST / "index"
    if action in {"encode", "all"}:
        if root.exists():
            raise FileExistsError(
                "The global index already exists. Use postings or check."
            )
        encode(root, work)
    if action in {"postings", "all"}:
        postings(root, work)
    if action == "check":
        check(root, work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        nargs="?",
        choices=("encode", "postings", "check", "all"),
        default="all",
    )
    run(parser.parse_args().action)
