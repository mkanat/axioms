# What else predicts an English link?

This supplements [the whole-utterance comparison](README.md) with the
[questions and sampling](questions.py), [measurements](measure.py),
[reciprocal pass](reciprocal.py) and [balance checks](audit.py). Rates below
include each method's share of first place in ties.

## Matching every shared word

For a prompt $A$ and alternatives $B,C$, keep the two answers the same length
and require that for every $i,j$ the truth of $A_i=B_j$ is identical to that of
$A_i=C_j$. Repeated words retain all of their matches. The positions of
punctuation in the answers and their internal equality patterns also agree. Fold
case before any comparison. Treat any token beginning with a letter or digit as
a word. Apostrophes within words stay inside their Mass.

To construct a panel, shuffle component IDs, then the eligible English links in
each component, offering both orientations. Use the first link for which the
alternatives can be supplied. Require both listed answer owners known and
identical, regardless of who owns the prompt. Shuffle eligible alternatives and
keep the first ones from distinct components. Mark all components used. Within a
binary question require the answers' changed words to be disjoint. Within a
ten-way question allow every answer to overlap any other in its changed words.
An earlier development rule made only the target disjoint from all others.
[We discarded that design](design.md).

For a separate **crossed** test, supply two real links from distinct components
and compare the sum for the original pairing with that of the crossed
assignment. Match the positions and forms of shared words on both sides of both
links. Require the changed words on the same side to be disjoint too. Orient the
two sides by their masked text and repeat positions, retaining lower ID first on
a tie. Shuffle all permissible assignments and take only unused components. Each
answer is used once in both assignments. Here we omit the owner constraint. On
95 questions the sum of candidate word frequencies tied every time. The divided
alignment got 83 right and 12 wrong. Letters alone got 83.5. The apparent
success in this test admits a strong spelling explanation.

## Which positions matter?

For these controls, align individual changed words in order using the same
recursion without longer pieces. Normalize sets by the fraction of their union
in common. Frequency uses the smaller occurrence count divided by the larger.
Row uses sets of all other Masses appearing anywhere in the same training
utterance. Adjacent keeps the immediate neighbors including Start and End,
erasing direction. Signed distinguishes left and right. Mirror exchanges those
two sides in one member of the comparison. Both requires the pair of origins in
a single occurrence.

| Panel             |   N | Frequency |   Row | Adjacent | Signed | Mirror |  Both |
| ----------------- | --: | --------: | ----: | -------: | -----: | -----: | ----: |
| Direct            | 172 |     50.29 | 59.01 |    68.90 |  71.22 |  63.08 | 68.90 |
| Direct filtered   |  51 |     57.84 | 59.80 |    63.73 |  63.73 |  65.69 | 67.65 |
| Indirect          | 723 |     54.43 | 67.29 |    69.43 |  70.82 |  59.27 | 71.58 |
| Indirect filtered | 297 |     60.10 | 68.86 |    69.87 |  72.56 |  59.26 | 73.91 |
| Ten filtered      |  75 |     16.67 | 40.00 |    40.00 |  42.67 |  16.00 | 50.67 |

The next controls permit arbitrary divisions of the changed runs. Product uses
the set of all combinations of separately witnessed left and right Masses.
Backward reverses the order of the proposed pieces while keeping each piece's
internal order intact. **Divided** uses the actual two-sided observations in
their original order. Screened repeats Divided after removing 216,940 training
rows. Each removed row matches some prompt or option in seed 0 after blanking
one or two consecutive tokens in each. Insertions with an entirely empty
interval on one side are outside this test. This deliberately severe check
removes many short rows.

| Panel             | Frequency | Signed | Product | Backward | Divided | Screened |
| ----------------- | --------: | -----: | ------: | -------: | ------: | -------: |
| Direct            |     59.01 |  82.27 |   81.10 |    82.27 |   82.85 |    81.69 |
| Direct filtered   |     51.96 |  67.65 |   67.65 |    71.57 |   71.57 |    75.49 |
| Indirect          |     54.36 |  74.48 |   73.44 |    76.28 |   77.80 |    77.59 |
| Indirect filtered |     59.60 |  72.22 |   70.88 |    76.09 |   78.11 |    78.79 |
| Ten filtered      |     15.11 |  49.33 |   42.67 |    53.33 |   53.33 |    54.67 |

On the filtered indirect panel, allowing division improved 19 first-place
credits over individual words and lowered six. Reversing piece order cost six
and gained none. On 82 items where **both** sides have multiple changes, Divided
got 67 right, 14 wrong and tied one. Its 82.32% fell to 75.00% backward. In the
direct panel after filtering there are only seven such items. The support for
direction between pieces is modest.

