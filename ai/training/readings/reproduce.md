# Reproduce the four-use comparison

Use the [November 2023 article corpus](../corpus/articles/README.md) including
its page lookup and four position indices, and the
[May 2026 prose and evaluation links](../corpus/links/README.md) including its
repeat tables. Their manifests identify the inputs. The additional programs here
use the Python standard library and a C++20 compiler. We used Python 3.14.11 on
little-endian Linux with four-byte unsigned integers. The vocabulary merge took
about 1.9 GiB of memory. The main test scans each stayed below 0.5 GiB. Allow
about 6 GiB of additional scratch space with default cleanup.

Run from the repository root. The first two commands need no corpus.

```sh
sha256sum -c ai/training/readings/before.sha256
python3 -m unittest ai.training.readings.test_readings ai.training.readings.test_writing
python3 -m ai.training.readings.corpus
python3 -m ai.training.readings.run dev
python3 -m ai.training.readings.run test
sha256sum -c ai/training/readings/outputs.sha256
python3 -m ai.training.readings.audit evaluate
python3 -m ai.training.readings.explain
```

The [protocol](protocol.md), [initial tests](test_readings.py) and all decision
programs were fixed before test. SHA-256 of [the freeze manifest](before.sha256)
was `6a6aafb9887cca18e348954ee25e4a9f22f8cba1a3e343597be92d2f2d18adb0`. The
[output manifest](outputs.sha256) covers the full scratch tables and
predictions. [publish.py](publish.py) and [explain.py](explain.py) were added
after the freeze. The former extracts compact tables from those outputs. The
latter reopens saved results for the [examples](examples.md). Neither changes a
choice.

`run` also accepts `--stage sample`, `primary`, `prose` or `redraws`. Run the
sample stage first. It creates all three draws. Each other stage rebuilds, uses
and then removes its own compact `.rows` files. To inspect them, pass
`--retain-rows` and allow about 4.3 GiB per test draw.
`python3 -m ai.training.readings.publish` regenerates both compact tables and
their scratch manifest. Verify the existing manifest before replacing it.

## What the programs do

All generated corpus data stay under `tmp/symbols/readings/`. A prefix such as
`test.0` means the primary draw. `test.0.prose` is the separate writing check.

1. [sample.py](sample.py) writes four original-case windows per question to
   `.text`. Source page and paragraph, token offset, paragraph length and
   destination ID go to `.keys`. [prose.py](prose.py) draws from all prose on
   different pages using the same spellings, with locations in `.positions` and
   no destinations.
2. [corpus.py](corpus.py) unifies the training token IDs.
   [records.py](records.py) produces `.views` with ID, frequency and letter
   flags, and [records.cpp](records.cpp) scans each training shard in
   overlapping blocks. Each 20-byte record preserves one earlier site of W, its
   successor and exact references to any supplied Masses in the twelve
   surrounding slots. Absent words, missing positions and boundaries cannot
   supply matches. [row.hpp](row.hpp) defines the format.
3. [compare.hpp](compare.hpp) selects visible positions for each rule.
   [compare.cpp](compare.cpp) counts which subsets of the four uses match each
   site, including no uses. `.support` also records shifted intersections.
   [other.cpp](other.cpp) counts the larger-component, alternative-origin and
   shifted-window controls in `.other`. For any cue position p, a small set of
   bits records eligible centers p−6 through p+6 within the same paragraph. This
   lets a streaming scan count each new center and each new intersection only
   once.
4. [choose.py](choose.py) compares the six pairs in order 12, 13, 14, 23,
   24, 34. `.choices` contains fractions and the set of best assignments as bits
   1, 2 and 4. Use 1 pairs with 2, 3 and 4 respectively. `.partners` separately
   saves masked decisions. [write.cpp](write.cpp) saves up to ten proposed
   training IDs per rule and hypothetical companion in `.next`. ID zero marks a
   training edge and cannot be proposed. To decode positive ID i, read
   zero-based line i of `words`.
