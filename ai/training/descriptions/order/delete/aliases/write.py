"""Conceal paragraph spellings other than the supplied origins at proposal time."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.pg19 import TOKEN
from ai.training.descriptions.order.delete.prepare import DIRECTORY
from ai.training.descriptions.order.delete.write import (
    METHODS,
    compile_proposer,
    complete,
    propose,
)
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.write import compile_writer, teaching

OUT = DIRECTORY / "aliases"
NAMES = ("ascending", "descending")
PATTERN = re.compile(r"§[0-9]{6}")


def masked(line: str, *, reverse: bool) -> tuple[str, dict[str, str]]:
    """Assign one name to each distinct paragraph-only Mass without using the answer."""
    supplied, paragraph = line.removesuffix("\n").split("\t")
    terms = paragraph.split()
    separate = sorted(set(terms) - set(supplied.split()), reverse=reverse)
    if len(separate) > 1_000_000 or PATTERN.search(line):
        raise ValueError("Exhausted or colliding names")
    names = {token: f"§{j:06d}" for j, token in enumerate(separate)}
    hidden = " ".join(names.get(w, w) for w in terms)
    return supplied + "\t" + hidden + "\n", {x: w for w, x in names.items()}


def prepare(source: Path = DIRECTORY, folder: Path = OUT) -> None:
    """Create both sets of requests from the ordinary public inputs only."""
    if TOKEN.fullmatch("§000000"):
        raise ValueError("Names could be regular corpus tokens")
    for name in NAMES:
        dest = folder / name
        dest.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=dest) as tmp:
            path = Path(tmp) / "dev.asks"
            with (
                (source / "dev.asks").open(encoding="utf-8") as ordinary,
                path.open("w", encoding="utf-8") as changed,
            ):
                for line in ordinary:
                    changed.write(masked(line, reverse=name == "descending")[0])
            path.replace(dest / path.name)


def decode(line: str, names: dict[str, str]) -> str:
    """Restore only chosen aliases. Other literal decisions survive unchanged."""
    columns = line.removesuffix("\n").split("\t")
    if len(columns) != 3 + 2 * len(METHODS):
        raise ValueError("Unexpected number of spelling decisions")
    for k in range(3, len(columns), 2):
        value = columns[k]
        if PATTERN.fullmatch(value):
            columns[k] = names[value]
    return "\t".join(columns) + "\n"


def restore(source: Path, folder: Path, *, reverse: bool) -> Path:
    """Translate choices only after checking every changed question."""
    translated = folder / "restore"
    translated.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=translated) as tmp:
        stage = Path(tmp)
        with (
            (source / "dev.asks").open(encoding="utf-8") as ordinary,
            (folder / "dev.asks").open(encoding="utf-8") as changed,
            (folder / "dev.proposed").open(encoding="utf-8") as choices,
            (stage / "dev.proposed").open("w", encoding="utf-8") as restored,
            (stage / "dev.asks").open("w", encoding="utf-8") as prompts,
        ):
            restored.write(next(choices))
            for row, shown, selected in zip(ordinary, changed, choices, strict=True):
                expected, names = masked(row, reverse=reverse)
                if expected != shown:
                    raise ValueError("Changed prompt differs from original")
                prompts.write(row)
                restored.write(decode(selected, names))
        for file in stage.iterdir():
            file.replace(translated / file.name)
    return translated


def write(source: Path = DIRECTORY, folder: Path = OUT, training: Path = WORK) -> None:
    """Reuse the two unmodified writers in their original order."""
    rows = teaching("dev", training)
    with TemporaryDirectory(dir=folder) as tmp:
        program = compile_proposer(Path(tmp))
        for name in NAMES:
            propose("dev", folder / name, rows, program)
        writer = compile_writer(Path(tmp))
        for name in NAMES:
            restored = restore(source, folder / name, reverse=name == "descending")
            complete("dev", restored, rows, writer)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "write"))
    if parser.parse_args().stage == "prepare":
        prepare()
    else:
        write()
