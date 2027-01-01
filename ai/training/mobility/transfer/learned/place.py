"""Place reciprocal substitutions in new positions on later PG-19 books."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

from ai.training.mobility.transfer.single.books import BOOKS
from ai.training.mobility.transfer.single.common import Use, table
from ai.training.mobility.transfer.single.encode import WORK, digest

HERE = Path(__file__).parent
LIMITS = (1, 10, 100)
SCALE = HERE.parent / "scale"


class Choice(NamedTuple):
    """Record the fixed destination along with exact training evidence."""

    b: str
    common: int
    union: int


def choices(limit: int) -> dict[str, Choice]:
    """Require distinct endpoints and both training thresholds."""
    pairs = table(SCALE / ("mutual.tsv" if limit == 100 else f"mutual{limit}.tsv"))
    result = {}
    for r in pairs:
        a, b = r["A"], r["B"]
        c, d = int(r["shared"]), int(r["union"])
        if a == b or a in result or b in result or c < 100 or 10 * c < d:
            raise ValueError(r)
        result[a] = Choice(b, c, d)
        result[b] = Choice(a, c, d)
    return result


class Sides:
    """Collect exact case-sensitive signed exposures only for the target words."""

    def __init__(self, words: set[str]) -> None:
        """Initialize one row per target."""
        self.before: dict[str, set[str]] = {a: set() for a in words}
        self.after: dict[str, set[str]] = {a: set() for a in words}

    def add(self, words: list[str]) -> None:
        """Consider boundary words and keep punctuation as an origin."""
        for i, a in enumerate(words):
            if a in self.before:
                if i:
                    self.before[a].add(words[i - 1])
                if i + 1 < len(words):
                    self.after[a].add(words[i + 1])

    def novel(self, b: str, left: str, right: str) -> int:
        """Count genuinely new immediate positions."""
        return int(left not in self.before[b]) + int(right not in self.after[b])


def read_train(
    maps: dict[int, dict[str, Choice]],
) -> tuple[set[bytes], dict[int, Sides]]:
    """Record paragraph digests to exclude exact duplicates at every scale."""
    seen = set()
    rows = {k: Sides(set(m)) for k, m in maps.items()}
    n = 0
    with (BOOKS / "train.txt").open(encoding="utf-8") as src:
        for line in src:
            t = line.split()
            if 6 <= len(t) <= 45:
                seen.add(sha256(" ".join(t).encode()).digest())
            for k in LIMITS:
                if n < k * 10**6:
                    rows[k].add(t)
            n += len(t)
            if n >= 100_000_000:
                break
    if n != 100_000_002:
        raise ValueError(n)
    return seen, rows


def titles(start: int = 2000, stop: int = 4000) -> list[str]:
    """Skip the training prefix and earlier evaluation panels."""
    after = []
    n = 0
    for r in table(BOOKS / "books.tsv"):
        if r["split"] == "train":
            if n >= 200_000_000:
                after.append(r["id"])
            n += int(r["tokens"])
    result = sorted(after, key=lambda x: digest("next-book/" + x))[start:stop]
    if len(set(result)) != stop - start:
        raise ValueError("book IDs")
    return result


class Panel:
    """One designated use per key, without changing the replacement."""

    def __init__(self, limit: int, rule: dict[str, Choice], exposure: Sides) -> None:
        """Prepare the counters and inventories."""
        self.limit = limit
        self.rule = rule
        self.exposure = exposure
        self.counts: Counter[tuple[str, int]] = Counter()
        self.questions: dict[tuple[str, str], tuple[str, Use]] = {}
        self.docs: set[str] = set()

    def consider(self, u: Use, priority: str) -> None:
        """Choose a use by digest in each eligible population."""
        t, i = u.tokens, u.pos
        a = t[i]
        c = self.rule[a]
        new = self.exposure.novel(c.b, t[i - 1], t[i + 1])
        self.counts[(a, new)] += 1
        if not new:
            return
        self.docs.add(u.doc)
        keys = [("source", a)]
        if self.limit == 100:
            keys.append(("book", u.doc))
            if new == 2:
                keys.append(("both", a))
        for key in keys:
            if key not in self.questions or self.questions[key][0] > priority:
                self.questions[key] = (priority, u)

    def export(self, shown: dict[str, str], controls: dict[str, str]) -> list[str]:
        """Preserve enough information to reproduce each complete display."""
        lines = []
        for (group, _), (_, u) in sorted(self.questions.items()):
            t, i = u.tokens, u.pos
            a = t[i]
            b, c, d = self.rule[a]
            new = self.exposure.novel(b, t[i - 1], t[i + 1])
            text = u.display(b)
            k = digest(text)[:20]
            if shown.setdefault(k, text) != text:
                raise ValueError(k)
            original = u.display(a)
            controls[digest(original)[:20]] = original
            lines.append(
                "\t".join(
                    map(str, (self.limit, group, u.doc, u.row, i, a, b, c, d, new, k))
                )
                + "\n"
            )
        return lines


def packet(
    shown: dict[str, str],
    controls: dict[str, str],
    *,
    stage: str = "learned",
    n: int = 150,
) -> None:
    """Mix in unchanged controls without exposing method labels."""
    extra = sorted(
        controls.keys() - shown.keys(), key=lambda k: digest("book-check/" + k)
    )[:n]
    filename = "controls.txt" if stage == "learned" else f"{stage}-controls.txt"
    (HERE / filename).write_text("".join(k + "\n" for k in extra))
    shown.update({k: controls[k] for k in extra})
    folder = WORK / stage
    folder.mkdir(parents=True, exist_ok=True)
    ids = sorted(shown, key=lambda k: digest(stage + "/" + k))
    packets = (len(ids) + 399) // 400
    print("displays", len(ids), "packets", packets, flush=True)
    for j in range(packets):
        keys = ids[j::packets]
        (folder / f"p{j}").write_text(
            "".join(
                f"{i // 10:03}.{i % 10} {shown[key]}\n" for i, key in enumerate(keys)
            )
        )
        print(j, len(keys))


def main() -> None:
    """Use the same held passages at all three sizes."""
    maps = {k: choices(k) for k in LIMITS}
    seen, exposures = read_train(maps)
    print("training complete", len(seen), flush=True)
    panels = [Panel(k, maps[k], exposures[k]) for k in LIMITS]
    by_source: dict[str, list[Panel]] = defaultdict(list)
    for p in panels:
        for a in p.rule:
            by_source[a].append(p)
    counts = Counter()
    for doc in titles():
        counts["books"] += 1
        for j, line in enumerate(
            (BOOKS / "parts" / doc).read_text(encoding="utf-8").splitlines()
        ):
            counts["rows"] += 1
            t = tuple(line.split())
            if (
                not 6 <= len(t) <= 45
                or not t[0][0].isupper()
                or t[-1] not in {".", "!", "?"}
            ):
                continue
            k = sha256(" ".join(t).encode()).digest()
            if k in seen:
                counts["repeat"] += 1
                continue
            seen.add(k)
            counts["eligible_rows"] += 1
            for i in range(1, len(t) - 1):
                a = t[i]
                if not a.isalpha() or not a.islower():
                    continue
                counts["slots"] += 1
                if a in by_source:
                    u = Use(doc, j, i, t)
                    key = u.code()
                    for panel in by_source[a]:
                        panel.consider(u, key)
    print(counts)
    (HERE / "base.tsv").write_text(
        "key\tn\n" + "".join(f"{k}\t{v}\n" for k, v in counts.items())
    )
    shown = {}
    controls = {}
    with (
        (HERE / "questions.tsv").open("w", encoding="utf-8") as manifest,
        (HERE / "coverage.tsv").open("w", encoding="utf-8") as coverage,
    ):
        print(
            "millions\tgroup\tdoc\trow\tindex\ta\tb\tshared\tunion\tnew\tid",
            file=manifest,
        )
        print("millions\ta\tb\told\tone\ttwo", file=coverage)
        for panel in panels:
            print(panel.limit, len(panel.docs), Counter(k[0] for k in panel.questions))
            manifest.writelines(panel.export(shown, controls))
            for a, c in sorted(panel.rule.items()):
                print(
                    panel.limit,
                    a,
                    c.b,
                    *(panel.counts[(a, s)] for s in range(3)),
                    sep="\t",
                    file=coverage,
                )
    packet(shown, controls)


if __name__ == "__main__":
    main()
