"""Check concentrations, ambiguous letter gains and the omitted whole-U condition."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from itertools import pairwise
from math import sqrt
from statistics import variance
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.boundaries import Division, compare
from ai.training.movement_letters.compete.judge import READERS
from ai.training.movement_letters.compete.reconsider import HERE, PRIMARY, WORK, Context
from ai.training.movement_letters.compete.score import read, sections
from ai.training.movement_letters.compete.write import NEW
from ai.training.movement_letters.cuts import units
from ai.training.movement_letters.motions import LETTERS, signs
from ai.training.movement_letters.panels import Reference, project
from ai.training.movement_letters.shorter.propose import Writer
from ai.training.questions.run import Edit

if TYPE_CHECKING:
    from ai.training.movement_letters.compete.reconsider import Origin
    from ai.training.movement_letters.compete.score import Group
    from ai.training.questions.panel import Words


def uncertainty(groups: Group, supply: dict[str, int]) -> None:
    """Quantify sampling variation of count differences in the eligible frame."""
    for control in ("old", "output", "total", "adjacent"):
        for spaces in (False, True):
            total = 0.0
            risk = 0.0
            for name, rows in groups.items():
                d = [
                    int(q.hit(PRIMARY, spaces=spaces))
                    - int(q.hit(control, spaces=spaces))
                    for q in rows
                ]
                n = len(d)
                size = supply[name]
                total += size * sum(d) / n
                risk += size * (size - n) * variance(d) / n
            print(
                "Difference",
                control,
                "words" if spaces else "letters",
                f"{total:.2f}",
                f"{sqrt(risk):.2f}",
            )


def show_support(context: Context) -> None:
    """Report the observations behind the examples in the text."""
    writer = Writer().old
    for u, w in (("mells", "smells"), ("aw", "saw")):
        print(
            "Move boundary",
            u,
            context.usage[u],
            w,
            context.usage[w],
            context.support[w],
        )
    for h, u, v, w in (
        ("has", "aheart", "a", "heart"),
        ("has", "aflat", "a", "flat"),
        ("have", "nobody", "no", "body"),
    ):
        print(
            "Split",
            h,
            u,
            v,
            w,
            *(context.usage[x] for x in (u, v, w)),
            context.pairs[v + " " + w],
            *(context.book.first[h][x] for x in (u, v)),
            *(context.distinct[h + " " + x] for x in (u, v)),
            context.book.second[h][w],
        )
        for x in (u, v):
            e = writer.match.get(h)
            table = writer.table
            print(
                "Reading",
                h,
                x,
                table.condition[(Edit(h, h, ""), x)],
                table.kept[(table.add, h, x)],
                e,
                table.condition[(e, x)] if e else 0,
            )


def sensitivity(context: Context) -> None:
    """Restore adjacent-pair witnesses omitted where U never appears alone."""
    labels = {
        line.split()[0]
        for line in (READERS / "selection.tsv").read_text(encoding="ascii").splitlines()
    }
    missing: list[tuple[str, Origin, Words]] = []
    with (DEST / "test.ids").open(encoding="ascii") as ids:
        for line, row, goal, sign in zip(
            ids, units("test"), units("test", given=True), signs("test"), strict=True
        ):
            if not sign or not goal or not (item := context.origin(row, sign)):
                continue
            changed = context.revise(item, PRIMARY)
            uid = line.strip()
            if changed and changed.head and changed.head != item.head:
                print(
                    "Changed H",
                    uid,
                    item.head,
                    changed.head,
                    item.following,
                    *changed.row[1:3],
                    changed.row == goal,
                )
            if (
                item.kind != "held"
                and not context.usage[item.following]
                and not changed
            ):
                missing.append((uid, item, goal))
    absent = {item.following for _, item, _ in missing}
    for row in context.nested.rows("train"):
        for v, w in pairwise(row):
            if v + w in absent:
                context.pairs[v + " " + w] += 1
    totals: Counter[str] = Counter()
    for uid, item, goal in missing:
        alternative = context.revise(item, "adjacent")
        if alternative:
            totals["adjacent"] += 1
            totals["in_panel"] += uid in labels
        changed = context.revise(item, PRIMARY)
        if changed:
            totals[item.kind] += 1
            compare(
                totals,
                Division.of(goal),
                Division.of(item.row),
                Division.of(changed.row),
            )
    print("Without whole U", len(missing), sorted(totals.items()))


def concentrate(context: Context, groups: Group) -> None:
    """Inspect the actual cut supporting each letter gain and loss."""
    with (WORK / f"{NEW}.tsv").open(encoding="ascii") as file:
        raw = {
            r["uid"]: tuple(r["source"].split()[:-1])
            for r in csv.DictReader(file, delimiter="\t")
        }
    for name in ("rejoin", "short", "ask", "reject_split"):
        method = "adjacent" if name == "reject_split" else PRIMARY
        heads: Counter[tuple[str, str]] = Counter()
        counts: Counter[str] = Counter()
        gains: Counter[str] = Counter()
        for q in groups[name]:
            if not q.target.accepted:
                continue
            item = context.origin(raw[q.item.uid], ".")
            if not item or not (change := context.revise(item, method)):
                raise ValueError("Different intervention")
            goal = project(q.item.text)[:-1]
            old = Division.of(item.row)
            new = Division.of(change.row)
            (added,) = new.gaps - old.gaps
            ok = added in Division.of(goal).gaps
            counts["initial"] += item.row == goal
            counts["after"] += change.row == goal
            counts["added_correct"] += ok
            if q.hit(method) == q.hit("old"):
                continue
            direction = "gain" if q.hit(method) else "loss"
            counts[direction] += 1
            counts[direction + "_correct"] += ok
            heads[(direction, item.reading.x if item.reading else item.head)] += 1
            if direction == "gain":
                gains[change.row[1] if name == "rejoin" else item.following] += 1
        print(name, sorted(counts.items()), sorted(heads.items()), gains.most_common(6))


def private(groups: Group, corpus: bytes) -> str:
    """Find the first occurrence of either spelling using local original replies."""
    body = {}
    for sheet in sorted(READERS.glob("pair-??-a.tsv")):
        with sheet.open(encoding="utf-8") as file:
            for line in file:
                uid, answer = line.rstrip("\n").split("\t")
                if answer != "-":
                    body[uid] = project(tuple(tokenize(answer).split()))
    matches = []
    for rows in groups.values():
        for q in rows:
            if not q.target.accepted:
                continue
            reply = body[q.item.uid]
            if Reference.answer(reply) != q.target:
                raise ValueError("Different reading")
            for words in (project(q.item.text), reply):
                phrase = "".join(words[:-1]).encode("ascii")
                start = corpus.find(phrase)
                if start >= 0:
                    matches.append(
                        f"{q.item.uid}\t{words[-1]}\t{start}\t{len(phrase)}\n"
                    )
                    break
    return "".join(sorted(matches))


def unseen(groups: Group, *, local: bool) -> None:
    """Verify each exclusion via its training offset without storing the reply."""
    corpus = (LETTERS / "train.letters").read_bytes().lower()
    if local:
        (WORK / "seen.tsv").write_text(private(groups, corpus), encoding="ascii")
    text = (WORK if local else HERE).joinpath("seen.tsv").read_text(encoding="ascii")
    queries = {
        q.item.uid: q for rows in groups.values() for q in rows if q.target.accepted
    }
    used = set()
    for line in text.splitlines():
        uid, end, start, n = line.split()
        raw = corpus[int(start) : int(start) + int(n)].decode("ascii")
        q = queries[uid]
        if uid in used or not raw.isalpha() or end not in {".", "?"}:
            raise ValueError("Malformed exclusion")
        if end == ".":
            if raw != "".join(project(q.item.text)[:-1]):
                raise ValueError("Missing prompt witness")
        elif q.target.string != Reference.answer((raw, "?")).string:
            raise ValueError("Missing answer witness")
        used.add(uid)
    for name, rows in sorted(groups.items()):
        clean = [q for q in rows if q.target.accepted and q.item.uid not in used]
        print(
            "Unseen",
            name,
            len(clean),
            *(
                sum(q.hit(k, spaces=s) for q in clean)
                for k in ("old", PRIMARY)
                for s in (False, True)
            ),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private", action="store_true")
    args = parser.parse_args()
    data, numbers = sections(NEW, read(NEW))
    uncertainty(data, numbers)
    observations = Context.load()
    show_support(observations)
    concentrate(observations, data)
    sensitivity(observations)
    unseen(data, local=args.private)
