"""Run both implementations on invented articles with ambiguous repeated spellings."""

from __future__ import annotations

import subprocess
from array import array
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import build
from ai.training.prose import prepare

from . import outcomes, positions, replay, score
from .sites import REPLY, ROOT, TRANSFER, Corpus, Training, varied

if TYPE_CHECKING:
    from .sites import Opening, Words

HERE = Path(__file__).resolve().parent.parent
WORK = ROOT / "prose" / "joint" / "carry" / "check"


class Trial(NamedTuple):
    """A paragraph opening, its continuation and selected cuts in that opening."""

    prefix: str
    future: str
    count: int = 1


PRELUDE = (
    "After the long holiday the families returned to the river where "
    "people often walked and visited one another before work every summer . "
    "The bridge and the surrounding meadows looked much greener than before ."
)
TRAINING = (
    "Today Linden asked Amber about Amber as the day grew late . Amber left .",
    "Today Linden asked Cedar about Cedar as the day grew late . Cedar stayed .",
    "Today Hazel asked Linden about Hazel as the day grew late . Hazel left .",
    "Today Linden asked Rowan about Oak .",
    "Today Linden asked Pine about Linden .",
    "Near Dale the towns of Dale and Dale Creek voted in early June . Dale won .",
    "Near Dale the towns of Elm and Elm Creek voted in early June . Dale won .",
    "The mayor of Amber claimed that Amber would host the games . Amber declined .",
    "The mayor of Cedar claimed that Cedar would host the games . Cedar declined .",
    "The mayor of Cherry claimed that Cherry would host the games . Amber declined .",
    "The ferry to Amber serves Amber Bay and Amber Island every summer . Amber is nearby .",
    "The ferry to Cedar serves Cedar Bay and Cedar Island every summer . Cedar is nearby .",
    "Children in Birch visited Birch each spring until the floods . Years later Birch closed .",
    "Children in Aspen visited Aspen each spring until the floods . Days later Aspen closed .",
    f"{PRELUDE} The town of Ash was known for the recently discovered Ash nesting ground . After a very long and bitter winter , Ash",
    f"{PRELUDE} The town of Fir was known for the recently discovered Fir nesting ground . After a very long and bitter winter , Fir",
    "The concert in Amber opened with Amber playing in the rain . Amber finished .",
    "The concert in Cedar opened with Cedar playing in the rain . Flowers fell .",
)
TRIALS = (
    Trial(
        "Today Linden asked Linden about",
        "Linden as the day grew late . Linden settled in .",
    ),
    Trial(
        "Near Dale the towns of Aster and",
        "Aster Creek voted in early June . Dale won .",
    ),
    Trial(
        "The mayor of Onyx claimed",
        "that Onyx would host the games . Onyx declined .",
        2,
    ),
    Trial(
        "The ferry to Willow serves",
        "Willow Bay and Willow Island every summer . Willow is nearby .",
    ),
    Trial(
        "Children in Mallow visited",
        "Mallow each spring until the floods . Years later Mallow closed .",
    ),
    Trial(
        f"{PRELUDE} The town of Tilia was",
        "known for the recently discovered Tilia nesting ground . After a very long and bitter winter , Tilia",
        6,
    ),
    Trial(
        "The concert in Zinnia opened",
        "with Zinnia playing in the rain . Flowers fell .",
    ),
    Trial("Near Dale the towns of Aster and", "Aster Creek voted in early June ."),
    Trial("The mayor of Onyx claimed", "that"),
)


def prepare_inputs(root: Path) -> Corpus:
    """Give the temporary fixture its own complete vocabulary and paragraph files."""
    base = root / "prose" / "pilot"
    links = base / "links"
    dev = base / "prose" / "dev"
    train = dev.parent / "train"
    for folder in (links, dev, train, dev.parent / "literal", dev.parent / "overlap"):
        folder.mkdir(parents=True, exist_ok=True)
    (links / "train.txt").write_text("\n".join(TRAINING) + "\n", encoding="utf-8")
    build(links / "train.txt", links / "index")
    ids = prepare.vocabulary(links / "index")
    n = len(ids)
    authored = [f"{t.prefix} {t.future}" for t in TRIALS]
    prepare.encoded(authored, ids, dev)
    (dev / "new").write_text("".join(f"{w}\n" for w in list(ids)[n:]), encoding="utf-8")
    prepare.letters(ids, dev / "letters")
    (dev / "pages").write_bytes(array("I", range(len(TRIALS))).tobytes())
    (train / "pages").write_bytes(array("I", range(len(TRAINING))).tobytes())
    overlap = array("I", [0] * (2 * len(TRIALS)))
    overlap[11] = 2 + sum(len(s.split()) + 1 for s in TRAINING[:14])
    (dev.parent / "overlap" / "dev.rows").write_bytes(overlap.tobytes())
    c = Corpus("pilot", root=root)
    c.source.mkdir(parents=True)
    c.output.mkdir(parents=True)
    return c


