"""Inspect selected decisions and count distinct unseen spellings after scoring."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.editions.write.repeat.cases import TRANSFER
from ai.training.editions.write.repeat.roles.matrix import Place, common, train
from ai.training.editions.write.repeat.roles.run import (
    ARMS,
    NEW,
    command,
    compile_tools,
)
from ai.training.editions.write.repeat.roles.score import FOCUS, Vocabulary, paired

if TYPE_CHECKING:
    from ai.training.editions.write.repeat.controlled import Trial
    from ai.training.editions.write.repeat.roles.matrix import Matrix

SELECT = {"court14", "audio13", "studio21"}


def inspect(z: Trial, table: Matrix) -> None:
    """Check the candidate form and any spelling witnesses against the training table."""
    c = z.r.current
    j = z.t.q.j
    x = z.t.q.x
    p = Place(x[j], z.r.answer[0][z.r.earlier], z.r.answer[0][c - 1], x[j + 1])
    u = table.pointer(p)
    forms = table.spellings(p.x, u.word, p.right)
    expected = (u.word, forms.direct or forms.analog.result or p.right)
    if z.continuation(FOCUS)[:2] != expected:
        raise ValueError("Recomputed choice does not agree")
    print("given", *z.t.q.prefix)
    print("issued", *z.r.answer[FOCUS])
    print("positions", p.left, p.x, p.right, "prior", p.earlier, "proposal", *u)
    if forms.direct:
        print("direct", forms.direct)
    else:
        print("from letters", *forms.analog)
        data = table.forms[(p.x, u.word)]
        for w in forms.analog[-2:]:
            if w:
                (d,) = [v for v in data[w] if common(w, v) and v.isalpha()]
                print("witness", w, d, data[w][d])
        print("pooled", *z.continuation(ARMS.index("pooled"))[:2])


def run() -> None:
    """Reconstruct the earlier decisions and collapse repeated subject spellings."""
    _, exe = compile_tools()
    source = TRANSFER.folder / "train"
    matrix = train(
        source.read_text(encoding="utf-8"), command([exe, source, "align"]), {"you"}
    )
    vocab = Vocabulary.prepare(NEW)
    totals: Counter[str] = Counter()
    hits: Counter[str] = Counter()
    unknown = set()
    for key, start, role, a, b in paired(NEW):
        if key in SELECT:
            print(key, start, "source", *a.t.q.x)
            inspect(a, matrix)
            inspect(b, matrix)
            print()
        if start != "near" or role != "subject":
            continue
        j = a.t.q.j + 1
        w, d = a.t.q.x[j], a.t.y[j]
        if d in vocab.all or d in a.t.q.x or d in a.t.q.prefix:
            continue
        totals[d] += 1
        hits[d] += a.hit(FOCUS).two and b.hit(FOCUS).two
        if w not in vocab.all:
            unknown.add(d)
    print("set", "distinct", "any_right", "always_right")
    for k, forms in (("new", set(totals)), ("both", unknown)):
        print(
            k,
            len(forms),
            sum(bool(hits[d]) for d in forms),
            sum(hits[d] == totals[d] for d in forms),
        )


if __name__ == "__main__":
    run()
