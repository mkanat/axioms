# Reproduce the return checks

Use Python 3.14 on a little-endian machine with a C++20 compiler. Run from the
project root. The [parent writer](../plan.md) and the
[common prose files](../../files.md) supply the corpus, training index, previous
links, literal witnesses, alignment candidates, replies and exposure checks. The
pilot uses its own small index throughout. The earlier introductions use the
[earlier corpus](../../../corpus/README.md) and its separate
[return experiment](../../../recurrence/plan.md).

## Verify the inputs

Separate manifests cover the initial [grouping comparison](plan.md), the
[order checks](sensitivity.md) and the additional score verification. Run these
commands in Bash with GNU sort.

```bash
set -e -o pipefail
p=ai/training/prose/returns/checks
w=tmp/symbols/prose/returns/checks
checks=ai.training.prose.returns.checks
mkdir -p "$w"
sha256sum -c "$p/frozen.sha256"
sha256sum -c "$p/before.sha256"
sha256sum -c "$p/sensitivity.sha256"
sha256sum -c "$p/details.sha256"
sha256sum -c "$p/witnesses/before.sha256"
sha256sum -c "$p/witnesses/novelty.sha256"
python3 -m unittest "$checks.test_checks" "$checks.test_coalitions" "$checks.test_details"
python3 -m unittest "$checks.witnesses.test_confirm" "$checks.witnesses.test_novelty"
python3 -m "$checks.boundaries" > "$w/boundaries.txt"
for base in tmp/symbols/prose/pilot tmp/symbols/recurrence/single tmp/symbols
do
    file="$base/links/index/words"
    unique=$(LC_ALL=C sort --temporary-directory="$w" --buffer-size=32M --parallel=1 --unique "$file" | wc -l)
    test "$(wc -l < "$file")" -eq "$unique"
    echo "$base $unique unique IDs including End"
done > "$w/words.txt"
for data in pilot introductions full
do
    python3 -m "$checks.preflight" "$data" --progress > "$w/$data.verify"
done
```

[Preflight](preflight.py) walks every raw training paragraph in order, checking
the token IDs against the case-folded words. It checks row boundaries, all
spelling counts, alphabetic and frequency flags, every previous occurrence in
the same paragraph and the rank of each bit block. A dictionary is reset at each
paragraph boundary. Total links and set bits must agree, including any padding
at the end.

[Boundaries](boundaries.py) takes all pilot cuts with any alignment, plus middle
and final cuts. At every selected cut it repeats the visible material twice,
first alone, then with seven unrelated tokens. It reruns the literal and return
writers and compares the proposals with the original run after restoring word
and request IDs. The check includes new spellings that renumber later words.

## Issue before scoring

The full runs produce sizeable ledgers. Run these commands one dataset at a time
if the working directory is constrained.

```bash
issue_returns_check() {
    local data=$1 split=$2 tag=$3
    python3 -m "$checks.issue" "$data" --split "$split" > "$w/$tag.issue"
    python3 -m "$checks.reverse" issue "$data" --split "$split" > "$w/$tag.reverse.issue"
    sha256sum "$w/$data.$split.group" "$w/$data.$split.reverse"
}
issue_returns_check pilot dev pilot
issue_returns_check introductions dev introductions
issue_returns_check full dev dev
issue_returns_check full test test
```

The [corroboration follow-up](witnesses/) was added after scoring development.
It uses the forward ledger and compares two of its outputs with the separately
issued [placement records](../support/run.py). Generate those first for the
pilot and both large runs.

```bash
support_returns_check() {
    local data=$1 split=$2 tag=$3
    python3 -m "$checks.witnesses.confirm" issue "$data" --split "$split" > "$w/witnesses/$tag.issue"
    sha256sum "$w/witnesses/$data.$split."{whole,column,counts}
    if [ "$data" != introductions ]
    then
        python3 -m "$checks.witnesses.confirm" compare "$data" --split "$split" > "$w/witnesses/$tag.check"
    fi
}
mkdir -p "$w/witnesses"
support_returns_check pilot dev pilot
support_returns_check introductions dev introductions
support_returns_check full dev dev
support_returns_check full test test
sha256sum -c "$p/issued.sha256"
```

The [first writer](group.cpp) sorts observations into groups, retaining the
earliest observation in a tie. The [second writer](reverse.cpp) reconstructs the
same records with the parent nomination and counting functions before reversing
the order of the voters and writing a second file. The only new information
about a held-out paragraph available to either writer is its prefix through the
requested position.

