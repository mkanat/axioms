"""Draw blind comparison panels without consulting a single English link."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.rephrase.audit import more
from ai.training.rephrase.exchanges import END, OUT, START
from ai.training.rephrase.exchanges import read as pairs
from ai.training.rephrase.positions import positions
from ai.training.rephrase.score import rows
from ai.training.rephrase.study import parse
from ai.training.rephrase.summary import read

if TYPE_CHECKING:
    from ai.training.rephrase.exchanges import Words
    from ai.training.rephrase.score import Row

PLAN = {
    "ordinary": (80, ("free_count", "free", "dominant", "licensed")),
    "strong": (64, ("free", "dominant")),
    "different": (64, ("free_other_count", "free_other")),
    "twice": (48, ("either", "second", "fixed")),
}
BATCHES = 6


class Offer(NamedTuple):
    """The whole utterance, the coverage and the exact change of words."""

    output: Words
    share: float
    edit: str


class Coverage:
    """Reconstruct strength without reading any target alternatives."""

    def __init__(self) -> None:
        """Index counts from the unlinked text."""
        self.pairs = {
            (p.x, p.y): p.frames / (p.first + p.second - p.frames) for p in pairs()
        }
        self.usage = positions()

    def offer(self, text: Words, field: str) -> Offer:
        """Apply one edit and recover its observed coverage."""
        if field == "-":
            return Offer((), 0, "")
        edit, count, _ = parse(text, field)
        start, x, y = edit
        if x and y:
            share = self.pairs[(min(x, y), max(x, y))]
        else:
            left = text[start - 1] if start else START
            j = start + len(x)
            right = text[j] if j < len(text) else END
            total = self.usage[(left, x, right)] + self.usage[(left, y, right)]
            share = count / (total - count)
        return Offer(edit.apply(text), share, " ".join(x) + " / " + " ".join(y))


def key(display: str) -> str:
    """Tie one rating to the exact displayed pair."""
    return hashlib.sha256(display.encode()).hexdigest()[:12]


def sample(panel: str) -> None:
    """Follow the fixed plan in order and never draw a component twice."""
    usage = Coverage()
    source = {r.uid: r for r in rows(panel)}
    ready: dict[str, list[tuple[int, int]]] = defaultdict(list)
    stats: Counter[str] = Counter()
    for row, fields in read(panel, source):
        primary = usage.offer(row.text, fields["dominant"])
        other = usage.offer(row.text, fields["free_other"])
        first = usage.offer(row.text, fields["either"])
        second = usage.offer(first.output, fields["second"])
        eligible = {
            "ordinary": True,
            "strong": primary.share >= 0.125,
            "different": other.share >= 0.125,
            "twice": min(first.share, second.share) >= 0.125,
        }
        rank = number("rephrase-review:" + str(row.uid))
        for kind, yes in eligible.items():
            if yes:
                stats[kind] += 1
                if 4 <= len(row.text) <= 24:
                    ready[kind].append((rank, row.uid))
    print("All lengths", dict(stats))
    used: set[int] = set()
    chosen: dict[int, str] = {}
    for kind, (limit, _) in PLAN.items():
        taken = 0
        for _, uid in sorted(ready[kind]):
            group = source[uid].group
            if group in used:
                continue
            used.add(group)
            chosen[uid] = kind
            taken += 1
            if taken == limit:
                break
        print(kind, len(ready[kind]), taken)
    write(panel, source, chosen, usage)


def write(
    panel: str, source: dict[int, Row], chosen: dict[int, str], usage: Coverage
) -> None:
    """Balance displays across batches so one reader sees one rewrite per source."""
    seen: dict[str, str] = {}
    details: list[str] = []
    batches: list[dict[str, str]] = [{} for _ in range(BATCHES)]
    for (r, f), additional in zip(read(panel, source), more(panel), strict=True):
        if r.uid not in chosen:
            continue
        f.update(additional)
        label = chosen[r.uid]
        first = usage.offer(r.text, f["either"])
        variants: set[str] = set()
        for method in PLAN[label][1]:
            text = first.output if method in {"second", "fixed"} else r.text
            c = usage.offer(text, f[method])
            uid = "-"
            if c.output:
                display = " ".join(r.text) + "\t" + " ".join(c.output)
                uid = key(display)
                if uid in seen and display != seen[uid]:
                    raise ValueError("Hash collision")
                seen[uid] = display
                variants.add(uid)
            details.append(f"{label}\t{method}\t{r.uid}\t{uid}\t{c.share}\t{c.edit}")
        offset = number("rephrase-batch:" + str(r.uid))
        for i, uid in enumerate(sorted(variants)):
            batches[(offset + i) % BATCHES][uid] = seen[uid]
    folder = OUT / f"{panel}-review"
    folder.mkdir(exist_ok=True)
    (folder / "key.tsv").write_text("\n".join(details) + "\n", encoding="utf-8")
    for i, b in enumerate(batches):
        path = folder / f"read{i}.tsv"
        path.write_text(
            "".join(f"{k}\t{d}\n" for k, d in sorted(b.items())), encoding="utf-8"
        )
        print(path, len(b))


def report() -> None:
    """Require both readers to credit each property, including withdrawals."""
    ratings: dict[str, tuple[int, int]] = {}
    for line in (
        Path(__file__).with_name("ratings.tsv").read_text(encoding="utf-8").splitlines()
    ):
        uid, a, b = line.split("\t")
        ratings[uid] = (int(a), int(b))
    folder = OUT / "test-review"
    rendered: dict[str, str] = {}
    for i in range(BATCHES):
        for line in (folder / f"read{i}.tsv").read_text(encoding="utf-8").splitlines():
            uid, _, display = line.partition("\t")
            if key(display) != uid or uid in rendered:
                raise ValueError("Altered or repeated display")
            rendered[uid] = display
    if ratings.keys() != rendered.keys():
        raise ValueError("Incomplete readings")
    print("Agreement", sum(a == b for a, b in ratings.values()), len(ratings))
    print("Confusion", dict(Counter(ratings.values())))
    counts: dict[tuple[str, str], Counter[int]] = defaultdict(Counter)
    report: dict[tuple[str, str], dict[str, int]] = defaultdict(dict)
    with (folder / "key.tsv").open(encoding="utf-8") as f:
        for line in f:
            label, method, source, uid, _, _ = line.rstrip("\n").split("\t")
            value = min(ratings[uid]) if uid != "-" else -1
            counts[(label, method)][value] += 1
            report[(label, method)][source] = value
    for method, tally in counts.items():
        print(*method, tally.total(), dict(sorted(tally.items())))
    for label, (_, methods) in PLAN.items():
        before = report[(label, methods[0])]
        for method in methods[1:]:
            after = report[(label, method)]
            print(
                label,
                method,
                "strict gains",
                sum(after[k] == 3 and v < 3 for k, v in before.items()),
                "losses",
                sum(after[k] < 3 and v == 3 for k, v in before.items()),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["dev", "test", "report"])
    mode = parser.parse_args().mode
    if mode == "report":
        report()
    else:
        sample(mode)