Letters in the main table uses all characters of the altered words joined
without spaces. Divide the length of the longest sequence of identical letters
aligned in order by the two string lengths combined less that length. The
containment test removes punctuation first and checks whether all characters of
the shorter string, at least two, can be aligned in order. Other columns in the
generated files include `common` (a candidate's summed word counts), `length`
(negative absolute character-count difference), `narrow` (only shared pairs with
at most 32 different occupants, retaining the original denominator), and
`whole_first` (whole intervals, then words to settle ties). A count of common
literal words always tied on these panels.

## Other clues and repeatability

Require the same contributor for both options even if they come from a prolific
source. This leaves another clue. Nearby sentence IDs may belong to a group of
similar submissions. The ID control minimizes the sum of absolute differences
between the IDs of linked rows. IDs, contributor names, component numbers and
reference labels are hidden from the predictor.

| Comparison                                               |   N | ID alone | Letters | Words | Divided |
| -------------------------------------------------------- | --: | -------: | ------: | ----: | ------: |
| Direct filtered                                          |  51 |    70.59 |   56.86 | 67.65 |   71.57 |
| Indirect filtered                                        | 297 |    58.59 |   56.73 | 73.91 |   78.11 |
| Filtered, match ID distance band                         | 210 |    46.67 |   58.10 | 75.71 |   79.52 |
| Filtered, match frequency bands                          | 102 |    68.63 |   57.84 | 92.16 |   91.18 |
| Filtered, both answers linked elsewhere or to the prompt | 151 |    47.68 |   57.95 | 74.50 |   79.14 |
| Both direct endpoints                                    |  55 |    72.73 |   80.91 | 71.82 |   84.55 |
| Both indirect endpoints                                  | 325 |    56.31 |   83.38 | 69.38 |   78.00 |
| Ten filtered                                             |  75 |    17.33 |   17.47 | 50.67 |   53.33 |

A band contains numbers having the same bit length. Zero stands alone. Match
either the ID distance from the prompt, or every candidate token's training
frequency at its position. These are new draws on restricted pools. The high
score with matched frequencies comes from a very selective pool. Of its 102
items, 71 change a single word and only eight have no row owned by CK. In the
endpoint controls a distractor must also occur in a reference pair of the
specified kind in another component.

- When the ID control strictly preferred a wrong answer, Divided still got 10/15
  direct filtered, 91.5/122 indirect filtered and 33/62 ten filtered.
- In the 55 indirect filtered items with no row owned by CK, the score was
  77.27%. When the prompt and answer had different owners it was 77.60% across
  125 items. Only three indirect filtered questions had no lexical overlap
  whatsoever. The larger result is for equal overlap.
- Giving equal total weight to each unordered pair of residual word strings left
  42 changes for direct filtered (67.46%), 259 indirect (77.94%) and 73 ten
  (52.05%). Different questions can share the same exchange.
- Across seeds 0 through 4, Divided ranged from 71.00 to 73.00% on direct
  filtered, 74.24 to 79.26% on indirect filtered and 47.26 to 54.67% on ten
  filtered. The same observations can recur. Neither the seeds nor related
  questions are independent replications.

## A second alignment by inferred partners

Split the English training text by the last bit of the digest of each
case-folded row including its newline. A repeated row stays in one half. On one
half count each shared pair of immediate neighbors once when it has two through
eight occupants. A word needs two such shared pairs with its proposed partner.
Rank by this count over the full union of observed pairs. Keep only unique,
mutual first choices. We obtained 1,226 pairs from half 0 and 1,195 from half 1.
This step never consults the reference links.

In the other half, compare single changed words again, letting each proposed
pair serve as the same origin. Leave the central Mass itself intact. **Literal**
keeps the ordinary shared contexts. **Merged** uses the merged sets. **New**
counts only merged matches with no literal match already mapping to that cell.
Divide by the original union size. **Pooled** adds those new observations to the
literal numerator. **Ties** tries New only for tied literal assignments. The
control randomly chooses one endpoint of each proposed pair and shuffles those
endpoints within training frequency bands. It preserves the participating words
and accidentally retains 13 of the 1,226 pairs or 15 of the 1,195 pairs. **New
control** repeats New with those partners, using a single fixed shuffle in each
half.

| Origin source | Filtered panel | Literal | Merged |   New | New control | Pooled |  Ties |
| ------------- | -------------- | ------: | -----: | ----: | ----------: | -----: | ----: |
| Half 0        | Direct         |   68.63 |  66.67 | 48.04 |       53.92 |  66.67 | 68.63 |
| Half 1        | Direct         |   69.61 |  69.61 | 50.98 |       53.92 |  69.61 | 69.61 |
| Half 0        | Indirect       |   72.90 |  72.56 | 59.76 |       55.72 |  72.56 | 72.90 |
| Half 1        | Indirect       |   73.57 |  73.74 | 60.27 |       54.71 |  72.73 | 73.40 |
| Half 0        | Ten            |   48.00 |  49.33 | 17.60 |        6.13 |  49.33 | 48.00 |
| Half 1        | Ten            |   44.13 |  45.47 | 21.60 |        8.53 |  45.47 | 44.13 |

New positions favor the linked alternatives in the indirect and ten-choice
comparisons. The direct comparison shows no such advantage. Pooling can even
harm the result on the larger indirect panel. The way we merge words here grants
each pair the right to substitute for one another as an origin in every use.
Wrong senses and words at opposite ends of a contrast both make that a risky
inference.