Each active One request uses 121 unsigned four-byte integers. First comes the
request number, then two panels of 60 integers each. Whole precedes columns.
Within a panel, groups follow the order of the table in [the plan](plan.md).
Each stores the selected origin, number of final supporters, flags and six
positions **before** fallback. The last six integers are the literal winner's
own proposed exchange. The bits from least to most significant mean

- the first winning contributor marked a move
- at least one winning contributor marked a move
- a tie for first at any decision
- X and Y were identical for the selected alignment
- the selected X extends beyond the sixth position
- the selected exchange changes its donor's writing
- supporters proposed different spellings
- every winning contributor marked a move
- the selected site had ambiguous placements at the best evidence level.

## Replay and count

```bash
count_returns_check() {
    local data=$1 split=$2 tag=$3
    python3 -m "$checks.replay" "$data" --split "$split" --controls > "$w/$tag.audit"
    python3 -m "$checks.reverse" replay "$data" --split "$split" > "$w/$tag.reverse.audit"
    python3 -m "$checks.measure" "$data" --split "$split" > "$w/$tag.txt"
    python3 -m "$checks.coalitions" "$data" "$w/$tag.txt" --split "$split" > "$w/$tag.coalitions"
    python3 -m "$checks.reverse" measure "$data" --split "$split" > "$w/$tag.reverse.txt"
    python3 -m "$checks.reverse" compare "$data" --split "$split" --score "$w/$tag.reverse.txt" > "$w/$tag.reverse.coalitions"
    python3 -m "$checks.witnesses.evaluate" "$data" --split "$split" > "$w/witnesses/$tag.tsv"
    python3 -m "$checks.witnesses.novelty" "$data" --split "$split" > "$w/witnesses/$tag.novelty.tsv"
    if [ "$data" != introductions ]
    then
        for kind in one three
        do
            python3 -m "$checks.details" "$data" --kind "$kind" --split "$split" > "$w/$tag.$kind.details"
        done
    fi
}
count_returns_check pilot dev pilot
count_returns_check introductions dev introductions
count_returns_check full dev dev
count_returns_check full test test
python3 -m "$checks.publish" --through test
diff -r "$p/results" "$w/summary"
```

[Replay](replay.py) checks every target token against raw text and the first use
of every unfamiliar word. It reconstructs the replies at the
[prespecified cuts](plan.md#independent-replay), examining every supplied site
at each selected cut. It checks their order, suffixes, support, maximality and
original votes. [Direct enumeration](direct.py) tries every start of the
returning phrase in the earlier text and every matching placement in the prompt.
It uses tuple slices, signed marks and counters. It compares the complete
multiset of pairs, all seven parent decision records and the extra
[grouping ballots](grouping.py). The same Python calculation checks all reversed
replies on the selected One cuts with pairs. This verification conditions on the
supplied set of literal origins. The [literal audit](../../literal/controls.md)
checks completeness separately.

The [first count](measure.py) locates each answer by request number. A
[second count](coalitions.py) walks whole paragraphs, checks six-position
eligibility against the exposure table, remembers the set of encountered
articles for each comparison and requires every reported field to agree.

The [parent score audit](details.py) requires both the One and Three
[score files](../report.py) from the pilot and full runs. It checks every marked
reply, splices each alternative by hand, verifies the fields of `.details.tsv`
and `.rules.tsv` and recounts the paired changes in `.broad.tsv`. Absolute
scores in that last file are checked only for groups containing issued replies
alone. The author's words and exposure indicators are shared inputs. Each
accumulated count has a separate 32-bit field, large enough for one observation
per opening. Article signs come from subtracting each method's count of exact
sixes on that article from the selected answer's count.

In the parent reports `first_page` takes the first marked reply, even if the
final writing did not change. Here `first6` takes the first **different** reply
for the pair of methods being compared, before requiring six words to remain. A
page with an early difference very near End can therefore have later eligible
differences omitted from this check.

To inspect a single issued One decision without the author's answer, run

```bash
python3 -m "$checks.trace" pilot 56693
python3 -m "$checks.trace" pilot 9906 --columns
```

The [trace](trace.py) includes the selected training positions and the
contributors to each winning vote. `X` denotes a transferred position, `.` a
literal word or punctuation mark and `-` End or padding. These patterns count
the actual supporters prior to any fallback.
