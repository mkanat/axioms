# Reproducing the contested-position comparison

Prepare the [original interior files](../reproduce.md) first. Run from the
repository root on a little-endian machine with Python 3.14 standard library.
Allow about 150 MiB additional storage and 3 GiB of available memory. The passes
take a few minutes on one CPU.

```sh
set -e
a=ai/training/recurrence/interior/clues
t=tmp/symbols/recurrence/interior/clues
mkdir -p "$t"
sha256sum -c "$a/before.sha256"
python3 -m unittest ai.training.recurrence.interior.clues.test_clues
for s in dev test
do
    for pass in write audit report balance
    do
        python3 -m "ai.training.recurrence.interior.clues.$pass" "$s" > "$t/$s-$pass.txt"
        cmp "$t/$s-$pass.txt" "$a/$s-$pass.txt"
    done
    sha256sum -c "$a/$s.sha256"
done
python3 -m ai.training.recurrence.interior.clues.trace test prefix 13327 14 --change 4 "men's"
python3 -m ai.training.recurrence.interior.clues.trace test observed 13327 14 --change 4 "men's"
python3 -m ai.training.recurrence.interior.clues.trace test prefix 2400 63
```

[The decision procedure](elect.py) rebuilds the retained ties on the ordinary
opening and post-return tasks, compares their training witnesses and selects a
proposal. [The writer](write.py) requires the old Tie and the earlier
column-then-Tie choices to agree on **every** eligible contest. It outputs
`.votes` with request identifiers, first disputed position h, length of J,
number of leading proposals, count of different offered spellings at h, count
also present in J, flags for Cue's word, support and presence of the overall
most frequent Mass among the proposals at h. The site IDs follow in the recorded
order, then the corresponding proposals.

The [independent replay](audit.py) samples the first and every 137th original
tie thereafter, before checking its first disputed position. It compares the
recorded choices to an explicit vote over the training sites, using direct
sequence superposition and a separate count of column matches.
[The tests](test_clues.py) include short repeated sequences, reversal, markers,
an End at the disputed position, and use of overall occurrence counts.

## Reading the reports

[Scoring](report.py) reads the earlier prompt IDs, verifies the actual opening,
and retrieves the reference only after decisions are saved. `.changes` indexes
gains and losses of Cue against Tie at six real positions. [Trace](trace.py)
uses the same observations before and after an optional edit inside J. Positions
and rows are zero-based. The [balance check](balance.py) counts first-position
changes by the new word and lists the ten most frequently chosen on changes,
with the spelling and terminal conventions preserved.

- `panel` gives the number of contests, number with at least two, three, six
  real tokens left, then six with the entire earlier path correct, six with that
  path and every word through h − 1 correct, and pages with at least one
  six-token opportunity. Generated returns can fail before this decision.
- Each procedure line gives hits on the next position (including End), first
  two, three and six real positions, then the full reply through six or an
  earlier End. The next two groups of five give changes, gains, losses, pages
  with a net gain and pages with a net loss, first at six, then at one. `here`
  gives disputed positions correct followed by these same five counts there.
  `pair` changes the baseline from Tie to the second named rule.
- `present` requires that some offered spelling already occurs in J. `no_top`
  excludes contests offering the most common training Mass (`the`). `first` and
  `first_position` use the first Cue change per page and per target position,
  before checking remaining length or upstream agreement. `unique` and `many`
  refer to the different offered spellings already in J on changes. `once` and
  `repeated` refer to support for the whole proposal. `only_inside` requires the
  cue absent from the remainder of the opening before the return. `absent_donor`
  requires absence from J′ of the selected Cue supporter and `both` requires
  both absences.
- `mass` measures the shared number of Masses when h matches in J. `signed` and
  `run` respectively count all matches and the contiguous run through h at the
  best displacement. `reverse` and `back` reverse J for these choices. `column`
  uses the earlier column counts. `cue_first` uses Cue before these and
  `column_first` uses it afterward. `top` prioritizes only the globally most
  common Mass. `frequent` uses overall counts for every offered word at h.
