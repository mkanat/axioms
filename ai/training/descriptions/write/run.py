"""Make literal and changed descriptions from aligned training pages and new paragraphs."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.write.encode import DATA, HERE, root

if TYPE_CHECKING:
    from collections.abc import Iterable

CHECKS = DATA / "checks"


def compile_program(name: str, base: Path) -> Path:
    """Build a standalone position reader."""
    base.mkdir(exist_ok=True, parents=True)
    dest = base / name
    with TemporaryDirectory(dir=base) as tmp:
        binary = Path(tmp) / name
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
                binary,
            ],
            check=True,
        )
        binary.replace(dest)
    return dest


def command(name: str, base: Path) -> Path:
    """Refresh the binary for any changed local source or included header."""
    dest = base / name
    sources = [
        HERE / (name + ".cpp"),
        HERE.parent.parent / "prose" / "position.hpp",
        *HERE.glob("*.hpp"),
    ]
    if dest.is_file() and all(
        source.stat().st_mtime_ns <= dest.stat().st_mtime_ns for source in sources
    ):
        return dest
    return compile_program(name, base)


def digest(path: Path) -> str:
    """Record the exact bytes of the answers before scoring."""
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def publish(dest: Path, folder: Path, prefix: str) -> None:
    """Make one group of outputs visible and attach a checksum manifest."""
    files = sorted(folder.glob("*.tsv"))
    if not files:
        raise ValueError("No replies")
    sums = []
    for p in files:
        target = dest / p.name
        p.replace(target)
        sums.append(f"{digest(target)}  {target}\n")
    seal = folder / "seal"
    seal.write_text("".join(sums), encoding="utf-8")
    seal.replace(dest / (prefix + ".sha256"))


def issue(
    base: Path,
    requests: Path,
    dest: Path,
    split: str,
    mode: str,
) -> None:
    """Only the supplied prefix and training index are made available to the writer."""
    dest.mkdir(parents=True, exist_ok=True)
    binary = command("make", base)
    with TemporaryDirectory(dir=dest) as temp:
        cmd = [
            binary,
            base / "index",
            temp,
            split,
            mode,
            "1" if mode == "blank" else "0",
        ]
        with (
            requests.open(encoding="utf-8") as rows,
            subprocess.Popen(
                cmd, stdin=subprocess.PIPE, text=True, encoding="utf-8"
            ) as p,
        ):
            if p.stdin is None:
                raise RuntimeError("Writer did not accept input")
            for line in rows:
                p.stdin.write(line.casefold())
            p.stdin.close()
            if p.wait():
                raise subprocess.CalledProcessError(p.returncode, cmd)
        publish(dest, Path(temp), f"{split}.{mode}")


def live(base: Path, rows: Iterable[str]) -> str:
    """Use the same decisions on one or more arbitrary prepared prompts."""
    return subprocess.check_output(
        [command("make", base), base / "index", base, "any", "live", "0"],
        input="".join(s.casefold() for s in rows),
        text=True,
        encoding="utf-8",
    )


def request(ordinal: int, paragraph: str, prefix: str = "") -> str:
    """Write a query in the common format, tokenizing the prose and prefix."""
    p = tokenize(prefix)
    return f"{ordinal}\t{len(p.split())}\t{tokenize(paragraph)}\t{p}\n"


def main() -> None:
    """Build the index, process a split or inspect a supplied piece of English."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("sites", "blank", "prefix", "live"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--paragraph")
    parser.add_argument("--prefix", default="")
    args = parser.parse_args()
    base = root(pilot=args.pilot)
    if args.pilot and args.split != "dev":
        parser.error("The pilot is for development only")
    if args.mode == "sites":
        subprocess.run([command("sites", base), base / "index"], check=True)
    elif args.mode == "live":
        if not args.paragraph:
            parser.error("Give a paragraph with --paragraph")
        print(live(base, [request(0, args.paragraph, args.prefix)]), end="")
    else:
        folder = CHECKS / "pilot" if args.pilot else CHECKS
        entries = folder / f"{args.split}.{args.mode}.tsv"
        issue(base, entries, base, args.split, args.mode)


if __name__ == "__main__":
    main()