5. [score.py](score.py) opens the reference ledger for `.report`.
   [writing.py](writing.py) scores the previously saved proposals against the
   hidden next Masses in `.writing`. The small [tests](test_readings.py)
   independently enumerate support counts, larger components and rotations,
   check all 24 presentations, change hidden words and replace the other three
   contexts entirely. Two more [writing tests](test_writing.py) were added after
   the freeze to verify complete candidate lists, tied companions, empty lists
   and writing scores against direct enumeration.

For new masked tasks use only `.partners` and `.next` as sealed predictions. The
full-window copy diagnostics in `.support` and `.choices` repeat on each view,
including masked ones. They never select a companion or proposal. Interpret the
reflection and opposite-side controls only in the two-sided view. For prefixes
the reflected training column would be on the hidden side, and an opposite-side
match in the visible range is impossible.

## Reading the tables

[Assignments](assignments.tsv) and [writing](writing.tsv) report percentages,
with differences in percentage points for rows of the form `a-b`. Each `n` is
the number of central spellings. The bounds accompany assignment or top-one
credit first, then relative comparisons or top-ten credit. `tied` is the
percentage with more than one best assignment. `changed` counts a change of
first proposal against the rule using the writer's own evidence. For `agree`
rows the same diagnostic appears in both credit columns.

The [protocol](protocol.md) defines the main comparisons. For the remaining rows
the following conventions apply.

- `all` includes every eligible draw. `both`, `left` and `hole` indicate which
  columns are visible. `no_repeat` excludes shared cues. `four` requires a
  private cue for every use. `disjoint` requires both. `adjacent1` and
  `adjacent2` exclude all literal cross-window overlap within one and two
  positions of W. `inner1` and `inner2` additionally require disjoint cues.
- `new7` and `new13` exclude any exact centered training copy of that width.
  `unrepeated` excludes flagged source paragraphs. `clear` intersects `new7`
  with `disjoint`. `strict` further excludes flagged repeats and close source
  pairs. `unique` takes the disjoint questions surviving greedy nonreuse of all
  six page IDs in the broad deck. `lower` and `capital` separate lowercase and
  remaining spellings in the disjoint group. `few`, `middle` and `many` split
  this group at 10,000 and 100,000 training occurrences of W.
- `case` and `words` count distinct shared neighbors before and after folding.
  `signed` counts the same folded Mass at the same offset. `adjacent` restricts
  this to ±1. `form` distinguishes alphabetic tokens, numeric tokens and
  individual marks. `bands` compares binary digit lengths of frequencies at each
  position. `cue` counts common eligible words before removal. `slots`,
  `frequency`, metadata checks and names ending in `_size` compare the smaller
  available count or value with the larger by division. `_count` uses raw
  intersections.
- `literal` and `same_offset` match W sites on all neighbors, the latter with
  exact offsets. `alone` uses the same side with shared cues retained. `rare`
  lowers the frequency limit to 100,000. `alphabetic` lifts the limit. `far`
  uses only positions 3 through 6 on either side. `two` requires two distinct
  cues from each use. `first` keeps the first W on a page and `fresh` rejects
  sites reproducing half the visible slots.
- `next_site` and `distant_site` are the two rotations. `other` and
  `other_exact` exclude all W centers. `middle` and `shifted` compare the two
  full windows in single-W paragraphs. A suffix `_w` on a paragraph or article
  requires W somewhere in that component.
- In the writing table `closest` compares each use with the other three
  separately. `true` and `wrong` are retrospective evaluations of lists produced
  for the actual and the two swapped partners. `letters` restricts to alphabetic
  hidden successors.

## Reader forms

`python3 -m ai.training.readings.audit prepare` regenerates the eight forms.
Each reader was a separate agent with a fresh context, instructed to read only
its own form, follow the [common prompt](audit.py) and write the 48 judgments.
Two independently permuted presentations of each question went to different
readers. [ratings.tsv](ratings.tsv) preserves form ID, local question number,
displayed choice and confidence. The `evaluate` command unshuffles these choices
so reproducing the audit requires no new judgments. No scoring rule reads the
ratings.
