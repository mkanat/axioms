"""Generate new controlled English openings without consulting any training file."""

from __future__ import annotations

import itertools
from collections import Counter
from functools import lru_cache
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts import extra
from ai.training.prose.prompts.source import SLOTS, fold, key, rows, validate
from ai.training.prose.prompts.stream import REQUESTS, Opening, Response, digest

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.prompts.source import Item, Words

NAMES = ("common", "new", "shared", "mixed")
ASSIGNMENTS = tuple("".join(x) for x in itertools.permutations("012"))
CONTEXTS = ("given", "alone", "shuffled", "elsewhere")


class TestCase(NamedTuple):
    """Only the opening and the desired writing task go to the writer."""

    family: str
    tag: str
    text: Opening
    expected: Response
    options: tuple[Words, ...] = ()
    correct: int = -1

    def goal(self) -> Words:
        """Return the withheld target word or name for a controlled request."""
        return self.options[self.correct]


def cut(item: Item) -> int:
    """Fix one prefix per new paragraph in advance of running the writer."""
    n = int(key("main", item.key), 16)
    return 8 + n % 18 if item.line <= 9 else 4 + n % 5


def other_cases() -> dict[str, Item]:
    """Within a genre and length group, rotate the source of the earlier paragraph."""
    result = {}
    groups: dict[tuple[str, bool], list[Item]] = {}
    for row in rows("natural"):
        groups.setdefault((row.topic, row.line <= 9), []).append(row)
    for items in groups.values():
        items.sort(key=lambda i: key("elsewhere", i.key))
        for a, b in zip(items, items[1:] + items[:1], strict=True):
            if a == b:
                raise ValueError("Need more than one item")
            result[a.key] = b
    return result


def natural() -> Iterator[TestCase]:
    """Each principal release is fresh. The sweep uses every original next position."""
    others = other_cases()
    for item in rows("natural"):
        past, now = map(fold, item.fields)
        step = cut(item)
        question = " ".join(now[:step])
        wanted = Response(now[step:], "End")
        ordered = sorted(
            range(len(past)), key=lambda j, i=item.key: key("shuffle", i, j)
        )
        shuffled = " ".join(past[j] for j in ordered)
        for tag, history in (
            ("given", (" ".join(past),)),
            ("alone", ()),
            ("shuffled", (shuffled,)),
            ("elsewhere", (" ".join(fold(others[item.key].fields[0])),)),
        ):
            mode = "free" if tag == "given" else "control"
            yield TestCase(item.key, tag, Opening(mode, question, history), wanted)
        for n in range(1, len(now) + 1):
            yield TestCase(
                item.key,
                str(n),
                Opening("sweep", " ".join(now[:n]), (" ".join(past),)),
                Response(now[n:], "End"),
            )


def choices(track: str = "pairs") -> Iterator[TestCase]:
    """Keep the pairings, earlier differences and answers private until scoring."""
    if track not in {"pairs", "more"}:
        raise ValueError(track)
    for item in rows("choice") if track == "pairs" else extra.items():
        a, b, u, v = map(fold, item.fields)
        for i, (prompt, finish) in enumerate(((a, u), (b, v))):
            yield TestCase(
                item.key,
                str(i),
                Opening(track, " ".join(prompt), ()),
                Response(finish, "End"),
                (u[:1], v[:1]),
                i,
            )


@lru_cache(maxsize=512)
def roster(item: Item, mode: str) -> tuple[Words, ...]:
    """One token, different by a letter, shared first token, or different widths."""
    ordinary = fold(item.fields[7])
    new = tuple(item.fields[8].lower() + s for s in ("va", "vi", "vo"))
    return {
        "common": tuple((w,) for w in ordinary),
        "new": tuple((w,) for w in new),
        "shared": tuple((ordinary[0], w) for w in new),
        "mixed": (
            (ordinary[0],),
            (ordinary[1], new[1]),
            (ordinary[2], ordinary[1], new[2]),
        ),
    }[mode]


def controlled(
    family: str, tag: str, text: Opening, options: tuple[Words, ...], target: int
) -> TestCase:
    """Require the name. A period followed by End is a separate stopping check."""
    return TestCase(
        family, tag, text, Response((*options[target], "."), "End"), options, target
    )


def roles() -> Iterator[TestCase]:
    """Each question is asked separately of all six assignments of three people."""
    for item in rows("roster"):
        for mode, order in itertools.product(NAMES, ASSIGNMENTS):
            names = roster(item, mode)
            places = {"ABC"[j]: " ".join(names[int(c)]) for j, c in enumerate(order)}
            past = " ".join(fold(item.fields[0].format(**places)))
            for role, same, here in itertools.product(
                SLOTS, (True, False), (True, False)
            ):
                prompt = " ".join(fold(item.fields[role + (1 if same else 4)]))
                if same:
                    prompt = "according to the record , " + prompt
                form = "echo" if same else "reword"
                source = "inline" if here else "prior"
                trial = Opening(
                    "roles",
                    past + " " + prompt if here else prompt,
                    () if here else (past,),
                )
                tag = f"{mode}/{form}/{source}/{order}/{role}"
                yield controlled(item.key, tag, trial, names, int(order[role]))


def labels() -> Iterator[TestCase]:
    """Move just two version labels. Then move the entire requested statement."""
    for item in rows("roster"):
        fragments = tuple(" ".join(fold(c)) for c in item.fields[1:4])
        for mode, order in itertools.product(NAMES[:2], ASSIGNMENTS):
            names = roster(item, mode)

            def statements(
                index: int,
                slots: tuple[int, ...],
                d: str = order,
                p: Words = fragments,
                m: tuple[Words, ...] = names,
            ) -> str:
                return " ".join(
                    p[j] + " " + " ".join(m[int(d[(j + index) % 3])]) + " ."
                    for j in slots
                )

            for role, near in itertools.product(SLOTS, (True, False)):
                slots = (role, (role + 1) % 3, (role + 2) % 3)
                if not near:
                    slots = (*slots[1:], role)
                contents = statements(0, slots), statements(1, slots)
                for final in range(2):
                    earlier = tuple(
                        (
                            "the final account . "
                            if i == final
                            else "the draft account . "
                        )
                        + words
                        for i, words in enumerate(contents)
                    )
                    prompt = "the final account . " + fragments[role]
                    position = "near" if near else "far"
                    tag = f"{mode}/{position}/{order}/{role}/{final}"
                    yield controlled(
                        item.key,
                        tag,
                        Opening("labels", prompt, earlier),
                        names,
                        int(order[(role + final) % 3]),
                    )


def cases() -> Iterator[TestCase]:
    """Offer no examples from this registry for training or tuning."""
    yield from natural()
    yield from choices()
    yield from choices("more")
    yield from roles()
    yield from labels()


def save(dest: Path = REQUESTS) -> None:
    """Do not export the scoring key, expected wording, name lengths or permuted labels."""
    validate()
    extra.validate()
    counts: Counter[str] = Counter()
    table: dict[str, Opening] = {}
    for q in cases():
        counts[q.text.track] += 1
        code = q.text.code()
        if table.setdefault(code, q.text) != q.text:
            raise ValueError("Unrelated prompts share one identifier")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding="utf-8") as output:
        for k in sorted(table):
            print(*table[k].fields(), file=output, sep="\t")
    print(counts, "unique", len(table), digest(dest))


if __name__ == "__main__":
    save()
