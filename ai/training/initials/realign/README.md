# When the initials are right but the words are wrong

**Use other articles to find the contributing words. Check the inferred
boundaries independently.** This helped read names, yet it barely improved the
original initials writer. A larger benefit came from
[reversing the order of an observed name](transfer/README.md) when the visible
opening lacked a literal precedent.

Consider `Office of Scientific Research and Development ( OSRD )`. Both readings
produce exactly the same spelling.

| Reading                       | O      | S          | R        | D           | Contributing positions |
| ----------------------------- | ------ | ---------- | -------- | ----------- | ---------------------- |
| Nearest when reading backward | of     | Scientific | Research | Development | `11101`                |
| Including the first word      | Office | Scientific | Research | Development | `101101`               |

The first reading puts **of** inside the name as a contributor. The second skips
it. This changes both the boundary and what another writer might learn about
that word. For [NASA](https://en.wikipedia.org/?curid=18151475), the same
problem occurs **inside** an agreed boundary. Both `Aeronautics` and `and` could
supply the first A.

[Similarity from Symbols](../../../symbols.md) suggests changing the origin,
comparing Collections and revisiting their alignments. This study asks three
different questions.

- Do the letters of the visible **Mass** identify which words supplied them?
- Does an independently bounded name support the proposed common **Meaning**?
- Which observations of **Mobility** help write a continuation when the initials
  themselves are still unseen?

## Finding and checking the words

We used the [full English Wikipedia articles](../../corpus/articles/README.md)
from 1 November 2023 and the [original initials experiment](../README.md). Its
test articles had already been used. We [specified the new comparisons](plan.md)
after development and before computing the new test decisions. The choices of
signs, widths and vote order are our own implementations of the paper's
suggestions. Examples use the corpus tokenization and identify the pages of the
English Wikipedia contributors.

In each paragraph, look for `( S )` with one token of two through seven ASCII
capitals. Read **every** set of initials spelling `S` in order within the
preceding ten positions and require the immediate neighbor to contribute the
last letter. A 1 marks a contributing position, a 0 an intervening one. Start
with the first contribution.

| Articles    |   Openings | Form `( S )` | Any reading | Several readings | Several starts |
| ----------- | ---------: | -----------: | ----------: | ---------------: | -------------: |
| Train       | 40,287,470 |    2,501,406 |   1,481,975 |          344,107 |        317,629 |
| Development |    400,530 |       27,113 |      14,839 |            3,462 |          3,153 |
| Test        |    406,365 |       25,699 |      15,398 |            3,659 |          3,377 |

**Single** counts the 1,137,868 training cases with just one reading. At each of
the last eight positions record an uppercase or lowercase initial, another
token, or paragraph padding. If an interior word was omitted at least ten times
and more often than it contributed, replace its case sign with a single omission
sign. In the longest matching suffix of these signs where a permitted bit string
appeared, use the most frequent permitted string. Ties go to the first available
reading in backward order. No candidate is allowed to change a letter.

**Near** always reads from the last word backward, taking the nearest possible
word each time. **Of** avoids contributing the literal word `of`, **keep**
avoids contributing any of the marked words, and **caps** takes as many
uppercase beginnings as possible. These direct controls also break ties by near.
**Case** uses the single table without the omission sign.

| Check on test                                | Cases |  Near |    Of |  Keep |  Caps |  Case | Single |
| -------------------------------------------- | ----: | ----: | ----: | ----: | ----: | ----: | -----: |
| Start from a unique `S ( L )` elsewhere      | 1,231 | 1,196 | 1,219 | 1,222 | 1,183 | 1,227 |  1,226 |
| Start from a unique whole title              | 1,710 | 1,632 | 1,686 | 1,650 | 1,659 | 1,655 |  1,658 |
| Readers' agreed expression start             | 2,411 | 2,248 | 2,279 | 2,297 | 2,238 | 2,306 |  2,304 |
| Readers' first contributor                   | 2,375 | 2,303 | 2,339 | 2,356 | 2,295 | 2,366 |  2,362 |
| Readers' entire contributing set             | 2,375 | 2,169 | 2,224 | 2,340 | 2,279 | 2,349 |  2,349 |
| Entire set when only internal positions vary |   173 |    60 |    76 |   159 |   163 |   160 |    162 |

The [independent text checks](witnesses/README.md) found 30 gains over nearest
and no losses on names bounded by parentheses in separate articles. These
represented 17 distinct folded name and spelling pairs. Of the 30, 22 involved O
with `of` as a candidate. Only three of the 1,231 lacked an earlier forward
occurrence in training. In a separate check, excluding the witness articles and
this abbreviation as a training label recovered 953 of 959 starts, against 934
for near and 949 for of. The abbreviation can still appear in the surrounding
text of other examples.

For the title check we used whole training and test titles only at scoring. The
1,710 labels include 39 matches to the query article's own title. A title can
match a different expression by chance. On titles, of did particularly well on
107 cases beginning in O, getting 106 against 68 for single. On the first case
per folded title and abbreviation the ordering changed, with 1,218 for single,
1,213 for of and 1,196 for near out of 1,233. The title and reverse checks
overlap. They agreed on 784 of 785 shared cases.

A [breakdown after scoring](results/details.txt) showed that 38 of the 39 title
losses to of started with `Order`. In unique training alignments `Order` was
omitted 11,044 times and retained 167 times **inside** the interval. Both
`Order` and `of` therefore received the same mark, even when deciding where a
name starts. This check also supplies the Case and pass 7 Reverse scores.

In a later [check of preserving case on marked words](signs/README.md), one
recurring expression accounted for the direction of the overall change. For OBE,
a reading starting at `officer` can be plausible even when a separate article's
mark starts at `Order`. Matching another article tests a useful boundary, with
limits on what it can tell us about Meaning.

### What the readers could tell

We asked two fresh AI reader sessions per item, in 58 packets, for the name
start and the exact sequence of contributing words. [They saw](readers.md) up to
ten numbered words, the parenthesized spelling and up to four following tokens.
They saw no candidate readings, titles or answers. We took one occurrence per
distinct abbreviation by hash before judging. The [4,868 judgments](ratings.tsv)
were used only to check outputs. These sessions share a model and may share
prior knowledge and errors.

Of the 2,434 items, 2,375 had definite letter positions from both sessions. All
such pairs agreed. Both readers rejected 24 links, both were uncertain on 22,
they used different flags on one, and only one gave a definite answer on 12. The
name question had 2,411 definite agreements, 14 different definite answers and
nine other cases. The scores keep the seven agreed letter readings lacking the
required final word and 74 agreed name starts outside the admissible starts as
misses.

On 61 of 2,360 items with both answers definite and agreed, the full name start
differed from the first contributing word. In 60 the name started earlier. For
example, both readers included `GNU` in
[GNU General Public License](https://en.wikipedia.org/?curid=5637457) and chose
`General` for G. An author's marked boundary therefore leaves a separate
question about the letters.

On entire contributing sets, single gained 185 over near and lost five. Against
keep it gained 17 and lost eight. Case alone tied it, and reversing the earlier
signs reduced the score to 1,838. Restricting single to the opposite half of a
split **by abbreviation** gave 2,352. Among 42 abbreviations never observed even
after folding case, single, keep and caps all recovered 42 and near
recovered 34. A [later diagnostic](diagnostics.md) avoiding only lowercase
marked words got 2,353. The evidence favors looking beyond the nearest letter.
It gives little reason to prefer a complex reader over these simpler uses of
case and observed omission.

## What happens on another pass?

**Cross** assigns ambiguous training rows from unique observations in the other
half of the articles. Each assigned reading then votes once in the position
table. **Later** repeats this, replacing ambiguous votes. **Forward** passes the
observations through four successive article groups so an article cannot
influence its own assignment. **Fresh** makes the same assignments using only
earlier unique observations.

| Reader           | Reverse starts / 1,231 | Agreed letters / 2,375 |
| ---------------- | ---------------------: | ---------------------: |
| Single           |                  1,226 |                  2,349 |
| Cross            |                  1,225 |                  2,349 |
| Previous, pass 7 |                  1,225 |                  2,349 |
| Later, pass 8    |                  1,225 |                  2,352 |
| Fresh            |                  1,226 |                  2,352 |
| Forward          |                  1,226 |                  2,353 |

The repeated process entered a **two-pass cycle**. Changing the order of updates
gives [two stable answers](stability.md) differing on 1,560 training rows. In
one, both halves support `Tribunal` for T in ICTY. In the other, both support
`the`. All three gains for pass 8 over pass 7 on the checked letters are
internal. There was no improvement in the independent starts or change to the
checked open pairs. Forward gained just one agreed letter set over fresh.

[Recounting the omissions themselves](marks/README.md) revealed another effect.
Cross removed the omission mark from `Aeronautics`. In the nearest reading it
had been skipped 768 times and retained 312 times. With cross it was retained
1,080 times. In a separate check across 2,124,294 uniquely aligned interior
positions with both page and abbreviation excluded from the source, the new
signs corrected 1,649 cases and introduced 164 errors. A simpler omission rule
did nearly as well.

## Writing without the initials

For the original writer we changed only the assignments in the training columns.
The earlier omission marks, literal alternatives and conditions for projecting
initials stayed fixed. **Given form** tells the writer only that an uppercase
form follows. **Open** uses the original Prefer check on all openings with no
such cue. A hit requires exact agreement.

| Assignment                        | Given form / 25,699 | Open first token / 406,365 | Open pair / 406,365 |
| --------------------------------- | ------------------: | -------------------------: | ------------------: |
| Near, original                    |              12,973 |                     93,832 |              77,899 |
| Keep                              |              12,988 |                     93,835 |              77,901 |
| Single, discard ambiguous rows    |              12,916 |                     93,734 |              77,793 |
| Cross                             |              12,982 |                     93,835 |              77,901 |
| Cross, then update omission marks |              13,041 |                     93,831 |              77,905 |

With the initial marks fixed, cross changed 120 checked pairs. All 13 gains and
11 losses came from switching **on** the projection. Keeping the original switch
yielded no net gain. Updating marks as well gave 59 more known-form hits than
cross alone and four more open pair hits. One word, `Foundation`, accounted for
more than the four-hit margin. Updating marks from keep instead got 77,911
pairs.

The [post-scoring diagnostic](results/diagnose.txt) compared the masks freely
chosen by the writer with the 2,375 agreed letter readings. Near and cross each
produced the right spelling 1,934 times. The words matched in 1,921 and 1,931
respectively. On the [earlier panel of 716 rare proposals](../reading/README.md)
cross left [every original projection](results/rare.txt) unchanged. Improving an
explanation of an observed spelling can have little effect on which text the
writer emits.

## Writing the other way around

We also asked for a full continuation after every visible `S (`. From
occurrences of `L ( S )` in training we chose the most frequent exact name and
wrote it followed by the closing mark. Among 7,494 such test prefixes, near and
cross each recovered 170 complete names and differed on 56 outputs. A direct
lookup of earlier 2–10-token `S ( P )` phrases, including unrelated ones,
recovered 440 whole phrases. The unrestricted original literal writer got 1,250
pairs, compared with only 214 from always trying the cross expansion.

A narrower use worked better. Where the direct phrase lookup had **no** answer,
cross supplied 174 expansions, 21 exactly right through the closing mark. On
these same openings its first two words got 27 hits where the active original
writer got four. Development also favored substitution, 35 to four on 234
openings. These observations motivated the
[larger two-way check](transfer/README.md).

That check reversed names on 28,101 of 740,828 open prefixes and increased exact
pairs by 2,219. It gained 2,802 where the opening had no precedent and lost 903
where it had at least two. The result depends on what the position already
permits. These names were already witnessed as contiguous text elsewhere. The
experiment shows a use for moving a known Collection. It leaves the construction
of new names and general prose open.

## Reproduction and records

Read the [plan](plan.md),
[control definitions](plan.md#reading-at-a-new-origin),
[follow-up diagnostics](diagnostics.md) and [replay instructions](replay.md).
[Position and reader scores](results/test.blind.txt),
[initial writing](results/test.writes.txt) and
[expansions](results/test.inverse.txt) give all denominators and paired counts.
The [independent name checks](witnesses/README.md),
[omission update](marks/README.md) and [larger transfer](transfer/README.md)
include their own evidence and checks. The article groups, titles, readers and
comparisons overlap. The paired counts describe these observations.
