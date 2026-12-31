"""Audit rater marginals and agreement with the visible display as the unit."""

from __future__ import annotations

import hashlib
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import packets, readers
from ai.training.simple.reading.record import rate, report, save, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.simple.reading.packets import (
        Answer,
        Judgment,
        Packets,
        Ratings,
        Trial,
    )


def axes(
    view: str, cases: list[Ratings]
) -> Iterator[tuple[str, str, list[tuple[str, str]]]]:
    """Check composite agreement on the main supported-writing decision too."""
    rubric = packets.VIEWS[view]
    for i, (axis, codes) in enumerate(zip(rubric.axes, rubric.codes, strict=True)):
        yield axis, codes, [(a[i], b[i]) for a, b in cases]
    if view == "grounding":

        def supported(x: Answer) -> str:
            return "1" if x[:3] == ("1", "0", "0") else "0"

        yield "clean", "01", [(supported(a), supported(b)) for a, b in cases]


class Review(NamedTuple):
    """One set of ratings for one distinct assignment."""

    methods: frozenset[str]
    opinions: Ratings


class Panel(NamedTuple):
    """Store the per-reader and per-method grouping without recounting duplicates."""

    view: str
    judgments: list[Judgment]
    unique: list[Review]
    replies: list[dict[str, Answer]]

    @classmethod
    def build(
        cls,
        view: str,
        trials: list[Trial],
        assignments: Packets,
        replies: list[dict[str, Answer]],
    ) -> Panel:
        """Expand repeated displays for article comparisons and collapse for agreement."""
        decisions = packets.decode(trials, assignments, replies)
        lookup = {j.trial.who: j.by_method for j in decisions}
        unique: list[Review] = []
        for bundle in packets.combine(view, trials):
            labels = set()
            answers = set()
            for q in bundle:
                labels.update(q.methods)
                answers.update(lookup[q.who][method] for method in q.methods)
            if len(answers) != 1:
                raise ValueError("Different judgments on a shared display")
            rated = answers.pop()
            if rated is None:
                raise ValueError("Assigned a pass to a reader")
            unique.append(Review(frozenset(labels), rated))
        if 2 * len(unique) != sum(map(len, replies)):
            raise ValueError("Wrong number of graded options")
        return cls(view, decisions, unique, replies)

    @classmethod
    def load(cls, part: str, view: str, trials: list[Trial]) -> Panel:
        """Validate the immutable packets, reader identifiers and all answer files."""
        assignments = packets.output(part, view, trials, verify=True)
        directory = readers.RATINGS / part / view
        manifest = []
        responses = []
        for i, group in enumerate(assignments):
            req = readers.Request(part, view, i)
            response = directory / f"r{i:02}.tsv"
            rated = packets.parse(response, view, [q.ticket for q in group])
            responses.append(rated)
            checksum = hashlib.sha256(response.read_bytes()).hexdigest()
            manifest.append((f"{i:02}", req.key, checksum))
        save(
            directory / "readers.tsv", tsv("reader task digest", manifest), verify=True
        )
        return cls.build(view, trials, assignments, responses)

    def marginals(self) -> Iterator[Iterable[object]]:
        """Keep each reader's response counts and all permitted categories."""
        rubric = packets.VIEWS[self.view]
        for reader, transcript in enumerate(self.replies):
            for i, (name, codes) in enumerate(
                zip(rubric.axes, rubric.codes, strict=True)
            ):
                counts = Counter(answer[i] for answer in transcript.values())
                for code in codes:
                    yield (
                        self.view,
                        f"{reader:02}",
                        name,
                        code,
                        len(transcript),
                        counts[code],
                    )

    def repetitions(self) -> Iterator[Iterable[object]]:
        """Compare article options with the number of distinguishable displays."""
        labels = sorted(
            {name for item in self.judgments for name in item.trial.alternatives}
        )
        for method in ("all", *labels):
            shown = [
                d
                for item in self.judgments
                for d, names in item.trial.distinct().items()
                if method == "all" or method in names
            ]
            seen = Counter(shown)
            bare = Counter(x[1:] if self.view == "grounding" else x for x in shown)
            yield (
                self.view,
                method,
                len(shown),
                len(seen),
                max(seen.values(), default=0),
                len(bare),
                max(bare.values(), default=0),
            )

    def agreement(self) -> Iterator[Iterable[object]]:
        """Count one jointly rated display once per applicable method or once overall."""
        names = sorted({name for pair in self.unique for name in pair.methods})
        for method in ("all", *names):
            cases = [
                v.opinions
                for v in self.unique
                if method == "all" or method in v.methods
            ]
            same = sum(a == b for a, b in cases)
            yield (
                self.view,
                method,
                "all",
                "-",
                len(cases),
                same,
                rate(same, len(cases)),
                "-",
                "-",
                "-",
                "-",
            )
            for axis, codes, pairs in axes(self.view, cases):
                same = sum(x == y for x, y in pairs)
                for code in codes:
                    a = sum(x == code for x, _ in pairs)
                    b = sum(y == code for _, y in pairs)
                    both = pairs.count((code, code))
                    yield (
                        self.view,
                        method,
                        axis,
                        code,
                        len(cases),
                        same,
                        rate(same, len(cases)),
                        a,
                        b,
                        both,
                        rate(2 * both, a + b),
                    )


def publish(part: str, study: str, panels: list[Panel], *, verify: bool) -> None:
    """Report affirmative and exact agreement independently of article scoring."""
    measurements = {
        "marginals": tsv(
            "view reader axis category n votes",
            (row for panel in panels for row in panel.marginals()),
        ),
        "repetition": tsv(
            "view method article_options distinct_displays most_frequent distinct_without_source most_without_source",
            (row for panel in panels for row in panel.repetitions()),
        ),
        "agreement": tsv(
            "view method axis category n exact same_rate first second both positive",
            (row for panel in panels for row in panel.agreement()),
        ),
    }
    for kind, data in measurements.items():
        report(part, f"{study}_{kind}.tsv", data, verify=verify)