def width(t: Training, q: Words) -> int:
    """Check every possible ending at every address in the small fixture."""
    return max(
        n
        for n in range(1, len(q) + 1)
        if any(tuple(t.text[p : p + n]) == q[-n:] for p in range(2, len(t.text) - n))
    )


def transfer(t: Training, o: Opening) -> tuple[bytes, bytes]:
    """Give the writer a confirmed earlier vote, including all its evidence fields."""
    src = t.inspect(o.words, len(o.words))
    best, count = Counter(s.marked for s in src).most_common(1)[0]
    chosen = next(s for s in src if s.marked == best)
    plain = Counter(s.raw[:6] for s in src).most_common(1)[0][0]
    raw = next(s for s in src if s.raw[:6] == plain)
    same = [s for s in src if s.mask == chosen.mask and s.d == chosen.d]
    exact = [s for s in src if s.marked == best]
    if not chosen.mask or varied(same) != 3:
        raise ValueError("Fixture does not confirm this transfer")
    frequency = Counter(t.text)
    other = min(
        (v for v in reversed(o.words) if v != chosen.x),
        key=lambda w: abs(frequency[w] - frequency[chosen.x]),
    )
    tied = int(sum(x == count for x in Counter(s.marked for s in src).values()) > 1)
    record = TRANSFER.pack(
        o.i,
        len(o.words),
        len(src),
        chosen.p,
        chosen.d,
        chosen.mask,
        chosen.x,
        chosen.y,
        o.words[-chosen.d - 1],
        other,
        frequency[chosen.x],
        frequency[other],
        count,
        tied,
        len(same),
        varied(same),
        len(exact),
        varied(exact),
        raw.p,
        raw.d,
        raw.mask,
        raw.x,
        raw.y,
    )
    return record, REPLY.pack(o.i, *(chosen.x if w < 0 else w for w in best))


def write_inputs(c: Corpus) -> None:
    """Set the literal width at the selected cuts and submit only those openings."""
    training = Training(c)
    one = array("I", [0]) * (8 * c.first(len(TRIALS)))
    with (
        (c.source / "whole").open("wb") as records,
        (c.source / "whole.replies").open("wb") as answers,
    ):
        for row, trial in enumerate(TRIALS):
            for j in range(trial.count):
                i = c.first(row) + len(trial.prefix.split()) - 1 + j
                o = c.opening(i)
                one[i * 8] = width(training, o.words)
                if one[i * 8] + 2 > min(32, len(o.words)):
                    raise ValueError("Ineligible synthetic request")
                record, reply = transfer(training, o)
                records.write(record)
                answers.write(reply)
    (c.dir.parent / "literal" / "dev.one").write_bytes(one.tobytes())


def run_cpp(c: Corpus) -> None:
    """Build and invoke the unmodified writer and scorer in private scratch."""
    common = [c.base, c.split, c.source / "whole"]
    for name, args in (("write", ()), ("report", (c.output / "rows",))):
        exe = c.output / name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-pthread",
                HERE / (name + ".cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        subprocess.run([exe, *common, *args, c.output], check=True)


def check(c: Corpus) -> None:
    """Require all five kinds of support and test both limits of the horizon."""
    a = score.Author(c)
    rows = list(a.read())
    if (
        not rows[0].votes["other"].initial
        or not rows[0].votes["unlinked"].initial
        or not rows[1].votes["strict"].initial
        or not rows[1].votes["incidental"].initial
    ):
        raise ValueError("Missing alternate or fixed positions")
    if rows[-1].left >= 0 or rows[-2].left != 6:
        raise ValueError("Unexpected End placement")
    points = [
        d.claim
        for d in outcomes.decisions(a)
        if d.claim.donor == "donor" and d.claim.interval == "outside"
    ]
    categories = {point.category(1) for point in points if point.view == "raw"}
    if categories != {"moves", "stays", "both", "neither", "no_witness"}:
        raise ValueError(categories)
    if not any(p.k == 17 and p.extra == 6 for p in points):
        raise ValueError("No test of the twelfth position")
    changes = [t for t in positions.Aligned(a).collect() if t.method == "supported"]
    if len(changes) == len({t.p for t in changes}):
        raise ValueError("No repeated target positions")
    print("All five support classes, both limits and repeated questions verified.")


def main() -> None:
    """Leave all source and demonstration files untouched."""
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK) as folder:
        c = prepare_inputs(Path(folder))
        write_inputs(c)
        run_cpp(c)
        replay.replay(c)
        score.score(c)
        outcomes.score(c)
        positions.process(c)
        check(c)


if __name__ == "__main__":
    main()
