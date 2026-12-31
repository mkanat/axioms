"""Validate paired openings and ask readers which meaning each one conveys."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import NamedTuple

from ai.training.beyond.score import valid as coherent_code
from ai.training.beyond.study import OUT
from ai.training.completion.evaluate import key

FOLDER = OUT / "ambiguous"
PANELS = ("af", "gp", "qz")
SOURCE = Path(__file__).parent
type Displays = dict[str, str]
type Scores = dict[str, tuple[str, str]]


class Opening(NamedTuple):
    """Only the first four fields describe the current opening."""

    case: str
    x: str
    cue: str
    text: str
    gloss: str
    alternative: str


def check(group: str, fields: list[str]) -> None:
    """Require two noun readings and a single cue difference."""
    x, u, v, left, right, a, b = fields
    first, second = a.casefold().split(), b.casefold().split()
    changes = [(p, q) for p, q in zip(first, second, strict=True) if p != q]
    if changes != [(u, v)] or not group[0] <= x[0] <= group[1]:
        raise ValueError(f"Invalid noun or cue change for {x}")
    for text, words, cue, other in ((a, first, u, v), (b, second, v, u)):
        if not text[0].isupper() or words[-1] != "." or not 9 <= len(words) <= 16:
            raise ValueError(f"Invalid sentence shape for {x}")
        if (
            words.count(x) != 1
            or words.count(cue) != 1
            or other in words
            or not all(w.isalpha() for w in words[:-1])
        ):
            raise ValueError(f"Invalid cue placement for {x}")
    for gloss in (left, right):
        words = gloss.casefold().split()
        if (
            not 2 <= len(words) <= 7
            or {x, u, v}.intersection(words)
            or not all(w.isalpha() for w in words)
        ):
            raise ValueError(f"Gloss gives away target or cue: {x}")


def openings(*, repeat: bool = False) -> list[Opening]:
    """Check the independent authors' files before making any display."""
    items = []
    seen = {"bank", "bark", "spring", "seal"}
    if repeat:
        seen.update(i.x for i in openings())
    for panel in PANELS:
        path = SOURCE / (("new-" if repeat else "") + panel + ".tsv")
        samples = path.read_text(encoding="utf-8").splitlines()
        if len(samples) != (10 if repeat else 16):
            raise ValueError(f"Incomplete panel {panel}")
        for n, line in enumerate(samples):
            fields = line.split("\t")
            check(panel, fields)
            x, u, v, left, right, a, b = fields
            if x in seen:
                raise ValueError(f"Repeated target {x}")
            seen.add(x)
            items.extend(
                (
                    Opening(f"{panel}/{n:02}a", x, u, a, left, right),
                    Opening(f"{panel}/{n:02}b", x, v, b, right, left),
                )
            )
    return items


def question(item: Opening, text: str) -> tuple[str, str]:
    """Show one sentence, the target and glosses in a hashed order."""
    options = sorted((item.gloss, item.alternative))
    tag = key("\t".join([item.x, text, *options]))
    if int(tag, 16) % 2:
        options.reverse()
    return "\t".join([item.x, *options, text]), "A" if options[0] == item.gloss else "B"


def prepare(name: str, batches: list[Displays]) -> None:
    """Write text-only files, with no key or method labels."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    for j, batch in enumerate(batches):
        (FOLDER / f"{name}{j}.tsv").write_text(
            "".join(f"{tag}\t{batch[tag]}\n" for tag in sorted(batch)), encoding="utf-8"
        )
    print(name, list(map(len, batches)), sum(map(len, batches)))


def read(name: str, batches: list[Displays]) -> Scores:
    """Verify identifiers, rating prerequisites and coverage."""
    expected = {k for batch in batches for k in batch}
    if len(expected) != sum(map(len, batches)):
        raise ValueError("Duplicate display")
    values: Scores = {}
    for line in (SOURCE / (name + ".tsv")).read_text(encoding="utf-8").splitlines():
        tag, a, b, *reasons = line.split("\t")
        if tag in values or not valid_readings(name, (a, b), reasons):
            raise ValueError(f"Invalid rating of {tag}")
        values[tag] = a, b
    if values.keys() != expected:
        raise ValueError("Mismatched text and grade IDs")
    print(name, len(values), "agree", sum(a == b for a, b in values.values()))
    return values


def valid_readings(name: str, judgments: tuple[str, str], reasons: list[str]) -> bool:
    """Validate passage and meaning checks, including positive explanations."""
    if name.endswith("validate"):
        return set(judgments) <= {"A", "B", "?"} and not reasons
    if len(reasons) != 2:
        return False
    if name.endswith("strict"):
        return set(judgments) <= {"Y", "N"} and all(
            4 <= len(reason.split()) <= 18 for reason in reasons
        )
    return all(
        valid_reason(name, choice, reason)
        for choice, reason in zip(judgments, reasons, strict=True)
    )


def valid_reason(name: str, choice: str, reason: str) -> bool:
    """Definite interpretations and fully approved passages require reasons."""
    if name.endswith("passages"):
        if not coherent_code(choice):
            return False
        needed, limit = choice == "11111", 14
    else:
        if choice not in {"A", "B", "?"}:
            return False
        needed, limit = choice != "?", 16
    return 4 <= len(reason.split()) <= limit if needed else reason == "-"


def displays(items: list[Opening]) -> list[Displays]:
    """No reader sees two openings with the same ambiguous noun."""
    batches: list[Displays] = [{}, {}]
    for j, item in enumerate(items):
        text, _ = question(item, item.text)
        k = (int(key("validate" + item.x), 16) + j) % 2
        batches[k][key(text)] = text
    if list(map(len, batches)) != [len(items) // 2] * 2:
        raise ValueError("Incomplete displays")
    return batches


def valid(items: list[Opening], *, repeat: bool = False) -> set[str]:
    """Retain unanimous recognitions as a secondary sensitivity check."""
    grades = read("new-validate" if repeat else "validate", displays(items))
    accepted = set()
    for item in items:
        text, answer = question(item, item.text)
        if grades[key(text)] == (answer, answer):
            accepted.add(item.case)
    return accepted


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", action="store_true")
    parser.add_argument("--repeat", action="store_true")
    args = parser.parse_args()
    cases = openings(repeat=args.repeat)
    if args.blind:
        prepare("new-validate" if args.repeat else "validate", displays(cases))
    else:
        seen = valid(cases, repeat=args.repeat)
        for panel in PANELS:
            print(panel, sum(case.startswith(panel) for case in seen))
        print(
            "both validated",
            sum(
                a.case in seen and b.case in seen
                for a, b in zip(cases[::2], cases[1::2], strict=True)
            ),
        )
