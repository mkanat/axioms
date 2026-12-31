"""Answer one factual continuation by aligning on the subject and proposed names."""

from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.definitions.run import HORIZON, Corpus
from ai.training.names.run import SOURCES
from ai.training.phrasing.data import OUT, prompts
from ai.training.phrasing.evidence import Study
from ai.training.subjects.run import Text

if TYPE_CHECKING:
    from ai.training.phrasing.evidence import Evidence, Request

type Rank = tuple[int, ...]


def ranks(e: Evidence, shifted: Evidence) -> dict[str, Rank]:
    """Reduce each family of observations to a small number of decisions."""
    m = e.letters
    s = e.other
    early, near, d = m
    linked = int(e.back)
    end = int(e.following >= 3)
    local = early + near + linked + end
    # Every observed position precedes an absent position.
    at = -e.at if e.local else -HORIZON
    place = (e.following, -d, at)
    other = (s.aligned, s.both)
    tail = (*other, *place)
    joint = local + int(s.aligned >= 2)
    result: dict[str, Rank] = {
        "joint": (joint, *tail),
        "more": (joint + e.local + int(s.aligned >= 5), *tail),
        "co": (s.both,),
        "two": other,
        "drop_own": (joint - early - linked, *tail),
        "drop_near": (joint - near, *other, e.following, at),
        "drop_early": (joint - early, *tail),
        "drop_end": (joint - end, *other, -d, at),
        "drop_rows": (local, *place),
        "rotated": (
            joint - early - linked + shifted.letters.early + shifted.back,
            *tail,
        ),
        "exact_leads": (
            joint - early - near + e.words.early + e.words.near,
            *other,
            e.following,
            -e.words.distance,
            at,
        ),
    }
    for name, n in (
        ("mentions", s.both),
        ("close", s.nearby),
        ("right", s.right),
        ("left", s.left),
        ("narrow", s.narrow),
    ):
        result[name] = (local + int(n >= 2), n, s.both, *place)
    result["first"] = (at,) if e.local else ()
    result["last"] = (e.following, at) if e.local else ()
    result["local"] = (local, *place) if e.local else ()
    result["early"] = (early, e.following, at) if e.local else ()
    return result


def choose(trial: Request) -> dict[str, list[str]]:
    """Return all ties for inspection. The actual proposal is first alphabetically."""
    scores: dict[str, dict[str, Rank]] = {}
    obs = trial.observations
    for i, row in enumerate(obs):
        other = obs[(i + len(obs) // 2) % len(obs)]
        for name, rank in ranks(row, other).items():
            values = scores.setdefault(name, {})
            if rank and (name != "co" or row.other.both):
                values[row.title] = rank
    answers = {}
    for name, values in scores.items():
        best = max(values.values(), default=())
        answers[name] = sorted(x for x, r in values.items() if r == best)
    return answers


def describe(trial: Request) -> None:
    """Give the article numbers and evidence for every chosen name."""
    print(trial.prompt)
    print("Inferred subject", trial.subject, "row", trial.row, "origins", trial.cues)
    winners = choose(trial)
    for name, answers in winners.items():
        print(name, *answers[:3])
    for record in trial.observations:
        if any(record.title in answers[:1] for answers in winners.values()):
            print(record)


def save(study: Study, source: str, panel: str) -> None:
    """Freeze prompt, proposals and evidence before opening the reference file."""
    OUT.mkdir(exist_ok=True, parents=True)
    path = OUT / f"{source}-{panel}.tsv"
    log = path.with_suffix(".rows")
    replies = []
    methods: dict[str, None] = {}
    with log.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "i",
                "answer",
                "own_row",
                "at",
                "following",
                "back",
                "words_early",
                "words_near",
                "words_distance",
                "early",
                "near",
                "distance",
                "both",
                "nearby",
                "right",
                "left",
                "narrow",
                "aligned",
            ]
        )
        for i, p in enumerate(prompts(panel)):
            request = study.question(p)
            for e in request.observations:
                writer.writerow(
                    [
                        i,
                        e.title,
                        e.own_row,
                        e.at,
                        e.following,
                        int(e.back),
                        *e.words,
                        *e.letters,
                        *e.other,
                    ]
                )
            answers = choose(request)
            methods.update(dict.fromkeys(answers))
            replies.append(
                ([i, p, request.row, request.subject, " ".join(request.cues)], answers)
            )
            if (i + 1) % 40 == 0:
                print(path, i + 1, flush=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["i", "prompt", "row", "subject", "origins", *methods])
        for tags, props in replies:
            writer.writerow([*tags, *("|".join(props.get(m, ())) for m in methods)])
    for f in (path, log):
        print(f, sha256(f.read_bytes()).hexdigest())


def main() -> None:
    """Use the study on isolated questions or reproduce either full panel."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--panel", choices=["dev", "test"], default="test")
    parser.add_argument("--ask", nargs="+")
    args = parser.parse_args()
    folder = ROOT / args.source
    book = Corpus(folder)
    study = Study(book, Text(folder / "train.txt", book))
    if args.ask:
        for text in args.ask:
            describe(study.question(text))
    else:
        save(study, args.source, args.panel)


if __name__ == "__main__":
    main()
