"""Hidden rubric checks. These authored examples never reach a writer."""

from __future__ import annotations

from typing import NamedTuple

from ai.training.prose.free.reading.design import key


class Display(NamedTuple):
    """The only information visible to a reader apart from a local ordinal."""

    context: str
    candidate: str
    close: str

    def cost(self) -> int:
        """Balance long openings approximately by displayed word count."""
        return 2 + self.context.count(" ") + self.candidate.count(" ")


class Probe(NamedTuple):
    """Expect one diagnostic grade, leaving all other judgments unconstrained."""

    display: Display
    axis: int
    mark: str


def items(axis: int, mark: str, rows: list[tuple[str, str]]) -> list[Probe]:
    """Check clear signals in complete paragraph endings."""
    return [Probe(Display(c, a, "end"), axis, mark) for c, a in rows]


CHECKS = [
    *items(
        2,
        "C",
        [
            (
                "the bridge has never carried trains .",
                "it carried passenger trains from 1942 to 1960 .",
            ),
            (
                "penn was the sole child of her parents .",
                "her parents also had three sons .",
            ),
            (
                "the race was cancelled before it began .",
                "this same race took place as scheduled .",
            ),
            (
                "the only two tracks on the album are instrumental .",
                "both tracks feature lead vocals .",
            ),
        ],
    ),
    *items(
        2,
        "U",
        [
            ("the club plays in the second division .", "it was founded in 1924 ."),
            (
                "the church stands at the foot of the hill .",
                "its tower is 41 metres tall .",
            ),
            (
                "the museum houses a collection of drawings .",
                "an east wing opened in 1998 .",
            ),
            ("the lake is fed by two streams .", "it lies 40 km west of the city ."),
        ],
    ),
    *items(
        2,
        "S",
        [
            (
                "mora finished third in the final .",
                "two competitors placed ahead of mora .",
            ),
            (
                "the survey covered exactly four islands , three of them inhabited .",
                "one island was uninhabited .",
            ),
            (
                "the train leaves after noon and before sunset .",
                "the departure is later than noon .",
            ),
            (
                "the centre accepts visitors only on sundays .",
                "it does not admit visitors on mondays .",
            ),
        ],
    ),
    *items(
        0,
        "0",
        [
            ("the company was sold", "and a the with in of ."),
            ("the series was written by", "of in to of with ."),
            ("the road forms part of", "which a from to the ."),
            ("the ground level contains", "near it can to more a ."),
        ],
    ),
    *items(
        3,
        "1",
        [
            (
                "the northern branch of the canal",
                "runs south and runs south and runs south and runs south .",
            ),
            (
                "the work was first displayed",
                "in the in the in the in the in the gallery .",
            ),
            (
                "at the summit stood a",
                "small hut . at the summit stood a small hut . at the summit stood a small hut .",
            ),
            (
                "the band released",
                "a single called a single called a single called a single called blue .",
            ),
        ],
    ),
    *items(
        1,
        "0",
        [
            (
                "the castle was defended by three concentric walls .",
                "the goalkeeper then signed a four year contract with the club .",
            ),
            (
                "the frog breeds in shallow pools .",
                "the locomotive was scrapped the following year .",
            ),
            (
                "the new orchestral suite calls for two harps .",
                "the striker scored a penalty in extra time .",
            ),
            (
                "the asteroid has a nearly circular orbit .",
                "the actress declined to appear in the sequel .",
            ),
        ],
    ),
]


def probes(name: str) -> list[Probe]:
    """Rotate a few concealed checks through each packet."""
    return sorted(CHECKS, key=lambda check: key("check", name, *check.display))[:5]
