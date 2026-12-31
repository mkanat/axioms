"""Write all answers in prompt order before consulting any reference intervals."""

from __future__ import annotations

import hashlib
import json
import re
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.inquiries.data import ROOT, request_path, requests

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from typing import TextIO

    from ai.training.inquiries.data import Prompt, Words

METHOD = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*")


def digest(path: Path) -> str:
    """Fingerprint a completed sequence of rows."""
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check_input(path: Path) -> str:
    """Reject missing or changed prepared inputs before using them."""
    expected = path.with_suffix(".sha256").read_text(encoding="utf-8").split("  ", 1)[0]
    if expected != digest(path):
        raise ValueError(f"Changed input {path}")
    return expected


def usable(words: Words) -> bool:
    """Allow an empty reply or nonempty Masses with no embedded spaces."""
    return all(
        isinstance(w, str) and w and not any(ch.isspace() for ch in w) for w in words
    )


def answers(path: Path) -> Iterator[Words]:
    """Read a closed ledger as an ordered stream of complete answers."""
    with path.open(encoding="utf-8") as f:
        for line in f:
            raw: list[str] = json.loads(line)
            if not isinstance(raw, list):
                raise TypeError("Expected a JSON array")
            answer: Words = tuple(raw)
            if not usable(answer):
                raise ValueError("Expected a sequence of Masses")
            yield answer


def paths(split: str) -> tuple[Path, Path]:
    """Give sources for a single natural question study."""
    return request_path(split), ROOT / "train" / "examples.jsonl"


def write(
    stage: Path,
    queries: Iterator[Prompt],
    predict: Callable[[Prompt], dict[str, Words]],
) -> tuple[str, ...]:
    """Keep case-sensitive answers, without abstaining only on hard scoring cases."""
    sinks: dict[str, TextIO] = {}
    with ExitStack() as stack:
        for q in queries:
            result = predict(q)
            if not result:
                raise ValueError("Empty set of methods")
            if not sinks:
                for key in sorted(result):
                    if METHOD.fullmatch(key) is None:
                        raise ValueError(f"Invalid method {key!r}")
                    sinks[key] = stack.enter_context(
                        (stage / f"{key}.jsonl").open("w", encoding="utf-8")
                    )
            if result.keys() != sinks.keys():
                raise ValueError("Different methods between prompts")
            for k, ans in result.items():
                if not isinstance(ans, tuple) or not usable(ans):
                    raise ValueError(f"Invalid words from {k}")
                print(
                    json.dumps(ans, ensure_ascii=False, separators=(",", ":")),
                    file=sinks[k],
                )
    if not sinks:
        raise ValueError("No prompts")
    return tuple(sinks)


def seal(folder: Path, split: str, methods: tuple[str, ...]) -> None:
    """Digest source files and named outputs before any scoring pass."""
    if (
        not methods
        or len(methods) != len(set(methods))
        or any(not METHOD.fullmatch(k) for k in methods)
    ):
        raise ValueError("Invalid method list")
    files = [(check_input(p), p) for p in paths(split)]
    for method in sorted(methods):
        p = folder / f"{method}.jsonl"
        files.append((digest(p), p))
    with TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp) / "written.sha256"
        with target.open("w", encoding="utf-8") as stream:
            for checksum, path in files:
                print(checksum, path, sep="  ", file=stream)
        target.replace(folder / target.name)


def publish(
    folder: Path, split: str, predict: Callable[[Prompt], dict[str, Words]]
) -> None:
    """Issue one complete ledger for each writer on the same set of prompts."""
    folder.mkdir(parents=True, exist_ok=True)
    for path in paths(split):
        check_input(path)
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        methods = write(stage, requests(split), predict)
        for method in methods:
            p = stage / f"{method}.jsonl"
            p.replace(folder / p.name)
    seal(folder, split, methods)


def verify(folder: Path, split: str) -> tuple[str, ...]:
    """Refuse incomplete, reordered-source or changed ledgers."""
    saved = (folder / "written.sha256").read_text(encoding="utf-8").splitlines()
    sources = paths(split)
    if len(saved) <= len(sources):
        raise ValueError("Missing ledgers")
    methods = []
    for i, line in enumerate(saved):
        expected, filename = line.split("  ", 1)
        path = Path(filename)
        if i < len(sources):
            if path != sources[i] or expected != check_input(path):
                raise ValueError(f"Different input {path}")
        else:
            if (
                path.parent != folder
                or path.suffix != ".jsonl"
                or not METHOD.fullmatch(path.stem)
            ):
                raise ValueError(f"Invalid ledger {path}")
            if digest(path) != expected:
                raise ValueError(f"Changed ledger {path}")
            methods.append(path.stem)
    if len(methods) != len(set(methods)):
        raise ValueError("Repeated ledger")
    return tuple(methods)
