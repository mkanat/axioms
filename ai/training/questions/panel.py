"""Draw independent English rows before inspecting proposed changes of order."""

from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT
from ai.training.corpus.tatoeba import DEST

WORK = ROOT / "questions"
HERE = Path(__file__).parent
FORMS = {".": "ask", "?": "tell"}
SIZES = {"dev": 80, "test": 240}
BATCH = 80
type Words = tuple[str, ...]


def word(token: str) -> bool:
    """Allow hyphens and apostrophes attached to letters in the supplied tokens."""
    return token.replace("'", "").replace("-", "").isalpha()


def eligible(tokens: Words) -> bool:
    """Keep 3 to 20 words between Start and the requested End marks."""
    return (
        4 <= len(tokens) <= 21 and tokens[-1] in FORMS and all(map(word, tokens[:-1]))
    )


def fingerprint(tokens: Words) -> str:
    """Identify a reader's exact change without redistributing the source rows."""
    return sha256(" ".join(tokens).casefold().encode()).hexdigest()


def priority(uid: str) -> bytes:
    """Use each source ID solely for sampling."""
    return sha256(f"questions/{uid}".encode("ascii")).digest()


class Item(NamedTuple):
    """One source row, with contributor information for attribution and checks."""

    uid: str
    text: Words
    owner: str
    group: str


def pool(split: str) -> dict[str, list[Item]]:
    """Choose one row per component and rank by hashed ID within End marks."""
    best: dict[str, Item] = {}
    counts: dict[str, int] = dict.fromkeys(FORMS, 0)
    with (
        (DEST / f"{split}.txt").open(encoding="utf-8") as rows,
        (DEST / f"{split}.ids").open(encoding="ascii") as ids,
        (DEST / f"{split}.owners").open(encoding="utf-8") as owners,
        (DEST / f"{split}.groups").open(encoding="ascii") as groups,
    ):
        for line, number, owner, component in zip(
            rows, ids, owners, groups, strict=True
        ):
            tokens = tuple(line.split())
            if not eligible(tokens):
                continue
            counts[tokens[-1]] += 1
            uid = number.strip()
            group = component.strip()
            if group not in best or priority(uid) < priority(best[group].uid):
                best[group] = Item(uid, tokens, owner.strip(), group)
    print(split, "eligible", counts, "components", len(best))
    result = {}
    for mark, direction in FORMS.items():
        candidates = [r for r in best.values() if r.text[-1] == mark]
        ranked = sorted(candidates, key=lambda r: priority(r.uid))
        print(split, direction, "after component check", len(ranked))
        result[direction] = ranked
    return result


def draw(split: str) -> dict[str, list[Item]]:
    """Keep the desired number per End mark."""
    return {direction: rows[: SIZES[split]] for direction, rows in pool(split).items()}


def source(split: str, batch: int, rows: list[Item]) -> None:
    """Show only sentence ID and text to a reader."""
    target = WORK / f"{split}-{batch}.tsv"
    target.write_text(
        "".join(f"{r.uid}\t{' '.join(r.text)}\n" for r in rows), encoding="utf-8"
    )


def read(path: Path, rows: list[Item]) -> dict[str, str]:
    """Check all IDs and End marks and return normalized reader responses."""
    data: dict[str, str] = {}
    records = path.read_text(encoding="utf-8").splitlines()
    for item, line in zip(rows, records, strict=True):
        uid, answer = line.split("\t")
        if uid != item.uid or uid in data:
            raise ValueError(f"Mismatched ID {uid} in {path}")
        if answer == "-":
            data[uid] = "-"
            continue
        tokens = tuple(tokenize(answer).split())
        expected = "?" if item.text[-1] == "." else "."
        if not tokens or tokens[-1] != expected:
            raise ValueError(f"Wrong ending for {uid} in {path}")
        data[uid] = fingerprint(tokens)
    return data


def prepare(split: str, *, collect: bool) -> None:
    """Write the review set or retain only the checked answer digests."""
    samples = draw(split)
    material = [
        row
        for pair in zip(samples["ask"], samples["tell"], strict=True)
        for row in pair
    ]
    evaluate(split, material, collect=collect)


def evaluate(
    split: str, material: list[Item], *, collect: bool, blind_ids: bool = False
) -> None:
    """Check all blind writer rows before storing the reference hashes."""
    rows: list[str] = []
    WORK.mkdir(exist_ok=True, parents=True)
    for i in range(0, len(material), BATCH):
        section = material[i : i + BATCH]
        batch = i // BATCH
        visible = (
            [
                r._replace(uid=priority(f"sheet/{split}/{r.uid}").hex()[:12])
                for r in section
            ]
            if blind_ids
            else section
        )
        if collect:
            reviews = [
                read(WORK / f"{split}-{batch}-{name}.tsv", visible)
                for name in ("a" if split == "dev" else "ab")
            ]
            for item, shown in zip(section, visible, strict=True):
                answers = [data[shown.uid] for data in reviews]
                rows.append("\t".join([item.uid, *answers]))
        else:
            source(split, batch, visible)
    if collect:
        (HERE / f"{split}.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SIZES)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    prepare(args.split, collect=args.collect)
