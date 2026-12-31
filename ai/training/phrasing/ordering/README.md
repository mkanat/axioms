# Learning which answer goes on which side

> Bill English was preceded as New Zealand prime minister by **John Key**
>
> Bill English was succeeded as New Zealand prime minister by **Jacinda Ardern**

The two prefixes end in the same six words. The earlier rule returned **William
English** both times. The new rule found three introductions in the training
text, each with its own heading. These are the exact positions that made the two
answers possible.

| Request   | In Bill English | In the proposed answer | Heading        |
| --------- | --------------- | ---------------------- | -------------- |
| preceded  | from **2016**   | to **2016**            | John Key       |
| succeeded | to **2017**     | from **2017**          | Jacinda Ardern |

How did the program learn that `preceded` goes with one order and `succeeded`
with the other? It looked at hundreds of other pairs of introductions. The same
method found the right direction for `predecessor` and `successor` in two longer
questions about Bill English. These are prefixes 12–15 in the
[trace](trace.tsv), counting from zero.

A year can match on both sides. Chris Hipkins has
`from January to November 2023`. The method paired **2023** with `to 2023` in
Jacinda Ardern's introduction. It also found the same **2023** within five
positions of `from` in her introduction. It proposed her in both directions. The
[second answer](answers.tsv) should have been Christopher Luxon.

## What gives the question a direction?

For each prompt we infer a visible span and a distinctive Mass near it.
[The plan](plan.md) gives the exact guesses about omitted names and other
positions. We never give the reader the roles of the words in the question. For
example, one observed title leads us to another title nearby in the text. We can
then open _both_ introductions. We compare positions in their first 40 Masses
and keep the most asymmetric change of left neighbor. Repeating the same shared
Mass cannot add votes for that change.

Here is what this produced during development, before excluding the particular
subject article for each prediction. The numbers count different shared Masses
in each orientation. They do not count correct answers.

| Observed origin | Article pairs | First neighbor | Second neighbor | Forward | Reverse |
| --------------- | ------------: | -------------- | --------------- | ------: | ------: |
| preceded        |           307 | from           | to              |       6 |       1 |
| predecessor     |         6,863 | from           | to              |      57 |       9 |
| succeeded       |         4,189 | to             | from            |     132 |       8 |
| successor       |        12,435 | to             | from            |      89 |      21 |

One of the six distinct Masses supporting the first row was `1974`. It followed
`from` for João Havelange and `to` for Stanley Rous. The change then applies to
different strings, such as `2016` in the opening example. The repeated Mass and
its two left neighbors are all discovered from positions. The code never
converts a string to a year, compares which event is earlier, looks up a
sequence of officeholders, or reads the other three prompts for the subject. It
does use headings, differences in capitalization, and hand-chosen rules for
finding and aligning positions. We recognized the usefulness of shared endpoints
while reading development examples. We then designed and varied the search to
exploit this kind of overlap.

## Testing 30 other people

We used the 120 political prompts from the [phrasing study](../README.md) for
development. Another agent chose a [fresh panel](prompts.tsv) covering six
countries and supplied references separately. We fixed the code and plan, then
saved and hashed all predictions and candidate rankings for both snapshots
before opening the answers. Neither the subjects nor the prompts appeared in the
previous two panels. Eight of the 50 different answers had appeared as answers
in the phrasing study. The question forms were known.

The primary result on Structured is **11 of 30 people correct on all four
prefixes**. The earlier rule got none. The two phrasings of each request agreed
on the correct answer 35 of 60 times. Changing the requested role produced two
correct answers on 23 of the 60 comparisons. The four prompts about each person
share evidence. Twenty-two of these 30 people also occur as answers to questions
about others. The 60 requests cover 45 distinct unordered pairs of people, with
15 tested in both directions.

