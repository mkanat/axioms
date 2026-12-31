"""Read new sentences using either middle, or a rotated control middle."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.participants.extract import OUT, ROOT, intervals
from ai.training.participants.panel import KEY, read
from ai.training.participants.positions import learn, observations
from ai.training.participants.rewrite import candidates, example, uid
from ai.training.participants.scope import FOLLOW
from ai.training.participants.variation import choices, proposals, rotated

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.participants.positions import Positions
    from ai.training.participants.rewrite import Example
    from ai.training.participants.variation import Changes


LEDGER = OUT / "vary.tsv"
RATINGS = Path(__file__).with_name("vary.tsv")


def sources(p: Positions, changes: Changes) -> Iterator[tuple[Example, str, str, str]]:
    """Take new English leads and held-out utterances with a candidate interior."""
    wanted = choices(changes)
    words = {p.order.long(w) if key else w for key, w in wanted}
    rows = {
        n for n, (_, m, _) in observations(OUT / "structured-train.tsv") if m in words
    }
    root = ROOT / "structured"
    with (root / "train.txt").open("rb") as src, (root / "train.ids").open("rb") as ids:
        for n, (text, page) in enumerate(zip(src, ids, strict=True)):
            if n in rows:
                for span in intervals(text):
                    if span.inside not in words:
                        continue
                    item = example(p, n, text, span)
                    if item and item.role and item.edges:
                        name = page.strip().decode()
                        yield item, "structured", name, "s" + name
    root = ROOT / "tatoeba"
    labels = (root / "test.ids").read_text(encoding="utf-8").splitlines()
    groups = (root / "test.groups").read_text(encoding="utf-8").splitlines()
    for item in candidates(p, "tatoeba", "test"):
        if (item.wide, item.word) in wanted and item.role and item.edges:
            yield item, "tatoeba", labels[item.row], "t" + groups[item.row]


def selected(p: Positions, changes: Changes) -> Iterator[tuple[Example, str, str, int]]:
    """Keep up to twelve complete sentences per ordered pair of middles."""
    groups = (ROOT / "tatoeba/test.groups").read_text(encoding="utf-8").splitlines()
    used: set[str] = set()
    text: set[str] = set()
    for path in KEY, FOLLOW:
        for line in path.read_text(encoding="utf-8").splitlines():
            f = line.split("\t")
            text.add(f[12].casefold())
            if f[3] == "tatoeba":
                used.add("t" + groups[int(f[6])])
            if f[3] == "extra":
                used.add("s" + f[5])
    observed: Counter[int] = Counter()
    for s, corpus, page, group in sorted(sources(p, changes), key=lambda t: t[0].key()):
        if group in used or s.original().casefold() in text:
            continue
        for i, pair in enumerate(changes):
            if observed[i] < 12 and pair[int(s.wide)] == s.word:
                used.add(group)
                text.add(s.original().casefold())
                observed[i] += 1
                yield s, corpus, page, i
                break
    print("Selected", observed)


def prepare() -> None:
    """Separate the three possible edits of a sentence across different readers."""
    p = learn()
    changes = proposals(p)
    control = rotated(changes)[0]
    left = {b: a for a, b in control}
    ledger = []
    tasks: list[list[str]] = [[] for _ in range(3)]
    for i, (item, source, page, k) in enumerate(selected(p, changes)):
        m, n = changes[k]
        fields = [
            source,
            page,
            str(item.row),
            str(item.part.start),
            str(int(item.wide)),
            m.decode(),
            n.decode(),
        ]
        other = left[n] if item.wide else control[k][1]
        for j, (mode, mid) in enumerate(
            [
                ("same", item.word),
                ("changed", m if item.wide else n),
                ("rotated", other),
            ]
        ):
            edit = item._replace(word=mid).display(p, "both")
            display = item.original() + "\t" + edit
            h = uid(display)
            batch = (i + j) % 3
            tasks[batch].append(h + "\t" + display)
            ledger.append(
                "\t".join([h, str(batch), mode, *fields, mid.decode(), display])
            )
    LEDGER.write_text("\n".join(ledger) + "\n", encoding="utf-8")
    for i, task in enumerate(tasks):
        (OUT / f"vary{i}.tsv").write_text(
            "\n".join(sorted(task)) + "\n", encoding="utf-8"
        )
    print([len(t) for t in tasks], sha256(LEDGER.read_bytes()).hexdigest())


def score() -> None:
    """Check display identities and tabulate the new readings."""
    labels = read(RATINGS)
    seen: set[str] = set()
    retained: Counter[str] = Counter()
    tally: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        f = line.split("\t", 11)
        h = f[0]
        if uid(f[-1]) != h or h in seen:
            raise ValueError("Changed or duplicate display")
        seen.add(h)
        a, b = labels[h]
        if a == b == "2":
            retained[f[-1].split("\t")[0]] += 1
        pair = f[8] + "-" + f[9]
        for category in (
            "total",
            f[3],
            pair,
            pair + ("_shorten" if f[7] == "1" else "_expand"),
        ):
            c = tally[(category, f[2])]
            c["n"] += 1
            c["natural"] += a in {"1", "2"} and b in {"1", "2"}
            c["kept"] += a == b == "2"
            c["uncertain"] += "?" in {a, b}
    if seen != labels.keys():
        raise ValueError("Unmatched labels")
    print("Agreement", sum(a == b for a, b in labels.values()), len(labels))
    print("Distinct sources with any preserved edit", len(retained))
    for key, c in sorted(tally.items()):
        print(*key, dict(c))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    if parser.parse_args().prepare:
        prepare()
    else:
        score()
