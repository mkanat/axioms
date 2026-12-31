"""Record answers before reading the independent panels of judgments or references."""

from __future__ import annotations

import argparse
import json
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.answers.discover import CORPUS, OUT, discover, observations, recognize
from ai.training.answers.indirect import Indirect
from ai.training.answers.run import Writer
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.answers.discover import Words
    from ai.training.answers.links import Counts

HERE = Path(__file__).parent
PLACES = ("africa", "asia", "europe", "west")
REASONS = ("ad", "el", "mr", "sz")
DEVELOPMENT = (
    "answer buy call come complain cook cry dance drink drive eat fight go help "
    "kiss laugh leave pay read run sing sleep smile study swim talk wait"
)


def questions(label: str) -> Iterator[str]:
    """Each prompt is presented separately, preserving case and punctuation."""
    if label == "capitals":
        for row in (
            (HERE.parent / "facts/probes.tsv").read_text(encoding="utf-8").splitlines()
        ):
            yield f"Where is {row.split(chr(9))[1]}?"
    elif label == "actions":
        for action in DEVELOPMENT.split():
            yield f"Why didn't you {action}?"
    else:
        for part in PLACES if label == "places" else REASONS:
            yield from (HERE / f"{part}.txt").read_text(encoding="utf-8").splitlines()


class Output(NamedTuple):
    """Record the changing answer only, before restoring the whole utterance."""

    text: str
    answer: str
    score: float
    ties: int
    rows: int
    shared: tuple[int, ...]
    size: int
    gap: int
    farther: int


def path(
    label: str, *, small: bool = False, indirect: bool = False, wide: bool = False
) -> Path:
    """File names keep the source and the intervention separate."""
    suffix = "-small" if small else "-indirect" if indirect else "-wide" if wide else ""
    return OUT / f"{label}{suffix}.jsonl"


def answers(
    writer: Writer, relay: Indirect | None, prompt: str, echo: Words
) -> dict[str, object]:
    """Preserve the bridge or the independent row counts used for ranking."""
    record: dict[str, object] = {"echo": " ".join(echo)}
    evidence: dict[Words, Counts]
    if relay is not None:
        result = relay.project(echo)
        chosen = result.chosen
        evidence = {}
        record.update(
            origins=result.origins,
            routes=result.routes,
            rows=result.rows,
            retained=result.retained,
        )
    else:
        request = writer.ask(prompt, echo)
        chosen = request.chosen
        evidence = request.witnesses.items
        record.update(
            lookup=" ".join(request.witnesses.origin),
            rows=request.witnesses.rows,
            alternatives=len(evidence),
        )
    outputs = {}
    for rule, choice in sorted(chosen.items()):
        words = choice.word
        item = writer.options.options[words]
        counts = evidence.get(words)
        outputs[rule] = Output(
            " ".join(item.words),
            writer.render(echo, words),
            choice.score,
            choice.ties,
            counts.together if counts else 0,
            item.shared,
            item.size,
            counts.same if counts else 0,
            writer.rank.longer[words],
        )._asdict()
    record["choices"] = outputs
    return record


def save(
    label: str, *, small: bool = False, indirect: bool = False, wide: bool = False
) -> None:
    """Neither the learner nor the record writer reads the test reference files."""
    english = Index(CORPUS / "index")
    short = small or label in {"reasons", "actions"}
    if short and indirect:
        raise ValueError("The indirect intervention uses Structured for X and Y.")
    text = english if short else Index(ROOT / "structured/index")
    rows = list(observations())
    frames = discover(rows)
    writer = None
    relay = None
    OUT.mkdir(parents=True, exist_ok=True)
    target = path(label, small=small, indirect=indirect, wide=wide)
    with target.open("w", encoding="utf-8") as stream:
        for prompt in questions(label):
            record: dict[str, object] = {"prompt": prompt, "choices": {}}
            try:
                frame, echo = recognize(frames, prompt)
            except ValueError:
                print(json.dumps(record), file=stream)
                continue
            if writer is None:
                writer = Writer(english, text, rows, frame, wide=wide)
                if indirect:
                    relay = Indirect(writer)
                print(
                    len(writer.options.options),
                    "Collections",
                    len(writer.links.shared),
                    "intervals",
                    "original",
                    writer.options.origins,
                    "alternatives",
                    writer.options.shifts,
                    flush=True,
                )
            if writer.frame != frame:
                raise ValueError("Expected one family for a panel")
            record.update(answers(writer, relay, prompt, echo))
            print(json.dumps(record, sort_keys=True), file=stream, flush=True)
    print(target, sha256(target.read_bytes()).hexdigest())


def main() -> None:
    """Build each panel independently."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label", choices=["places", "reasons", "capitals", "actions"])
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--small", action="store_true")
    flags.add_argument("--indirect", action="store_true")
    flags.add_argument("--wide", action="store_true")
    args = parser.parse_args()
    save(args.label, small=args.small, indirect=args.indirect, wide=args.wide)


if __name__ == "__main__":
    main()
