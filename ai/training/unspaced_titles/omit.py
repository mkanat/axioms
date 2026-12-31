"""Remove one learned title marker at a time, keeping the same inferred spaces."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.boundaries.run import SOURCE as STRUCTURED
from ai.training.corpus.encyclopedia import DEST as EARLIER
from ai.training.unspaced_titles.bare import RAW
from ai.training.unspaced_titles.novelty import project
from ai.training.unspaced_titles.run import OUT, SOURCE, inside, letters_only
from ai.training.unspaced_titles.score import letters, predictions
from ai.training.wordspaces.stream import predict

if TYPE_CHECKING:
    from collections.abc import Iterator

# These are the published training choices, checked against both original ledgers.
OPENER = "the"
MARKERS = {
    "inferred": frozenset({"isa", "isan", "was", "wasa"}),
    "triples": frozenset({"ais", "isa", "may", "was"}),
}
type Rule = tuple[str, str]
type Answers = dict[Rule, str]
type Scores = dict[Rule, Counter[str]]
BASE = ("inferred", "-")


def variants() -> dict[Rule, frozenset[str]]:
    """Keep each complete set first, followed by its four individual omissions."""
    return {
        (method, omit): markers - {omit}
        for method, markers in MARKERS.items()
        for omit in ("-", *sorted(markers))
    }


RULES = variants()


def propose(row: str) -> Answers:
    """Pick every span in the raw letters, then restore the same interior breaks.

    >>> choices = propose("the zeta isa city")
    >>> choices[BASE], choices["triples", "-"], choices["triples", "ais"]
    ('zeta', 'zet', 'zeta')
    >>> propose("sun bowl may refer to")["triples", "ais"]
    'sun bowl'
    >>> any(propose("").values())
    False
    """
    words = row.lower().split()
    raw = "".join(words)
    start = len(OPENER) if raw.startswith(OPENER) else 0
    spans = {k: letters_only(raw, OPENER, markers) for k, markers in RULES.items()}
    spaced = {span: inside(words, start, len(span)) for span in set(spans.values())}
    if any(letters(answer) != span for span, answer in spaced.items()):
        raise ValueError("Changed title letters")
    return {k: spaced[span] for k, span in spans.items()}


class Trial(NamedTuple):
    """All answers for one row with the reference and reporting groups."""

    answers: Answers
    title: str
    groups: list[str]


def groups(row: str, title: str, *, unseen: bool = False) -> list[str]:
    """Locate the template anywhere and directly after the title at the opener.

    >>> groups("the sun bowl may refer to", "sun bowl")
    ['all', 'title_then_mayreferto']
    >>> groups("the sun bowl also may refer to", "sun bowl")
    ['all']
    >>> groups("may refer to", "")
    ['all']
    """
    labels = ["all"]
    if unseen:
        labels.append("unseen")
    raw = letters(row.lower())
    if "mayreferto" not in raw:
        labels.append("without_mayreferto")
        if unseen:
            labels.append("unseen_without_mayreferto")
    elif title and raw.removeprefix(OPENER).startswith(letters(title) + "mayreferto"):
        labels.append("title_then_mayreferto")
    return labels


def original(split: str) -> Iterator[Trial]:
    """Verify the unchanged choices and the title labels before counting edits."""
    with (
        (SOURCE / f"{split}.txt").open(encoding="ascii") as rows,
        (STRUCTURED / f"{split}.titles").open("rb") as titles,
        (OUT / f"{split}.seen.tsv").open(encoding="ascii") as labels,
    ):
        data = zip(
            rows,
            titles,
            labels,
            predictions(split, "inferred"),
            predictions(split, "bare"),
            strict=True,
        )
        for row, reference, label, learned, fixed in data:
            guesses = propose(row)
            if (
                guesses[BASE] != learned["raw"]
                or letters(guesses[("triples", "-")]) != fixed["chunk3x4"]
            ):
                raise ValueError("Changed original predictions")
            title, seen, _ = label.rstrip("\n").split("\t")
            if title != project(reference) or seen not in {"0", "1"}:
                raise ValueError("Changed title or novelty label")
            labels_for_row = groups(row, title, unseen=bool(title) and seen == "0")
            yield Trial(guesses, title, labels_for_row)


def earlier() -> Iterator[Trial]:
    """Apply the stored divider to older test pages outside all Structured IDs."""
    pages = set((EARLIER / "test.ids").read_bytes().splitlines())
    for split in ("train", "dev", "test"):
        with (STRUCTURED / f"{split}.ids").open("rb") as ids:
            pages.difference_update(line.strip() for line in ids)
    prompts: list[str] = []
    references: list[str] = []
    with (
        (EARLIER / "test.ids").open("rb") as ids,
        (EARLIER / "test.txt").open("rb") as rows,
        (EARLIER / "test.titles").open("rb") as titles,
    ):
        for page, row, title in zip(ids, rows, titles, strict=True):
            if page.strip() in pages:
                prompts.append(letters(project(row)))
                references.append(project(title))
    divided = predict(RAW, prompts)
    for raw, row, reference in zip(prompts, divided, references, strict=True):
        if letters(row) != raw:
            raise ValueError("Changed earlier lead")
        yield Trial(propose(row), reference, groups(row, reference))


def score(rows: Iterator[Trial]) -> dict[str, Scores]:
    """Count complete matches and paired changes relative to the original inference."""
    totals: dict[str, Scores] = defaultdict(lambda: {k: Counter[str]() for k in RULES})
    for answers, title, labels in rows:
        target = letters(title)
        baseline = answers[BASE]
        for rule, value in answers.items():
            for group in labels:
                counts = totals[group][rule]
                counts["rows"] += 1
                counts["offered"] += bool(value)
                counts["changed"] += value != baseline
                for name, test, ref, expected in (
                    ("letters", letters(value), letters(baseline), target),
                    ("spaces", value, baseline, title),
                ):
                    right = bool(expected) and test == expected
                    prior = bool(expected) and ref == expected
                    counts[name] += right
                    counts[name + "_gain"] += right and not prior
                    counts[name + "_loss"] += prior and not right
    return dict(totals)


def main() -> None:
    """Choose the best letter score per family on development and display all rows."""
    dev = score(original("dev"))
    selected = {
        max(
            (key for key in RULES if key[0] == family),
            key=lambda k: dev["all"][k]["letters"],
        )
        for family in MARKERS
    }
    columns = tuple(dev["all"][BASE])
    print("split", "group", "markers", "omit", "selected", *columns, sep="\t")
    for split, panels in (
        ("dev", dev),
        ("test", score(original("test"))),
        ("earlier", score(earlier())),
    ):
        for group, table in sorted(panels.items()):
            for key, counts in table.items():
                values = (counts[c] for c in columns)
                print(split, group, *key, int(key in selected), *values, sep="\t")


if __name__ == "__main__":
    main()
