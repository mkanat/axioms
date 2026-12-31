# Finish the name, or stop here?

Two prose prefixes end in `by Anton`. Cover everything to the right.

| Visible prefix                                                                               | Most frequent choice | With left context | Reference |
| -------------------------------------------------------------------------------------------- | -------------------- | ----------------- | --------- |
| [Am Grabe , WAB 2 , is an elegy composed by Anton](https://en.wikipedia.org/?curid=44507417) | Stop                 | Bruckner          | Bruckner  |
| [" The Requiem " is an 1886 short story by Anton](https://en.wikipedia.org/?curid=53908069)  | Stop                 | Chekhov           | Chekhov   |

The same sample of training text offered 262 stops, 84 instances of `Chekhov`
and 58 of `Bruckner`. Several Bruckner introductions put
`, is a song composed by` immediately before `Anton`. Four positions agree with
the first prompt, and `WAB` occurs earlier. Several Chekhov introductions agree
with the second in all six positions. The writer gets **no endings, titles,
article IDs or later punctuation**.

Across 60,077 held-out introductions, left context nearly doubled exact recovery
of longer names, from **5,037 to 10,061 out of 25,075**. It cost 1,166 correct
immediate stops. These are exact title matches, a noisy proxy for names in
prose. In a separate check, two readers endorsed only 49 of 85 one-word
references.

- [Continuing beyond the inferred name](continuing.md) tests the actual next one
  to six Masses. When the proposed name and the first continuation agreed, using
  the name as a new origin in other articles raised exact six-position
  continuations from 4,182 to 4,448 out of 51,124. Much of the gain came from
  repeated local forms.
- [Exchanging names in the same position](transfer.md) produced 18 exact
  six-token additions absent from all training text. These were only 18 of 8,208
  new proposals. This operation lost many more familiar answers.
- [Supplying initials](letters.md) tests a different question with an extra
  clue. Joining overlapping Collections spelled 62 of 3,693 test titles absent
  from training. Only 18 successes lacked all the words together in one training
  introduction.

The [factual name](../names/README.md) and [phrasing](../phrasing/README.md)
studies ask which name to begin, with evidence from particular subjects and a
title inventory. This experiment supplies the first word in real prose and makes
the ending compete with a stop. The [boundary study](../boundaries/README.md)
can see the text following the name. Here such evidence is available only in
training.

## What can the three properties do here?

The visible **Mass** supplies the initial alignment. The different continuations
observed there are evidence of **Mobility**. Earlier prose can separate some
uses of the very same Mass. Deciding between the two Antons is a limited check
on **Meaning**. A repeated formula about songs or stories can also account for
that result. The experiment does not establish that the writer learned who
either man was.

The useful recursive step is to treat the proposed name as one Collection. It
can locate an additional set of observations, even after excluding the articles
used to propose it. With the same number of supporting articles, the whole name
gave 3,902 correct next Masses against 3,124 from its first word on 6,580
eligible cases. Exchanging that name for others occupying the same position made
new continuations possible, with many more mistakes.

## What counts as a test case?

Use the [Structured Wikipedia introduction split](../corpus/README.md). The
training observations are 596,602,881 tokens in 7,024,915 articles, including
punctuation. The entire introduction acts as one of the paper's sentences.
Development and test have 71,624 and 71,432 other page IDs.

[Make reference labels](prompts.py) from training and same-split page titles.
Keep one to six alphabetic words with capitalized endpoints and a first word of
at least three letters. There are 3,738,478 eligible training spellings and
38,101 extra test spellings. In test prose scan from left to right, taking the
longest exact, case-sensitive, non-overlapping match with no immediately
following capitalized alphabetic token. Skip the article's own title. Require at
least six earlier tokens, a preceding lower-case word, and a first word never
seen earlier in that introduction after folding case. Select one of the 215,195
eligible matches per article by the smallest SHA-256 of `pageID/position`.
Positions start at zero. This yields **60,077** prompts with 17,572 different
folded first words and 28,049 different folded answers.

The labeler sees complete text. The writer receives the introduction through the
selected first word, here called the **head**. The writer has to supply any
additional words and decide when the name ends. Compare the folded tokens of its
entire answer, including its endpoint. Score one-word and longer references
separately. A one-word answer gets no credit for spelling a continuation. The
label construction favors particular shapes and includes ordinary words and
adjectives such as `American`. It establishes neither a unique intended Meaning
nor a general proper-name detector.

## Build the possible Collections

We used alignment by Mass, signed columns, intervals between Masses and a change
of origin from [Similarity from Symbols](../../symbols.md). All limits and tie
rules below are choices for this test.

1. [Keep case evidence](forms.py) at the original positions in the
   [folded index](../completion/index.py). A capital here is an alphabetic token
   beginning with an uppercase letter. Count the other alphabetic tokens as
   lower-case.
2. [Learn interior words](gaps.py) from training openings. Take the four right
   markers from the [boundary experiment](../boundaries/README.md), `is`, `was`,
   `,` and `may`. These maximize the difference between distinct left and right
   neighbors near Start on every sixteenth row from row zero. On every sixteenth
   row from row eight, look for Start, a capital, one to four lower-case words,
   a capital and a marker, with no marker inside. Keep the 16 most frequent
   intervening Collections. The first three are `or` (1,388), `of` (1,240) and
   `de` (759). The first is a warning that alternatives and names share
   positions.
3. [Align on the head](run.py) at zero. Sample up to 2,048 folded occurrences
   evenly across the index order given by offsets −1 then −2. This is a
   systematic sample, before checking capitalization. Take the earliest sampled
   capitalized use in each training introduction. For each, propose the
   continuous run of capitals, optionally crossing learned intervals to more
   capitals. Stop at six total words, a non-permitted gap, punctuation or the
   end of the introduction. A head alone proposes an immediate stop.
4. **Joint** counts agreements at the exact signed positions −1 through −6
   between one training use and the prefix. Add one for each of the four least
   frequent distinct known alphabetic Masses in the preceding prompt that occurs
   among the 40 preceding training positions. An occurrence can support both
   comparisons. This is evidence of a similar use. It gives no definition of
   either person called Anton.
5. Look for the highest positive agreement count reached or exceeded by at least
   two rows proposing the **same whole ending**. Prefer more such rows, then
   more rows overall for that ending, then earliest qualifying observation. With
   no such agreement take the most common whole ending, breaking ties by first
   observation. Without witnesses stop immediately.

## Which evidence makes a difference?

The first numeric column scores the 35,002 singleton references. All other
columns score the same 25,075 longer references. **Continue** means the writer
supplied anything. **First** requires the first added word to match. **Exact**
requires every word and the correct endpoint.

| Rule                                                |       Stop |   Continue |      First |      Exact |
| --------------------------------------------------- | ---------: | ---------: | ---------: | ---------: |
| Always stop                                         |     35,002 |          0 |          0 |          0 |
| One word from the most common nonempty first step   |      1,597 |     25,057 |     10,809 |      6,851 |
| Most common whole ending                            |     34,086 |      9,607 |      5,899 |      5,037 |
| Match consecutive positions back from −1            |     32,863 |     17,634 |     11,684 |      9,603 |
| Match all six signed positions independently        |     32,905 |     17,097 |     11,380 |      9,437 |
| Rotate the six prompt positions by one              |     33,051 |     12,053 |      6,435 |      5,210 |
| Count distinct matches anywhere among the six       |     33,101 |     16,419 |     11,148 |      9,436 |
| Earlier words only                                  |     33,576 |     13,961 |     10,057 |      8,795 |
| Earlier words plus unordered six                    |     33,071 |     16,739 |     11,667 |      9,948 |
| Joint, excluding earlier cues inside the six        |     32,912 |     17,298 |     11,782 |      9,839 |
| **Joint**                                           | **32,920** | **17,422** | **11,993** | **10,061** |
| Joint allowing a single witness                     |     30,969 |     20,354 |     13,179 |     10,498 |
| Joint, consecutive capitals only                    |     33,740 |     16,230 |     11,079 |      9,818 |
| Joint, require repeated continuation across gaps    |     33,372 |     16,901 |     11,732 |     10,126 |
| Repeated gaps, then vote one column at a time       |     32,887 |     17,651 |     12,226 |     10,103 |
| Also decide stop versus continue before each column |     31,256 |     21,881 |     12,849 |     10,589 |

For the repeated-gap rule, among rows with the same uninterrupted initial run of
capitals, at least two and more than half must take some longer interval for us
to allow those continuations. Column votes retain the original agreement counts,
then keep only rows matching what has already been written. Stop can compete
with each word separately or against _all_ continuations together. Pooling them
earns 486 more complete longer answers at a cost of 1,631 singleton stops. **The
best rule depends on which mistakes matter.** Consecutive capitals with joint
support gave the highest combined total here, 43,558 out of 60,077. It missed
every reference with a lower-case insertion.

The rotated control moves the closest word to −6. Its loss establishes that
putting words in the wrong positions is harmful under that rule. Removing order
altogether did about as well as signed agreement alone. Combining earlier words
with the unordered six even beat joint by 38 on combined total. A claim that
exact offsets are essential would go too far.

For joint, 388 longer answers gave a correct nonempty beginning and stopped
early. Another 768 gave the whole spelling and continued too far. Of the 11,993
correct first words, that leaves 776 cases with a later wrong word. Relative to
the modal rule, 5,397 longer cases were gained and 373 lost. Allowing one vote
can follow rare evidence but produces many more extensions of singletons.

## Length, ambiguity and repetition

| Words |  Cases | Distinct names | Most common vote | Joint | Joint with capitals only |
| ----- | -----: | -------------: | ---------------: | ----: | -----------------------: |
| 2     | 16,791 |         11,263 |            4,016 | 7,461 |                    8,065 |
| 3     |  5,473 |          3,580 |              689 | 1,745 |                    1,528 |
| 4     |  1,699 |          1,297 |               70 |   404 |                      199 |
| 5     |    895 |            456 |              256 |   412 |                       24 |
| 6     |    217 |            187 |                6 |    39 |                        2 |

Of 3,337 references with lower-case insertions, joint got 969. On the 21,738
others it lost 726 relative to taking only consecutive capitals. One five-word
title, `National Register of Historic Places`, accounts for 224 of the 412
five-word successes. Giving each distinct longer name equal weight lowers joint
accuracy from 40.12% to 30.00% and modal accuracy from 20.09% to 12.31%.

For a harder comparison, group longer references ending their prompts in the
**same two folded words**, retaining groups with at least two different answers.
On 11,917 prompts in 1,561 groups, joint got 4,255 exact. Pair each prediction
with every label in its group, retaining the label frequencies. The expected
number right under exchange of the earlier prose is **2,887.09**. The modal rule
gives 2,078 under either pairing. A separate 1,190 groups include both one-word
and longer answers. Give the two actions equal weight per group, then average
groups equally. Joint got 60.04% correct stop or continue decisions, against 50%
from always taking one action in each group.

Only 123 complete prefixes plus longer answers occurred verbatim after folding
in training (66 joint hits). For 11,584 cases even the three words before the
name plus the name were absent. Joint got 2,528, against 1,357 modal. Yet
**24,976 of 25,075 longer names themselves occurred in training**. Only 21,731
were proposed by the sampled rows. This task primarily tests choosing between
witnessed uses. Of 384 longer answers whose spelling was absent from the
_training title inventory_, joint got 182, modal 181. Title absence need not
imply absence in the text.

With 512 occurrences per head instead of 2,048, only 19,087 longer answers were
proposed. Joint got 8,703 longer answers and 33,070 immediate stops. The larger
cap improved the first measure and slightly reduced the second. For example,
[one Stanford prefix](https://en.wikipedia.org/?curid=10606344) lost the correct
`University` and stopped immediately. The samples at different limits need not
be nested.

## Check against independent readings

[Two AI readers](readers.py) each saw the head with up to 12 tokens on each
side, without the title or prediction. They marked the full name length
including internal punctuation and lower-case words, seven for longer names and
zero if no proper name began there. Ordinary words and nationality adjectives
could be zero. They used the same underlying model. Their judgments can share
errors and are no substitute for human annotation.

On 160 pages selected by hash of the ID, the [readers](ratings.tsv) agreed 159
times. Both confirmed 49/85 one-word and 70/75 longer references. They agreed
that 27 were not name starts and 13 had a different length. On the endorsed
subset joint stopped correctly 48/49 times and completed 30/70 longer names
against 9/70 modal.

We then drew [matched pairs](pairs.py) excluding these pages. Each pair shares
the final two prompt words but requires different answers. Use each head once,
selecting groups and pages by hash before judging predictions. Two new readers
per half saw the windows mixed, without pair identities.
[Their marks](matched.tsv) agreed on 318 of 320. Accept a pair only if both
readers confirmed the full width on both sides.

| Pair type                    | Pairs sampled | Accepted | Joint correct on accepted prompts | After swapping the two labels | Both right |
| ---------------------------- | ------------: | -------: | --------------------------------: | ----------------------------: | ---------: |
| One stop and one longer name |            80 |       40 |                             46/80 |                         29/80 |       7/40 |
| Two different longer names   |            80 |       72 |                            41/144 |                        13/144 |       5/72 |

The Anton examples above are a successful pair. Another gives
[Henderson](https://en.wikipedia.org/?curid=3446325) after `studio complex in`
and [Henderson County](https://en.wikipedia.org/?curid=47587452) after
`an unincorporated community in`. Joint chose different answers correctly in
both examples, yet repeated the same answer on 28/40 and 29/72 accepted pairs.
Context helps select a use while leaving many ambiguities unresolved.

## Reproduce

Use Python 3.12 or later from the repository root. Prepare the
[Structured data](../corpus/README.md) and, if absent, build its index with
`python3 -m ai.training.completion.build_large structured`. The following steps
use only the standard library. Experiment outputs occupy about 0.8 GiB under
`tmp/symbols/name_endings/`.

```sh
python3 -m unittest ai.training.name_endings.test_endings
python3 -m ai.training.name_endings.forms
python3 -m ai.training.name_endings.gaps
python3 -m ai.training.name_endings.explain --prompt \
  'Am Grabe , WAB 2 , is an elegy composed by Anton' \
  '" The Requiem " is an 1886 short story by Anton'
for split in dev test
do
  python3 -m ai.training.name_endings.prompts "$split"
  for cap in 512 2048
  do
    python3 -m ai.training.name_endings.run --split "$split" --limit "$cap"
    python3 -m ai.training.name_endings.report "$split" --limit "$cap" --audit
  done
  python3 -m ai.training.name_endings.lengths "$split"
done
python3 -m ai.training.name_endings.readers --prepare
python3 -m ai.training.name_endings.readers --limit 2048
python3 -m ai.training.name_endings.pairs --prepare
python3 -m ai.training.name_endings.pairs
```

`run --prompt` with one or more quoted strings shows all decisions for a prefix.
Add `--limit 2048` for the main comparison. `explain` shows the strongest
supporting rows for joint. [Report](report.py) keeps counts, labels and
availability checks separate from prediction. [Lengths](lengths.py) also weights
each name equally. The reader commands regenerate the hidden-ID windows and
score the saved marks.

The main rules, counts and sample limits were explored on development. The
original joint rule there gave 10,256/25,179 longer answers and 32,854/35,163
immediate stops with the larger sample. We added the repeated-gap and column
variants after exploring the first development comparisons. The rules were fixed
before scoring test. The matched reading, length breakdown and experiments
continuing the prose are follow-ups. After running all four experiments, verify
the [checksums](predictions.sha256) with
`sha256sum -c ai/training/name_endings/predictions.sha256`. This manifest covers
the test questions, keys and proposals, including later follow-ups.

Excerpts from [Structured Wikipedia](../corpus/README.md), Wikipedia
contributors, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Spacing and capitalization can differ from the source.
