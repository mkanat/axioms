# What counts as evidence?

A page supplies a first paragraph P and an independently located short
description D. Treat each as a row in the sense of
[the paper](../../../symbols.md#the-geometry-of-a-sentence). Both have Start and
End. A Mass can occupy a position in P and a different position in D. A
Collection can appear in either row, retain part of its surroundings or trade
places with another Collection.

The page pairing and token positions are observed. Whether the two utterances
have a matching Meaning is a separate question. A short description can be true
but incomplete, use a different date, or contain a distinction never expressed
in the opening paragraph. The [blind readings](reading/plan.md) compare content
without relying on a single spelling.

See the [initial plan](plan.md) for what each writer saw and the
[corpus documentation](../../corpus/descriptions/) for selection, markup removal
and attribution. This page records final measurement choices. The extra checks
below were developed on the development partition.

## Unit of comparison

Every article gets one request at Start. The main denominator is every article
with both P and D, even when the writer gives up. We also retain the complete
roster and all nonempty labels, including those without a paragraph. The
`neither`, `no_prose` and `no_reference` panels distinguish the three ways a
pair can be incomplete. No label means no accuracy decision. A writer may still
issue a response.

Case-fold tokens and preserve their order, spelling and punctuation. A full
request supplies P only. A continuation supplies P and the first k tokens of D
for every k from 1 through the full number of tokens, including the case where
immediate End is correct. A reply can

- explicitly end, even at the first position,
- stop at a limit, in which case its written words still count for positional
  checks, or
- pass, which makes no proposal.

Count a hit at the first position for either the correct next Mass or a correct
immediate End. Check two, three and six real positions when at least that many
remain. `exact` requires all remaining positions and a chosen End. A premature
End and an additional word both lose. `right_end` checks length and an explicit
End independently of spelling. `right_stop` counts successful immediate Ends.

A paired gain is a request where only the new response is exact, a loss the
converse. For each article total its gains minus losses. `up` and `down` count
positive and negative article totals. A long label can contribute many related
prefixes, so also inspect distinct articles. No independence of cuts or of
articles about related subjects is assumed.

The [writer](../write/breadth/plan.md) chose `linked_positions` on development
whole answers and `tail` on development continuations. We call the respective
choice `selected`. Its matched `selected_raw` comparison keeps original training
descriptions in the otherwise corresponding rule. A change in winners across the
two tasks matters when [feeding a writer its own words](resume/).

The [separate writing study](../meaning/write/plan.md) can abstain on many
pages. Score every attempt and every pass. Also test the two explicit fallbacks
in [overlay.py](overlay.py). Use the ordinary `shared` or `selected` response on
a pass alone. Preserve a limit or intentional immediate End. Compare each sparse
writer with each fallback on its own attempted cases, and compare the two sparse
writers on their common attempts. Selection by attempt can change the
difficulty, so retain the full denominators.

## Repetition and article identity

For each comparison [measure.py](measure.py) counts the distinct target wordings
hit at least once. Give each distinct entire D equal weight by averaging the
fraction of successful requests within each wording. Count the first eligible
page of each wording (`first_form`). Also exclude the ten most frequent whole
training labels (`except_ten`). This exclusion uses every nonempty training
label, including those without P. Ties use the earliest training observation.
The concentration of outputs uses each writer's own ten most frequent finished
answers. A proposed continuation is joined to its visible prefix before this
count.

[Simple controls](controls.py) use the complete training pairs. For each visible
property, elect the entire most frequent short row among matching paragraphs.
Resolve a tie by the earliest supporting training article in that group. If no
matching observation exists, apply the fallback shown. These controls never see
the target length.

| Name         | Required property of P                     | Fallback |
| ------------ | ------------------------------------------ | -------- |
| `common`     | None                                       |          |
| `length`     | Same token count                           | common   |
| `first`      | Same first token                           | common   |
| `last`       | Same final token, often punctuation        | common   |
| `letter`     | Same last wholly alphabetic token          | common   |
| `head`       | Same first two tokens                      | first    |
| `tail`       | Same last two tokens                       | letter   |
| `edges`      | Same first token and last alphabetic token | letter   |
| `both_width` | Same edges and token count                 | edges    |

The first token is literal even when it is punctuation. Only the last token is
found by scanning for alphabetic words. Missing positions have an empty value
distinct from every actual token. The last-two-token control is different from
the writer's prefix rule also called `tail`.

[shuffle.py](shuffle.py) provides a separate check of article specificity. Group
complete pages by the indicated **visible** properties. Within each group of
size at least two, order by a fixed hash of the ordinal and rotate responses to
the next page in that cycle. No page retains its own source. Count original and
rotated successes, their intersection, and cases with equal labels or equal
responses. `length_edges` uses the same three properties as `both_width`. Each
rotation has its own denominator. A grouping may retain a topic or a
conventional opening as well as the requested property.

For a positive check of the assignments, apply rotations to controls that can
only depend on the properties held fixed. A decision based only on length, for
instance, must be constant within a length group. Require every single reply to
remain unchanged in [thirteen such comparisons](crosscheck.py).

## Where did a wording occur?

The [training index](prepare.py) is built once. It includes every nonempty clean
training description, even when a paired paragraph is unavailable. The
[prose index](../../corpus/links/index/) covers every paragraph in the training
articles. This conservative test includes later paragraphs the writer never saw.
It also includes prose from training entries excluded from the writer's pairs by
the entity check. There is no comparison with unrelated corpora or with other
held-out descriptions.

For each complete target, and separately for each tested proposal, record

1. how many training descriptions equal it from Start through End,
2. a position anywhere within a training description, if available,
3. a position anywhere within a training paragraph, if available, and
4. whether the supplied paragraph already contains the whole sequence.

The first count gives `unseen_label` for zero, `once` for one, then the bands
2–9, 10–99 and at least 100. `new` requires a nonempty sequence and no witness
in **any** of the four checks. A run never crosses a row boundary. The
continuation ledger also tests just the remaining suffix, including a possible
earlier occurrence in the supplied beginning of D. A sequence bridging the end
of P and start of D has no witness on either row. `new_both_two_up` requires a
new full D and a new suffix at least two tokens long. A correct End alone never
supplies new words.

[exposure.py](exposure.py) compares exact token IDs at candidate positions.
Spelling hashes only locate buckets. Independent verification in
[replay.py](replay.py) counts whole-label matches directly in the cleaned
training file. It reconstructs word IDs from the ordered vocabulary and
[scans the text](replay.cpp) at every position, without using occurrence lists.
Verify each claimed positive at its recorded position. An unknown word
immediately excludes a match. Otherwise, for each claimed absence choose one
infrequent required word and check the whole interval at **every** occurrence of
that word. Verify the total number of such candidate sites. Check local matches
independently using space-padded strings.

`clear` excludes a current paragraph found intact in training or sharing any
contiguous run of at least 32 tokens with a training paragraph. Use the
[separate paragraph check](../../prose/overlap/). `new_clear` intersects that
screen with `new`. `new_clear_three_words` additionally requires a description
untouched by cleanup, at least three tokens, and **every** token alphabetic.

### Could the visible paragraph supply the words?

Classify target D against P alone in this order.

- `contiguous` means a single run.
- `in_order` retains all positions as an increasing subsequence with gaps.
- `reordered` needs some reordering but respects multiplicity.
- `reused` needs to reuse at least one position.
- `new_mass` includes at least one word or punctuation token absent from P.

`no_alphabetic_overlap` asks separately whether any wholly alphabetic token is
shared. Numerical material and punctuation may be in common. Compare the
independent [bounds for copying P](../../corpus/descriptions/bounds.md).

For each new D ask another question. How many pieces would suffice if **any**
contiguous interval of P or of **any training paragraph or description** could
supply a piece, and pieces could be used repeatedly? Take a longest available
initial interval, then repeat on the suffix. This is minimal. Replacing the
first piece of an optimal cover by this longest one only removes whole pieces or
trims the start of another. A trimmed piece is still present where its
containing piece occurred. Repeat the argument at the next cut. Count separately
a missing adjacent pair, a missing token and a character absent from every
source. This is an opportunity bound using the answer, never a generation rule.

For example, suppose the only two earlier descriptions are `village near lake`
and `lake in finland`. The row `village near lake in finland` needs two pieces.
Every adjacent pair is familiar, but no one source could supply the whole row.

### Do the words still form a new sequence?

Many new development successes contained digits. As a sensitivity check
[letters.py](letters.py) keeps only entire tokens satisfying Unicode `isalpha`
after case-folding. Remove other tokens in the query, the visible sources and
**every training row**. Preserve all row boundaries. This can turn a former
gapped run into a continuous one. A sequence of letters inside a mixed token is
dropped with that token.

Thus `1987 concert in rome` and `1988 concert in rome` both supply the words
`concert in rome`. A newly written date can make the full row new without
changing any of these three words.

Check novel reference and proposed material separately. `new_three` requires at
least three retained words with no occurrence after removal. The additional
`clear` screen also requires untouched descriptions. `nonlocal_word` requires
that at least one retained word be absent from the supplied paragraph and
visible short opening. `same_words` counts answers through End with equal
nonempty projections. Different dates can therefore match every retained word.
Only `exact` counts the original wording including punctuation and numbers. None
of these projections is supplied to a writer.
