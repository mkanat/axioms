"""Audit who supplied a completion and how often the whole aligned frame recurs."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.utterances.measure import absent, cases
from ai.training.utterances.observe import DATA, OUT
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.utterances.measure import Row
    from ai.training.utterances.study import Trial

type Text = tuple[str, ...]
type Fixed = tuple[tuple[int, str], ...]
OWNERS = ("CK", "CF", "CH")


class Frame(NamedTuple):
    """Keep the exact positions at which the old and proposed rows agree."""

    width: int
    fixed: Fixed

    @classmethod
    def align(cls, old: Text, new: Text) -> Frame:
        """Keep punctuation and word repetitions but omit the changing columns."""
        aligned = enumerate(zip(old, new, strict=True))
        return cls(len(old), tuple((i, x) for i, (x, y) in aligned if x == y))

    def fits(self, row: Text) -> bool:
        """Require Start, End and every unchanging position to match."""
        return len(row) == self.width and all(row[i] == x for i, x in self.fixed)


class Revision(NamedTuple):
    """A changed continuation and the record that supplied the old one."""

    uid: int
    group: int
    source: int
    source_group: int
    old: Text
    new: Text
    gain: bool
    loss: bool
    novel: bool
    method: str

    def frame(self) -> Frame:
        """Allow changes at the opening position and all emitted replacements."""
        return Frame.align(self.old, self.new)


def training_groups() -> list[int]:
    """Return the linked training component of each row."""
    with (DATA / "train.groups").open(encoding="utf-8") as rows:
        return list(map(int, rows))


def events(
    q: Trial, row: Row, book: Index, group: int, *, novel: bool
) -> Iterator[Revision]:
    """Identify proposed changes from the original precomputed test predictions."""
    n = int(row["row"])
    start, stop = book.starts[n : n + 2]
    old = tuple(book.words[w] for w in book.text[start : stop - 1])
    prefix = tuple(q.prompt.split())
    if old[len(prefix) :] != tuple(row["copy"].split()):
        raise ValueError("Wrong source ending")
    for method, comparison in (("oneway", "copy"), ("walk", "oneway")):
        if row[method] == row[comparison]:
            continue
        yield Revision(
            q.uid,
            q.group,
            n,
            group,
            old,
            prefix + tuple(row[method].split()),
            row[method] == q.target,
            row[comparison] == q.target,
            novel,
            method,
        )


def tally(counts: Counter[str], q: Trial, row: Row, *, novel: bool) -> None:
    """Keep all prompts, including abstentions, in the owner comparison."""
    counts["all"] += 1
    counts["covered"] += bool(row["row"])
    counts["new"] += novel
    counts["copied"] += row["copy"] == q.target
    for method, base in (("oneway", "copy"), ("walk", "oneway")):
        different = row[method] != row[base]
        gain = different and row[method] == q.target
        counts[method + "_exact"] += row[method] == q.target
        counts[method + "_changes"] += different
        counts[method + "_gain"] += gain
        counts[method + "_loss"] += different and row[base] == q.target
        counts[method + "_new_gain"] += gain and novel


def revisions(book: Index) -> list[Revision]:
    """Check actual prompt and component uniqueness before measuring concentration."""
    trials = panel("test", 4)
    groups_in_test = {q.group for q in trials}
    if len({q.prompt for q in trials}) != len(trials) or len(groups_in_test) != len(
        trials
    ):
        raise ValueError("Repeated test prompt or group")
    groups = training_groups()
    if not groups_in_test.isdisjoint(groups):
        raise ValueError("Shared component across splits")
    norm = Index(OUT / "normalized")
    train_owners = (DATA / "train.owners").read_text(encoding="utf-8").splitlines()
    by_owner: dict[str, Counter[str]] = defaultdict(Counter)
    changed: list[Revision] = []
    for q, row in cases(OUT, trials, "test-4", earlier=False):
        novel = absent(norm, q.target)
        bucket = q.owner if q.owner in OWNERS else "others"
        tally(by_owner[bucket], q, row, novel=novel)
        if row["row"]:
            supplied = train_owners[int(row["row"])] in OWNERS
            sides = int(q.owner in OWNERS) + int(supplied)
            tally(by_owner[f"endpoints {sides}"], q, row, novel=novel)
        if row["oneway"] != row["copy"]:
            changed.extend(events(q, row, book, groups[int(row["row"])], novel=novel))
        elif row["walk"] != row["copy"]:
            raise ValueError("Recursive change without a first change")
    for owner in (*OWNERS, "others", "endpoints 0", "endpoints 1", "endpoints 2"):
        print(owner, dict(by_owner[owner]))
    return changed


type Hits = dict[Frame, dict[int, set[Text]]]


def matching(book: Index, selected: set[Frame], split: str) -> Hits:
    """Index each requested frame on its least frequent unchanging Mass."""
    todo: dict[int, dict[tuple[int, str], list[Frame]]] = {}
    hits: Hits = {}
    for frame in selected:
        col = min(frame.fixed, key=lambda key: book.frequency(book.ids[key[1]]))
        todo.setdefault(frame.width, {}).setdefault(col, []).append(frame)
        hits[frame] = defaultdict(set)
    with (
        (DATA / f"{split}.txt").open(encoding="utf-8") as text,
        (DATA / f"{split}.groups").open(encoding="utf-8") as groups,
    ):
        for raw, group in zip(text, groups, strict=True):
            words = tuple(raw.casefold().split())
            look = todo.get(len(words))
            if not look:
                continue
            for pair in enumerate(words):
                for frame in look.get(pair, []):
                    if frame.fits(words):
                        hits[frame][int(group)].add(words)
    return hits


def third(r: Revision, hits: Hits) -> bool:
    """Seek a third distinct spelling outside both known components."""
    return any(
        text not in {r.old, r.new}
        for group, items in hits[r.frame()].items()
        if group not in {r.group, r.source_group}
        for text in items
    )


def report(label: str, records: Iterable[Revision]) -> None:
    """Count distinct beneficiaries as well as distinct uses of one source."""
    data = list(records)
    print(
        label,
        len(data),
        "source IDs, groups, frames, endings",
        len({x.source for x in data}),
        len({x.source_group for x in data}),
        len({x.frame() for x in data}),
        len({x.new[4:] for x in data}),
        "new",
        sum(x.novel and x.gain for x in data),
        "gains",
        sum(x.gain for x in data),
        "losses",
        sum(x.loss for x in data),
    )


def examples(frames: set[Frame], split: str) -> None:
    """Recover all aligned examples, with the original credits and components."""
    with (
        (DATA / f"{split}.txt").open(encoding="utf-8") as text,
        (DATA / f"{split}.groups").open(encoding="utf-8") as groups,
        (DATA / f"{split}.ids").open(encoding="utf-8") as ids,
        (DATA / f"{split}.owners").open(encoding="utf-8") as owners,
    ):
        for raw, group, uid, owner in zip(text, groups, ids, owners, strict=True):
            words = tuple(raw.casefold().split())
            if any(frame.fits(words) for frame in frames):
                print(split, uid.strip(), owner.strip(), group.strip(), raw.strip())


def main(show: list[int]) -> None:
    """Count repeated frames in training and the other held-out components."""
    book = Index(DATA / "index")
    changes = revisions(book)
    frames = {r.frame() for r in changes}
    for method in ("oneway", "walk"):
        rows = [r for r in changes if r.method == method]
        report(method, rows)
        report(method + " gains", (r for r in rows if r.gain))
        report(method + " gains and losses", (r for r in rows if r.gain or r.loss))
        report(method + " new gains", (r for r in rows if r.gain and r.novel))
    seen: set[Revision] = set()
    for split in ("train", "dev", "test"):
        hits = matching(book, frames, split)
        for method in ("oneway", "walk"):
            rows = [r for r in changes if r.method == method and third(r, hits)]
            seen.update(rows)
            report(f"{method} with another {split} group", rows)
            if method == "walk":
                print(
                    "gained or lost",
                    [(r.uid, r.gain) for r in rows if r.gain or r.loss],
                )
        if show:
            examples(
                {r.frame() for r in changes if r.uid in show and r.method == "walk"},
                split,
            )
    for method in ("oneway", "walk"):
        report(
            f"{method} with another group anywhere",
            (r for r in seen if r.method == method),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", nargs="+", type=int, default=[])
    main(parser.parse_args().show)
