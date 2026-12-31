"""Replay positive witnesses against text and check a sample of complete elections."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.recurrence.ledger import DATA, SOURCE, numbers, records
from ai.training.recurrence.structure.collect import WORK, Pattern, Sites
from ai.training.recurrence.structure.prefix import openings
from ai.training.recurrence.structure.search import Location, patterns_for

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq


class Place(NamedTuple):
    """One original tokenized passage assigned by the search program."""

    loc: Location
    kind: str
    pattern: Pattern

    def check(self, row: list[str], forms: list[str], start: int) -> None:
        """Test all positions against the original raw tokenized paragraph."""
        x = [forms[t] for t in self.pattern.x]
        middle = [forms[t] for t in self.pattern.middle]
        tail = [forms[t] for t in self.pattern.tail]
        _, a, w = self.loc
        y = row[a : a + w]
        label = self.kind
        if label == "middle":
            expected = middle
        elif label == "literal":
            expected = x + middle + x[: self.pattern.shown] + tail
        else:
            if not w or len(y) != w or "" in y:
                raise ValueError("Invalid Y")
            if label.startswith("lead") and (a != 0 or start != self.loc.paragraph):
                raise ValueError("Witness has the wrong origin")
            if ("short" in label and w > 5) or ("fixed" in label and w != len(x)):
                raise ValueError("Incorrect width")
            if (label == "same" and x != y) or (label == "changed" and x == y):
                raise ValueError("Incorrect Mass")
            expected = y + middle + y + ([] if label == "both" else tail)
        if row[a : a + len(expected)] != expected:
            raise ValueError("Original text disagrees with indexed witness")


def places(split: str) -> Iterator[Place]:
    """Join both sets of witness positions to the queries they satisfied."""
    results = records(WORK / f"{split}.locations")
    for pattern, d in zip(patterns_for(split), results, strict=True):
        for name, value in d.items():
            location = Location(*numbers(value))
            if location.paragraph >= 0:
                yield Place(location, name, pattern)
    with (WORK / f"{split}.prefix").open(encoding="utf-8") as f:
        for seq, line in zip(openings(split), f, strict=True):
            paragraph, a = numbers(line)
            if paragraph >= 0:
                yield Place(
                    Location(paragraph, a, 0), "middle", Pattern((), seq, (), 0)
                )


def check_text(split: str) -> None:
    """Re-read every recorded hit in the UTF-8 text without the position index."""
    by_row: dict[int, list[Place]] = defaultdict(list)
    for site in places(split):
        by_row[site.loc.paragraph].append(site)
    pages = Articles("train")
    forms = (SOURCE / "index" / "words").read_text(encoding="utf-8").splitlines()
    forms.extend((DATA / f"{split}.new").read_text(encoding="utf-8").splitlines())
    for i, (r, group) in enumerate(sorted(by_row.items())):
        # Reopen the large raw text periodically to bound resident memory.
        if i and not i % 4096:
            pages = Articles("train")
        page = pages.by_row(r)
        text = [*pages.paragraphs(page)[r - page.first].casefold().split(), ""]
        for hit in group:
            hit.check(text, forms, page.first)
    print(
        sum(map(len, by_row.values())),
        "text witnesses on",
        len(by_row),
        "paragraphs",
        flush=True,
    )


def margins(a: Seq, b: Seq) -> tuple[int, int, int]:
    """Match both directions independently. Then discard overlapping positions."""
    n = min(len(a), len(b))
    left = next((j for j in range(n) if a[j] != b[j]), n)
    right = next((j for j in range(n) if a[-j - 1] != b[-j - 1]), n)
    matched = min(n, left + right)
    return max(len(a), len(b)) - matched, abs(len(a) - len(b)), -matched


def candidates(
    pool: Sites, d: Record, p: Seq
) -> Iterator[tuple[int, tuple[int, int, int]]]:
    """Find the supporting observations including all eligible non-returns."""
    x = p[int(d["w"]) :]
    b, c = int(d["b"]), int(d["c"])
    offset, n, _ = pool.frames[int(d["frame"])]
    for i in range(offset, offset + n):
        r, q, w, _ = pool.raw[4 * i : 4 * i + 4]
        if q - w < b + c:
            continue
        start = pool.starts[r]
        y = tuple(pool.text[start + w : start + q])
        if x[:b] == y[:b] and x[-c:] == y[-c:]:
            yield i, margins(x, y)


def proposal(pool: Sites, i: int, w: int) -> Seq:
    """Substitute negative position numbers at the first full return."""
    r, q, a, h = pool.raw[4 * i : 4 * i + 4]
    pos = pool.starts[r] + q
    end = pool.starts[r + 1]
    text = tuple(pool.text[pos : min(end, pos + 6 + a)])
    if h == 6 or w == 0:
        return text[:6]
    y = tuple(pool.text[pos - q : pos - q + a])
    first = next(k for k in range(6) if text[k : k + a] == y)
    if first != h:
        raise ValueError("Recorded return has the wrong offset")
    return (text[:h] + tuple(range(-1, -1 - w, -1)) + text[h + a :])[:6]


def election(
    pool: Sites, sites: list[int], p: Seq, w: int, *, column: bool = False
) -> tuple[int, Seq, int, int]:
    """Count the complete proposal from each site before replacing X."""
    all_votes = [proposal(pool, i, w) for i in sites]
    if column:
        active = list(range(len(sites)))
        tied = False
        for j in range(6):
            counts = Counter(all_votes[k][j] for k in active)
            winner = max(counts, key=counts.__getitem__)
            tied |= sum(n == counts[winner] for n in counts.values()) > 1
            active = [k for k in active if all_votes[k][j] == winner]
            if not winner:
                break
        k = active[0]
        output = tuple(p[-x - 1] if x < 0 else x for x in all_votes[k])
        return sites[k], output, len(active), int(tied)
    c = Counter(all_votes)
    chosen = max(c, key=c.__getitem__)
    output = tuple(p[-x - 1] if x < 0 else x for x in chosen)
    tied = sum(v == c[chosen] for v in c.values()) > 1
    return sites[all_votes.index(chosen)], output, c[chosen], int(tied)


def paired(
    pool: Sites, votes: list[tuple[int, tuple[int, int, int]]], p: Seq, d: Record
) -> None:
    """Rebuild all four Exact first ballots and the transfer after voting."""
    exact = [i for i, s in votes if not s[0]]
    longest = min(s[2] for i, s in votes)
    sites = exact or [i for i, s in votes if s[2] == longest]
    pages = {pool.raw[4 * i] for i in sites}
    returns = sum(pool.raw[4 * i + 3] < 6 for i in sites)
    expected = (int(bool(exact)), -longest, sites[0], len(sites), len(pages), returns)
    keys = ("exact", "matched", "first", "sites", "pages", "repeats")
    if expected != tuple(int(d[k]) for k in keys):
        raise ValueError("Different support in a paired control")
    w = int(d["w"])
    for method in ("literal", "move", "column", "step"):
        moving = method in {"move", "step"}
        column = method in {"column", "step"}
        i, answer, n, tie = election(pool, sites, p, w if moving else 0, column=column)
        if answer != numbers(d[method]) or (n, tie, i, pool.raw[4 * i + 3]) != numbers(
            d[method + "_vote"]
        ):
            raise ValueError("Paired control failed to reproduce")
        if not moving:
            after = election(pool, [i], p, w)[1]
            if after != numbers(d["after_step" if column else "after"]):
                raise ValueError("Wrong site for substitution after voting")


def replay(pool: Sites, d: Record, p: Seq, found: Record, extra: Record) -> int:
    """Verify a complete election in the full candidate set and both controls."""
    votes = list(candidates(pool, d, p))
    w = int(d["w"])
    if len(votes) != int(d["sites"]):
        raise ValueError("Missing witnesses")
    for j, label in enumerate(("move", "length", "ends")):
        best = min(v[j] for _, v in votes)
        choices = [i for i, r in votes if r[j] == best]
        site, value, n, tied = election(pool, choices, p, w)
        key = "chosen" if not j else label + "_site"
        if site != int(found[key]) or numbers(found[label]) != value:
            raise ValueError("Different winner")
        if not j:
            direct, plain, _, _ = election(pool, choices, p, 0)
            first = election(pool, choices[:1], p, w)[1]
            expected = (
                best,
                len(choices),
                choices[0],
                direct,
                n,
                tied,
                pool.raw[4 * site + 3],
            )
            keys = ("gap", "count", "first", "plain", "votes", "tied", "step")
            if (
                tuple(int(found[k]) for k in keys) != expected
                or numbers(found["raw"]) != plain
                or numbers(found["first_move"]) != first
            ):
                raise ValueError("Incorrect votes or literal control")
    paired(pool, votes, p, extra)
    return len(votes)


def check_votes(split: str) -> None:
    """Replay every 509th election and every 37th return in file order."""
    pool = Sites()
    n = total = returns = 0
    with (DATA / f"{split}.requests").open(encoding="utf-8") as f:
        rows = records(DATA / f"{split}.tsv")
        near = records(WORK / f"{split}.nearest")
        paired_rows = records(WORK / f"{split}.exact.tsv")
        for i, (line, d, found, extra) in enumerate(
            zip(f, rows, near, paired_rows, strict=True)
        ):
            motion = found["step"] != "6"
            returns += motion
            if i % 509 and (not motion or returns % 37):
                continue
            p = numbers(line)[2 : 2 + int(d["cut"])]
            total += replay(pool, d, p, found, extra)
            n += 1
    print(n, "elections with", total, "eligible training sites")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    check_text(args.split)
    check_votes(args.split)