| Structured, 2026                       | Exact /120 | Opposite answer | Blank | All four /30 |
| -------------------------------------- | ---------: | --------------: | ----: | -----------: |
| Earlier joint rule                     |         22 |              23 |     0 |            0 |
| Learned order                          |     **72** |               4 |    16 |       **11** |
| Reverse that order                     |          4 |              72 |    16 |            0 |
| Allow either order                     |         43 |              43 |    16 |            0 |
| Require the same neighbor              |         25 |              25 |    16 |            0 |
| Allow all placements                   |         37 |              37 |    16 |            0 |
| Drop preference for nearby names       |         56 |               2 |    16 |            9 |
| Require immediate neighbors            |         58 |               2 |    18 |            8 |
| Restrict to the earlier shortlist      |         62 |               8 |    27 |            7 |
| Rotate one side of the discovery pairs |          3 |               3 |    69 |            0 |

All 120 references were available as eligible headings. The search retrieved the
right name 94 times. For the **86** prompts where both answers were among the
candidates, the right name ranked higher **82 times**. Allowing either order
gave 41 right, 41 wrong and four ties. This diagnostic excludes all the cases
where a name could not be retrieved. The unrestricted score keeps those cases
and counts exact spellings. At starts 48 and 49, `Nixon` tied `Richard Nixon`.
These were the only two ties in the primary run. Taking the alphabetically first
name cost both hits and a complete subject.

No complete prefix followed by its reference or by the ordered prediction
occurred in training after tokenization and case folding. Every subject and
correct answer did occur together somewhere, counting the exact spellings. In 39
of 72 successes the selected subject introduction contained the answer. All 72
used decimal strings as the shared Mass, with 56 immediately adjacent on both
sides. This gives evidence for reusing positions in a particularly regular
writing convention. It leaves open how to recognize the same relationship
without a repeated string.

Twelve of the 16 blanks concern three people written with middle initials. The
reader chose a house, a historic site and a school when trying to find their
introductions. For the other four blanks it found Morarji Desai but his
introduction used `between 1977 and 1979`. The method has no rule for equating
that with `from 1977 to 1979`.

Two requests about John Key show a different failure. The reader took
`New Zealand` as the visible subject and `prime` as the origin. It returned
`Støre Cabinet` twice. With the longer phrasings it found John Key and both
correct answers. These are the only two prefixes where it chose an origin
outside the four in the table.

## A different snapshot changed the inferred order

The same frozen rule on the overlapping 2023 Wikipedia snapshot got **40 of
120** and **no complete subjects**. Its earlier joint rule got 4 of 120. Only
108 references had eligible headings. More importantly, the new rule got just
**one** of the 30 `predecessor` prompts right. In 2023 the change from `the` to
`a` had a margin of 17 distinct Masses (30 against 13). The change from `from`
to `to` had a margin of 8 (13 against 5). The winning neighbors had changed.

After opening the key we exchanged only the two learned neighbor spellings
between the snapshots, keeping the receiving source's own title search,
introductions and ranking. This is a diagnostic. The diagonal gives the original
frozen runs.

| Articles used |      2023 neighbors |       2026 neighbors |
| ------------- | ------------------: | -------------------: |
| 2023          | 40 hits, 0 complete |  54 hits, 8 complete |
| 2026          | 55 hits, 0 complete | 72 hits, 11 complete |

On the 2023 articles, using the 2026 neighbors raised the `predecessor` count
from 1 to 15. On the 2026 articles the reverse transfer cut it from 18 to 1. One
recurring choice can spoil almost a whole phrasing, even with all the same
article evidence available.

## How much evidence and time does this take?

One new origin needs one indexed list of occurrences and two opening reads per
distinct pair. On one local run with the indexes already built, loading took 11
seconds. The four lists above held 10,126, 14,249, 38,558 and 22,746 occurrences
in table order. Finding their pairs and counting the placements took about 43,
165, 166 and 312 milliseconds respectively. The 16 prompts that excluded a
subject article needed a recount from the stored pairs, taking another 151
milliseconds at the median.

