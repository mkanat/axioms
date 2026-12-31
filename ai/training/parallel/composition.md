# Combining facts from different rows

Consider this prompt from the [first new panel](novel_a.tsv).

```text
Nina chose a brass buckle.
Oren chose a silver button.
The buckle goes on green silk.
The button goes on blue linen.
Nina's card reads brass buckle on green silk.
Oren's card reads
```

The first alignment changes `Nina` to `Oren`. Aligning the first two rows on
those names changes `brass buckle` to `silver button`. This gives a continuation
of **`silver button on green silk.`** The change inside that Collection from
`buckle` to `button` supplies another pair of origins. Align the next two rows
there. Change `green silk` to `blue linen`. The new continuation is
**`silver button on blue linen.`**

Insert `For Oren alone, replace the blue linen with green silk.` before the last
row. Both procedures still give exactly the same answers they gave before. One
now scores a success by missing the second relation. Neither followed the
correction.

## How the observations become a proposed continuation

[Similarity from Symbols](../../symbols.md) describes alignment by Mass,
Mobility and Collections, changing the origin, and looking inside an interval.
Our extra assumption is that two changes observed together can travel together
into another row. We use the
[original selection of a prior row](README.md#what-information-transfers) and
its proposed End throughout. An alignment never sees the desired output length.
A replacement can change the distance to End.

The [new procedures](compose.py) compare several ways of replacing parts of that
ending. Each equally preferred row votes. Score the entire continuation
including punctuation and End, dividing credit equally over tied answers.

- **columns** compares individual Masses at equal distances from Start in the
  old and new visible portions, up to the shorter length. Substitute each
  observed change wherever it recurs in the ending.
- **split** takes the changed intervals between matched Masses as in **reuse**.
  Whenever the two intervals have equal width, keep the individual column
  changes inside them as well.
- **links** starts from **split**. For a change X → Y, take every occurrence of
  X and Y in different records other than the row supplying the ending. Treat X
  and Y as paired origins. Compare the left sides to one another, then the right
  sides. Require at least one other shared Mass on a corresponding side. Prefer
  the most matches at equal distances from the origins, then the most matching
  Masses in order, then the smallest total difference in the two sides' lengths.
  Keep every pair for which neither occurrence has a better partner. Transfer
  changes from the aligned sides by **split**.
- **loose** accepts all such pairs with one or more matching Masses on a
  corresponding side, dispensing with the ranking.
- **twice** uses the changes inferred by **links** as origins for one more round
  in the same records. Earlier assignments of the same source span have
  priority. A conflicting assignment at the same depth leaves its source
  unchanged and supplies no further origins. When several source spans match at
  a position, the longest takes precedence.

No meaning for `chose`, `goes on` or `reads` is supplied. Which written symbols
correspond depends on their positions. The result is a proposal about this
prompt. That correspondence can be misleading even when the positions are very
regular.

## Independent prompts

Three other agents using the same model wrote 56 pairs. They were asked to write
novel endings whose words were all visible. Each pair has a plain case and an
exception with visible information changing the expected answer. The procedures
above were fixed before examining the prompts. The agents chose a single desired
wording for each continuation. Alternatives may also be reasonable.

All 112 expected endings have two or more alphabetic tokens. After dropping
other tokens and folding case, no ending occurs as a contiguous sequence in any
earlier row or the unfinished row. For another check, start with the words in
the unfinished row. How many other rows must we pool to cover the ending's
entire set of words? This ignores order and multiplicity. Even a connecting word
can require an extra row.

- [Panel A](novel_a.tsv) and [panel C](novel_c.tsv) require distinct records. Of
  these 72 trials, 38 need exactly two rows and the other 34 need three.
- [Panel B](novel_b.tsv) asks for transformations such as reordering names and
  exchanging colors. The visible prefix alone covers 16 endings. One additional
  row covers the other 24. Here exceptions often include demonstrations of an
  alternative construction. In A and C they often specify a correction in words.

| Exact continuation | A+C plain /36 | A+C exception /36 | B /40 |
| ------------------ | ------------: | ----------------: | ----: |
| copy or order      |             0 |                 0 |     0 |
| reuse              |             0 |                 0 |    29 |
| pair               |          13.5 |                 3 | 18.83 |
| whole              |          13.5 |                 3 | 22.83 |
| columns            |             0 |                 0 |    38 |
| split              |             0 |                 0 |    33 |
| loose              |          12.5 |                 1 |    27 |
| links              |          22.5 |                 3 |    24 |
| twice              |          24.5 |                 1 |    24 |

The zeroes for copying on these prompts follow from their design. The
interesting comparison is what happens when several facts must be used.
**links** gives 25 unique correct answers and one half-credit tie on 72 trials.
Running it on each earlier row in isolation never gives the required answer on
these 72, even among ties. Only **one of the 36 pairs** has both answers
uniquely right. On two pairs a second alignment fixes the plain case and spoils
the exception. The opening example is one of them.

Two controls added after inspection qualify the gain over **loose**. **oneway**,
keeping each X occurrence's best Y without requiring the converse, also earns
25.5/72. **shared** chooses mutually best partners by the number of shared
Masses counting repetitions, then the closest row width outside the origins. It
ignores order during this choice and still uses ordered intervals to transfer
changes. It earns 26.5/72. Selecting among witnesses helped. Neither signed
ranking of these witnesses nor a mutual preference requirement shows a clear
advantage here.

On B the simpler **columns** solves both halves of 19/20 pairs. Extra inferences
across the other records can interfere with changes already present in the
visible prefix. For example, the register entry `Toma Dax appears as` can yield
`Dax, Toma.` just by swapping two positions as witnessed in a prior row.

## A new name and old facts in the same answer

On the first 112 prompts, every word of the answer occurs somewhere in the
completed records. We tried seven ways of combining the best two ideas from
those tests. Two tied at 63.5/112. **direct** uses **columns** for the whole
output if even one changing input Mass occurs in the proposed ending. Otherwise
it uses **links**. **columns-guard** keeps column changes and accepts extra
links only for parts absent from the old visible portion. Would these still tie
if the unfinished row were the only source of a required word?

Two more agents independently wrote [panel D](novel_d.tsv) and
[panel E](novel_e.tsv) before we looked at either. We fixed the seven rules
before reading the panels. All 48 answers require at least one word unique to
the unfinished row as well as material from the prior records. On 38 of them, at
least two prior records are needed to supply all the words. Exact endings still
have to pass the same novelty check.

| Rule            | A–C, exploratory /112 | D /24 | E /24 |
| --------------- | --------------------: | ----: | ----: |
| columns         |                    38 |     0 |     0 |
| pair            |                 35.33 |    13 |  23.5 |
| links           |                  49.5 |    24 |  23.5 |
| direct          |                  63.5 |     0 |     0 |
| columns-guard   |                  63.5 |    16 |    14 |
| split-guard     |                  58.5 |    24 |  21.5 |
| columns-pin     |                    54 |    16 |  15.5 |
| split-pin       |                  54.5 |    24 |  23.5 |
| columns-confirm |                  62.5 |    24 |  23.5 |
| split-confirm   |                  58.5 |    24 |  23.5 |

The first part of each rule's name indicates which direct changes to use.
**guard** discards an extra substitution if any of its source Masses occurs in
the old visible portion. **pin** records unchanged aligned Masses as mapping to
themselves, then uses the direct changes as origins for another alignment,
protecting those prior assignments. **confirm** prefers the direct proposal if a
different row with a different ending yields that same complete proposal,
otherwise it uses **links**. For corroboration the two cuts must agree on
whether they match the final visible Mass.

Choosing one source for the entire answer failed on every mixed trial. An
existing method, **links**, already handled the combination. It tied **oneway**
and **shared** at 47.5/48. These are highly structured examples. The 24 trials
of D each include competing demonstrations. In the first pair the facts specify
a crop and a picking month for each row of trees. Both label and calendar
formats are shown for row K. Changing only the cue in the query about Nori in
row R produces either **`Nori: lemons in July.`** or
**`July: Nori picks lemons.`** The earlier records never mention Nori.

To check what drove this result, remove the row selected to supply the ending
and infer again. In 20/24 cases the unique output becomes the partner's answer.
Two give both answers among ties and two give neither. Removing the partner's
selected row instead preserves all 24 unique correct answers. A demonstrated
alternative can be selected by its visible cue. On A and C with prose
corrections, **links** returned identical answer sets on **29 of 36** pairs.

Panel E introduces competing uses of the same Mass. Its sole tie occurs when
`Oak at Oak` aligns with `Nell at Pine`. The same `Oak` cannot take both
substitutions under the rule. Another demonstration gives the right ending
`Nell, blue lamp.`, leaving two alternatives.

## Changing evidence while preserving the inventory

[The tests](test_align.py) assign three values to three keys in each of two
fields, using one- and two-word values. They try all 6 × 6 assignments and both
output orders. In each trial a label demonstrates the order on A, the query asks
about B, and C is a distractor. **links** transfers the two values correctly in
all 72 cases.

Now give a new name for each key and use those names only on the labels. One
round recovers the keys but repeats A's label in all 72 cases. Two rounds
recover B's label in all 72. Remove B's second field. All 72 answers now quietly
copy A's value for that field. This tests a known construction and a concrete
failure when the evidence runs out.

## Ordinary English

Use the
[same independent corpus trials](README.md#does-it-help-on-ordinary-prose) with
the first five tokens exposed. Of 19,982 test rows, 14,215 have two alphabetic
tokens immediately after that cut. In 2,002 the two words are visible but their
sequence is new under the check above. The program generates the whole
continuation first. We also score its first two tokens.

| Test     | New pair, both words visible | Of these, require two rows | Exact new pairs by links |
| -------- | ---------------------------: | -------------------------: | -----------------------: |
| Brown    |                          490 |                        196 |                        0 |
| Books    |                          507 |                        201 |                        0 |
| WikiText |                        1,005 |                        408 |                        1 |

Both **links** and **twice** earned 1/2,002 and 0/805 on the stricter subset.
The single hit came after `intramuros is the historic center`. The proposed
ending begins `of manila philippines is manila`. A comma aligned with `is` and
`the` with `manila`. Those two correct words give little evidence that the right
place was inferred. Of 18,362 unseen full endings with at least two alphabetic
words, only 154 used exclusively visible tokens. Of these, 99 needed at least
two earlier rows. Neither rule recovered any of the 154.

## Moving the cut reveals one clear transfer in ordinary text

Here is what happens in Lewis Carroll's _Alice's Adventures in Wonderland_ with
**four** tokens visible. The ends of three successive earlier records include
these fragments in order.

```text
… for the duchess .
… from the queen to play croquet . '
… from the queen .
```

The visible prefix is `an invitation for the`. Gapless **copy** returns
`duchess .`. The row starting with the same two words gives **order** and
**reuse** the ending `queen to play croquet . '`. To transform that row, the
prefix suggests changing `from` to `for`. The other two records give a second
change alongside it, `queen` to `duchess`. Both **pair** and **links** generate
the complete held-out ending **`duchess to play croquet . '`**.

We reran this prompt with every subset of its eight earlier records, always
preserving their order. Both procedures returned the unique correct answer in
exactly 32 of the 256 subsets. All three final records had to be present. The
other five could be kept or dropped independently. Here two records supply all
the answer words, but a third is needed to establish the correspondence.

We found this case in an exploratory scan after seeing the fixed-cut results. In
the same held-out rows of at least five tokens, try every cut through End where
an earlier record agrees on the last visible Mass and at least two other signed
positions. This depends on the visible prefix alone. Count each cut separately,
including overlapping prefixes of the same row.

| Test     |   Cuts | Unseen ending of ≥2 words | All tokens visible | Of these, need ≥2 records | Exact unseen by pair | Exact unseen by links |
| -------- | -----: | ------------------------: | -----------------: | ------------------------: | -------------------: | --------------------: |
| Brown    |  7,871 |                     5,548 |                158 |                        55 |                    0 |                     0 |
| Books    | 13,124 |                    10,907 |                176 |                        71 |                    9 |                  17.5 |
| WikiText | 20,763 |                    15,266 |                356 |                       138 |                    0 |                     0 |
| All      | 41,758 |                    31,721 |                690 |                       264 |                    9 |                  17.5 |

“Unseen” uses the alphabetic sequence check within the prompt. Visibility
requires every token, including punctuation. The last two columns include all
exact unseen endings, even those requiring only one record or the visible
prefix. The invitation is the **only** success for either rule on the 264 cuts
requiring multiple records. None of the 1,052 new, visible pairs of next words
requiring separate records were recovered. The words `duchess` and `to` already
occur separately in one earlier row.

The 17.5 credit for **links** comes from just four rows in one book. Besides the
invitation and half a credit for a tie, eight cuts each come from two successive
reversals in dialogue. **reuse** can already turn `i like what i get` into
`get what i like` at the corresponding point in the next clause. **split** also
handles `i breathe when i sleep` → `sleep when i breathe`. The second alignment
changes two adjacent positions together. Looking inside the pair is what lets
the program reuse those parts in a different order. These isolated cases show
what the alignment can construct when parallelism is explicit. They give little
support to using it for arbitrary prose.

## Reproduce

The first four commands work without corpus files.
[Prepare the corpora](../corpus/README.md) for the last commands. Omit
`--examples` for summaries only.

```bash
python3 -m ai.training.parallel.run --prompt "Nina chose a brass buckle.|Oren chose a silver button.|The buckle goes on green silk.|The button goes on blue linen.|Nina's card reads brass buckle on green silk.|Oren's card reads"
python3 -m ai.training.parallel.test_align
python3 -m ai.training.parallel.probe --examples
python3 -m ai.training.parallel.probe --mixed --examples
for corpus in brown books wiki; do
    python3 -m ai.training.parallel.probe --corpus "$corpus" --split test --examples
    python3 -m ai.training.parallel.probe --corpus "$corpus" --split test --scan --examples
done
```
