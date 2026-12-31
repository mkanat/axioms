# Replaying the alignment study

Run from the repository root with Python 3.12 or later, a C++20 compiler, Bash
and GNU coreutils. The scripts use only the Python standard library. Start with
the prepared
[training articles, locations and title inventory](../../corpus/articles/README.md)
and [original initials observations](../README.md#reproduction) for training,
development and test. They must describe the same snapshot. The replay uses
existing files in `tmp/symbols/initials`, `tmp/symbols/articles` and
`tmp/symbols/encyclopedia`. It stores derived data in the ignored
`tmp/symbols/initial-realign` directory.

```bash
set -euo pipefail
src=ai/training/initials/realign
module=ai.training.initials.realign
bash "$src/replay.sh"
python3 -m "$module.details" | cmp - "$src/results/details.txt"
python3 -m "$module.rare" | cmp - "$src/results/rare.txt"
bash "$src/transfer/replay.sh"
bash "$src/signs/replay.sh"
```

The [main replay](replay.sh) builds all masks, columns and open responses, and
checks the scores by byte comparison. It recreates the masked displays and reads
the original judgments. The additional `details` command checks the counts
behind the reported discrepancy examples and the additional Reverse controls.
The `rare` command uses the [reader study's selection](../reading/packet.py) to
check the 716 earlier proposals. The [transfer replay](transfer/replay.sh) also
rebuilds the original writers for both new source halves. The
[sign replay](signs/replay.sh) needs these decisions.

Each of the following also documents a more detailed standalone audit.

- [Independent name witnesses](witnesses/replay.md) checks the literal scan,
  supporting locations and each of the earlier reports.
- [Recounted omission marks](marks/README.md) goes beyond holding the original
  omission marks fixed and verifies its own source-specific replays.
- [Transfer columns](transfer/columns/README.md) independently recounts
  denominators and verifies an additional pooled reconstruction of the original
  rule.

## What is fixed

The [main plan](plan.md) and [input digests](before.sha256) precede the initial
assignment comparisons on the reused test articles.
[Training artifacts](train.sha256) include the original development decisions,
mark sets, bit assignments and saved column counts.
[Test digests](choices.sha256) cover the proposed positions, the original-style
writing and reverse writing. The [diagnostics](diagnostics.md) followed these
results. The two-way transfer and separate-sign checks have their own plans and
decision files. Hashes identify exact contents for replay. They do not prove
independent data or provide an external timestamp.

The original readings used 58 fresh AI reader contexts. The
[packet script](panel.py) chooses one occurrence for each short spelling,
permutes the items independently for sides A and B and writes only local
numbered displays. Each context saw one packet and the
[reading instructions](readers.md). Readers were asked to work directly, without
code for choosing answers, other sources or other readers. They could run
`panel check` on their packet for syntax, increasing positions and literal
initial-letter agreement. A successful check supplies no alternative readings or
scores. The reader sessions shared a model.

The packet hashes are in [displays.sha256](displays.sha256). The
[saved judgments](ratings.tsv) encode item hash, name start and letters for the
two sides. Digits are positions with 9 immediately before the open mark. `?`
indicates uncertainty and `-` a rejected relationship. `panel gather` originally
verified and combined the separate responses. The replay does not overwrite them
or call any reader. It checks [their digest](ratings.sha256) and reconstructs
every item and both judgments before scoring. No outside reader is needed for
reproduction.

## Reading the outputs

- The [development](results/dev.assess.txt) and [test](results/test.blind.txt)
  reading totals start with coverage counts, then show exact hits for each
  method. `title` checks the full title. `name` checks the agreed expression
  start. `initial` checks the agreed first contributor. `letters` requires every
  contributing word. `same` and `different` indicate whether any candidate
  differs in its **start**. `neither` means neither a title nor an exact Reverse
  reference was available. `other` excludes initials beginning in O. `outside`
  excludes rows where `of` could begin a permitted reading.
- The [development](results/dev.writes.txt) and [test](results/test.writes.txt)
  writing totals use `z` and `pair` for one- and two-position answers and
  `given` for the projected spelling in the known-form check. `used` counts the
  projection switch even if both methods proposed the same spelling. `fixed`
  retains the original checked pair switch where a projection exists. In the
  ignored writing file each method's entry is its proposal and four trailing
  bits for first Revised, first Prefer, pair Revised and pair Prefer.
  [The scorer](writing.py) also verifies every original decision and switch.
- The [development](results/dev.inverse.txt) and
  [test](results/test.inverse.txt) reverse totals include one row per task.
  `proposed` counts nonempty responses. `literal` takes the leading directly
  observed whole phrase, `match` restricts this to complete initial matches,
  `back-` and `fall-` try the indirect name if the respective direct rule is
  blank, and `page-` counts indirect names by page. `original` supplies the
  parent literal first token or pair. Dashes indicate inapplicable counts.
- Paired rows count different answers, gained exact matches, lost exact matches
  and the net change. A changed miss can still be a miss. Missing comparison
  rows indicate no response change among the listed contrasts. Page or spelling
  counts in these three main reports refer to groups with at least one changed
  answer. The two omission extremes remove one such group at a time. Neither is
  a confidence interval.
- [Reassignment history](results/learn.txt), [cycle votes](results/cycle.txt)
  and [diagnostic writing counts](results/diagnose.txt) separate the steps of
  the feedback check. For the agreed-word panel, `same` counts the exact
  contributor set, `other` counts the right spelling with a different selection,
  `project` counts actual checked projections, and `exact` and `alias` are the
  corresponding checked successes from the same or different positions.
  `literal` counts correct literal responses without the switch.