A fresh search scans one position list for each distinctive Mass found within
five places after the learned neighbors, plus a lookup for co-mentions of the
subject. The 33 fresh searches took a median of 0.72 seconds. The shortest took
under a millisecond and the longest took 1.71 seconds. The median was five Mass
lists, about 577,000 positions and 1,504 candidate rows. The last candidate set
could be reused 87 times, with a median of 0.59 milliseconds to rank it again.
Selecting the subject and earlier shortlist took another 14 milliseconds at the
median. These timings omit the competing rules. The [benchmark](bench.py)
checked the ordered answers against all 120 frozen choices.

We also split the sorted article pairs into alternating halves after scoring.
Both halves gave the same winning neighbors for `succeeded` and `successor`.
Only one half recovered the full result for `preceded` and `predecessor`. A
consistent answer across the two phrasings in a single snapshot can conceal
sensitivity to the discovery sample.

### Could the test names have taught us the direction?

In another check after scoring we removed discovery pairs when either
introduction or heading contained a full spelling from the test subjects or
their answers. With 58 spellings this removed 239 of 23,910 pairs in Structured,
counting pairs separately for each origin. Including the earlier political panel
gave 113 spellings and removed 579 pairs. Neither exclusion changed any winning
direction or answer. For example the larger exclusion reduced the forward and
reverse support for `predecessor` to 55 and 8 respectively. In 2023 the
exclusions removed 39 and 96 of 10,253 pairs. That source also kept its own
directions and answers. The [check](exclude.py) still lets the program use these
names and introductions to find answers. It can miss aliases or shorter
spellings.

## Reproduction

Use the two English Wikipedia training sets and the interior capitalization
counts from the [subject experiment](../../subjects/README.md). Run from the
repository root.

```bash
python3 -m unittest ai.training.phrasing.ordering.test_run
python3 -m unittest ai.training.phrasing.ordering.test_exclude
python3 -m ai.training.phrasing.ordering.run --panel dev
python3 -m ai.training.phrasing.ordering.score --panel dev
python3 -m ai.training.phrasing.ordering.run
python3 -m ai.training.phrasing.ordering.run --source encyclopedia
python3 -m ai.training.phrasing.ordering.score
python3 -m ai.training.phrasing.ordering.score --source encyclopedia
python3 -m ai.training.phrasing.ordering.trace
python3 -m ai.training.phrasing.ordering.audit
python3 -m ai.training.phrasing.ordering.exclude
python3 -m ai.training.phrasing.ordering.exclude --source encyclopedia
sha256sum -c ai/training/phrasing/ordering/frozen.sha256
python3 -m ai.training.phrasing.ordering.audit --alternatives structured
python3 -m ai.training.phrasing.ordering.audit --alternatives encyclopedia
python3 -m ai.training.phrasing.ordering.transfer encyclopedia
python3 -m ai.training.phrasing.ordering.transfer structured
python3 -m ai.training.phrasing.ordering.bench
```

The two prediction commands read [one prefix per line](prompts.tsv). The
[answer key](answers.tsv) contains the two references and links to the sources
used by the panel author. Scoring uses that key after predictions are saved. The
[digests](frozen.sha256) cover the plan, prediction and scoring code, the inputs
and both snapshots' generated output files. The separate trace and co-mention
checks read those outputs and do not choose answers.

The [compact Structured trace](trace.tsv) records the zero-based prefix and
article rows, Wikipedia page IDs and proposed names. For a nonempty ordered
answer, `left` and `right` are the zero-based positions of the two learned
neighbors in their respective introductions. Add `offset` and `gap` respectively
to find the shared Mass `word`. The export checks both readings against the
training text.

The plan was rewrapped by the repository formatter after testing. We checked the
whitespace-separated words against the original, whose SHA-256 is
`808418302322dd58256d24bfec8cdb92bc9aef00862b3d2d29bb717eff0673c4`. The manifest
uses the formatted plan's digest. The prediction code and prediction files kept
their original digests.
