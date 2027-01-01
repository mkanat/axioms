"""Census of the four high-inclusion stress tests."""

from __future__ import annotations

from .common import choices, held, novelty, record, save
from .encode import HERE, digest

RULES = {
    "full95": ("full", 95, 1, "new"),
    "near95": ("near", 95, 6, "new"),
    "both95": ("near", 95, 1, "two"),
    "deep80": ("full", 80, 101, "two"),
}


def main() -> None:
    """Keep the predetermined top proposal unchanged across all uses."""
    shown: dict[str, str] = {}
    rows = []
    controls: dict[str, str] = {}
    for label, (rep, minimum, shared, novel) in RULES.items():
        for a, uses in held("dev").items():
            p = choices(rep).get((a, "dir"))
            if p is None or p.shared < shared or p.shared * 100 < minimum * p.left:
                continue
            for u in uses:
                status = novelty(u, p.b)
                if status == "seen" or (novel == "two" and status != "2"):
                    continue
                rows.append(record(label, "dev", u, p, shown))
                text = u.display(p.a)
                controls[digest(text)[:20]] = text
                break
    extra = sorted(
        controls.keys() - shown.keys(), key=lambda k: digest("control/" + k)
    )[:120]
    shown.update({k: controls[k] for k in extra})
    (HERE / "controls.txt").write_text("".join(k + "\n" for k in extra))
    save("first", rows, shown, 5)


if __name__ == "__main__":
    main()
