"""Pair the explanations with their controls and assign blinded readings."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from hashlib import sha256
from typing import NamedTuple

from ai.training.answers.discover import OUT, discover, observations, recognize
from ai.training.answers.study import HERE, path, questions

RULES = (
    "combined",
    "adjusted",
    "shift0",
    "long",
    "common",
    "role",
    "moved",
    "moved_long",
)
FOLDER = OUT / "read"
RATINGS = HERE / "ratings.tsv"


def hash_text(text: str) -> str:
    """Use a fixed ordering independent of score, answer length or condition."""
    return sha256(text.encode("utf-8")).hexdigest()[:16]


class Exchange(NamedTuple):
    """One full question and one complete answer."""

    question: str
    answer: str
    fill: str

    def code(self) -> str:
        """Verify both the order of the words and the identification of the prompt."""
        return hash_text(self.question + "\n" + self.answer)


type Panel = dict[str, dict[str, Exchange]]


def panel() -> Panel:
    """Swap only Y, including any length change, preserving the correct X."""
    entries = [
        json.loads(line)
        for line in path("reasons").read_text(encoding="utf-8").splitlines()
    ]
    prompts = list(questions("reasons"))
    if [row["prompt"] for row in entries] != prompts or len(set(prompts)) != len(
        prompts
    ):
        raise ValueError("Missing or duplicated prompt")
    choices = {row["prompt"]: row["choices"] for row in entries}
    frames = discover(observations())
    groups: dict[bool, list[str]] = defaultdict(list)
    result: Panel = {}
    for prompt in prompts:
        _, echo = recognize(frames, prompt)
        groups[len(echo) == 1].append(prompt)
        result[prompt] = {
            name: Exchange(
                prompt, choices[prompt][name]["answer"], choices[prompt][name]["text"]
            )
            for name in RULES[:-2]
            if name in choices[prompt]
        }
    for group in groups.values():
        group.sort(key=lambda p: hash_text(f"move {p}"))
        for i, prompt in enumerate(group):
            frame, echo = recognize(frames, prompt)
            source = choices[group[(i + 1) % len(group)]]
            for before, after in (("combined", "moved"), ("long", "moved_long")):
                if before in source:
                    reply = frame.reply(echo, tuple(source[before]["text"].split()))
                    result[prompt][after] = Exchange(
                        prompt, " ".join(reply[:-1]) + reply[-1], source[before]["text"]
                    )
    return result


def allocate(displays: Panel) -> dict[str, list[Exchange]]:
    """No reader sees a second answer to a question. Share ratings on exact repeats."""
    bins: dict[str, list[Exchange]] = defaultdict(list)
    for group in ("a", "b"):
        for question, options in displays.items():
            start = int(hash_text(group + question), 16)
            order = sorted(
                set(options.values()), key=lambda v: hash_text(group + v.code())
            )
            for i, item in enumerate(order):
                bins[f"{group}{(start + i) % len(RULES)}"].append(item)
    for code, items in bins.items():
        items.sort(key=lambda v: hash_text(code + v.code()))
    return dict(sorted(bins.items()))


def prepare(labels: dict[str, list[Exchange]]) -> None:
    """Write unlabeled, permuted sets of exchanges for independent readers."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    for code, items in labels.items():
        with (FOLDER / f"{code}.tsv").open("w", encoding="utf-8") as stream:
            for item in items:
                print(item.code(), item.question, item.answer, sep="\t", file=stream)
        print(code, len(items))


def collect(labels: dict[str, list[Exchange]]) -> None:
    """Verify codes, reader coverage and levels before combining the scores."""
    ratings: dict[str, list[int]] = defaultdict(list)
    for code, items in labels.items():
        rows = (FOLDER / f"{code}-scores.tsv").read_text(encoding="utf-8").splitlines()
        for line, item in zip(rows, items, strict=True):
            key, level = line.split("\t")
            if key != item.code() or level not in {"0", "1", "2", "3"}:
                raise ValueError((code, key, level, item))
            ratings[key].append(int(level))
    if any(len(values) != 2 for values in ratings.values()):
        raise ValueError("Incomplete or repeated judgment")
    with RATINGS.open("w", encoding="utf-8") as stream:
        for item, values in sorted(ratings.items()):
            print(item, *values, sep="\t", file=stream)


def report(displays: Panel, *, details: bool) -> None:
    """Use the lower of two ratings. Missing outputs receive no credit."""
    rows = RATINGS.read_text(encoding="utf-8").splitlines()
    scores = {
        key: (int(a), int(b)) for key, a, b in (line.split("\t") for line in rows)
    }
    expected = {item.code() for group in displays.values() for item in group.values()}
    if (
        set(scores) != expected
        or len(rows) != len(expected)
        or any(v not in range(4) for group in scores.values() for v in group)
    ):
        raise ValueError("Rating codes or levels differ from expected exchanges")
    print(
        len(scores),
        "displays",
        sum(a == b for a, b in scores.values()),
        "agreement",
        sum((a >= 2) == (b >= 2) for a, b in scores.values()),
        "same accepted",
    )
    for rule in RULES:
        ratings = [
            min(scores[options[rule].code()]) if rule in options else -1
            for options in displays.values()
        ]
        fills = Counter(
            options[rule].fill for options in displays.values() if rule in options
        )
        print(
            rule,
            "answered",
            sum(r >= 0 for r in ratings),
            "wording",
            sum(r >= 1 for r in ratings),
            "accepted",
            sum(r >= 2 for r in ratings),
            "specific",
            sum(r >= 3 for r in ratings),
            "one",
            sum(
                r >= 2 and len(q.split()) == 4
                for q, r in zip(displays, ratings, strict=True)
            ),
            "distinct",
            len(fills),
            "modal",
            fills.most_common(2),
        )
    for a, b in (
        ("combined", "adjusted"),
        ("combined", "shift0"),
        ("combined", "moved"),
        ("combined", "common"),
        ("long", "combined"),
        ("long", "moved_long"),
        ("long", "common"),
    ):
        pairs = Counter(
            (
                a in g and min(scores[g[a].code()]) >= 2,
                b in g and min(scores[g[b].code()]) >= 2,
            )
            for g in displays.values()
        )
        print(a, b, "gained", pairs[(True, False)], "lost", pairs[(False, True)])
    if details:
        for q, options in displays.items():
            print(
                q,
                *(
                    f"{name} {item.answer} {scores[item.code()]}"
                    for name, item in options.items()
                ),
                sep="\t",
            )


def main() -> None:
    """Prepare displays, combine the reader sheets or reproduce the tallies."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["prepare", "collect", "report"])
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    displays = panel()
    if args.step == "report":
        report(displays, details=args.details)
    elif args.step == "prepare":
        prepare(allocate(displays))
    else:
        collect(allocate(displays))


if __name__ == "__main__":
    main()
