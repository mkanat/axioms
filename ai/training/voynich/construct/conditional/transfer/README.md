# Do two familiar neighbors reveal a new Similarity?

**Aligning both neighbors helped predict new shared positions.** On full Brown,
the score went from 52.12% using literal pairs of neighbors to 52.49% after
alignment. On three separate groups of books the gain was 0.17 to 0.29
percentage points. Most came from changing one neighbor. Comparing the left and
right positions separately still did better.

The improvement on English noun relationships was inconsistent. A second
application changed which pairs we kept, with little benefit on further text.
Neither reading of Voynich supplied a pair stable enough for this procedure.

[Plan and follow-ups](plan.md) · [Alignment](align.py) · [Examiner](exam.py) ·
[Run](run.py) · [Tests](test_transfer.py)

## A decision made by two substitutions

In Brown fold `s0`, which is more like `work`, `job` or `mind`? We found 162
distinct placements of `work` between two different neighbors. Both alternatives
had 64 placements. Each shared five with `work`. Allowing a substitution on
either the left or the right brought both to six.

In other documents, `her` and `his` had reliably selected each other by their
placements. So had `on` and `in`. This lets us align one more pair of
observations.

| Left | Center | Right |
| ---- | ------ | ----- |
| her  | job    | on    |
| his  | work   | in    |

Now `job` leads by 7/219 to 6/220, counting matches divided by the size of the
union. The first noun senses in WordNet support the choice. The same procedure
also favored `policy` over `present` as a relative of `future`. It aligned
`a … in` with `the … on`. Neither alternative shared a literal placement with
`future`. The first noun senses favor `present`. Both examples were selected
after scoring. The text can put unrelated words between similar neighbors.

## Which pairs can teach us something?

We used
[alignment by Mobility](../../../../../symbols.md#alignment-by-mobility). Each
[panel](../corpus.py) has four separate groups of documents. Keep sentence
boundaries in Brown, lines in Voynich and paragraph boundaries in the book
follow-up. The latter can give contacts across sentence endings. The learner
sees only supplied token identities and positions.

1. **A supplies the anchors.** In each of two groups of documents and their
   union, a pair must be each other's unique first choice. Each check requires
   at least two shared placements with variation on both sides. Use the same
   pool of up to 512 frequent words with at least four placements in the union.
   An equally good rival blocks a link even if the rival lacks support.
2. **B tests the first transfer.** Exclude A's linked words as centers. Compare
   the other words using literal placements or allowing A's links to line up
   neighbors. Both procedures use the same B evidence. Separately use the three
   checks above to find links in B with and without A's help.
3. **C tests another application.** Include A's links in both arms. Compare
   adding the B links found directly with adding those found with A's help.
   Exclude all A and B participants as centers in both arms. Each new link can
   be applied only to observations in a different group of documents.
4. **H tests for fresh positions.** After freezing the scores, find immediate
   signed neighbors in H absent from that word's entire training record. Do X
   and Y share such a neighbor? Require both placements to be fresh. Missing
   evidence counts as unconfirmed. This tests agreement with the record and
   leaves possible unseen placements open.

A placement is one ordered (left, right) pair seen around the center in one
occurrence. Repetitions count once. Match placements one to one, exact first,
then with one neighbor changed, then with both changed using **two distinct
links**. Each neighbor has at most one partner. Within the resulting two-by-two
table of possibilities, after removing common cells, any available match across
one side can be taken first. Each corner can reach both corners of opposite
parity, so taking one such match cannot reduce their maximum number. The
[tests](test_transfer.py) check every pair of subsets of this table. For the
control we rotate the less frequent partners in frequency order, keeping the
same participating words. This single rotation does not exactly match counts.

Confidence here measures how consistently the same words share observed frames.
For example, all three book panels support `large / small` and `is / was`. They
are tentative evidence of related Meanings. The test does not certify synonyms.

## First application

Compare X to Y and Z. Exactly one alternative shares the property being examined
with X. Match the alternatives by B frequency in powers of two and the number of
initial and final signs they have in common with X. For fresh positions require
all three in H and also match alternatives by H frequency. For English repeat
with an independent [WordNet examiner](../../similarity.md) using a shared noun
sense or immediate parent, first across all senses and then just the first
senses. Require three noun entries. This checks spellings. The actual uses need
not be nouns or express those senses.

Give a correct choice one point and a tie half. Count each comparison once per
panel and exam. “One” allows up to one substitution per placement. “Both” also
permits two. “Separate” compares the sets of signed neighbors from the very same
placements, dropping the requirement that both sides match in one occurrence.

| Source and check |    Choices | Literal | Exchanged |     One |    Both | Separate |
| ---------------- | ---------: | ------: | --------: | ------: | ------: | -------: |
| Brown, fresh     | 10,768,873 | 52.117% |   52.030% | 52.472% | 52.491% |  54.649% |
| Brown, nouns     |    852,845 | 61.338% |   61.224% | 62.131% | 62.226% |  64.721% |
| Brown, first     |     72,840 | 62.130% |   62.074% | 62.155% | 62.060% |  66.303% |
| Books, fresh     |  5,201,024 | 53.696% |   53.376% | 53.925% | 53.941% |  55.368% |
| Books, nouns     |    389,771 | 67.560% |   67.656% | 67.649% | 67.636% |  68.918% |
| Books, first     |     40,493 | 65.232% |   64.894% | 65.195% | 65.145% |  67.871% |

On fresh positions, allowing **both** neighbors to change added 4,824 matches in
Brown and 31,531 in books. Beyond one change, it altered 53,165 and 18,324
choices respectively. The size of that gain is small even when the direction
repeats. In Brown, 5,402,392 of the 10,768,873 choices still tied after
transfer. In books, 68,493 of 5,201,024 tied.

Full Brown gave 37 A links across five overlapping fits, 15 distinct. Alignment
improved on literal and exchanged placements for fresh positions and the
all-senses test in every fold. The [book follow-up](books.tsv) gave 78 links, 46
distinct, from three panels using separate books throughout (304 books,
19,294,094 alphabetic tokens). Fresh-position gains over literal were 0.294,
0.169 and 0.264 percentage points. The extra gain from allowing two changes over
one was 0.014, 0.008 and 0.027 points. Noun gains over literal were 0.057,
−0.066 and 0.231 points. The exchanged control did better in two panels on that
check. Different editions, repeated passages and the same common words can recur
across books. Millions of choices reuse the same links, words and exam labels.

Here are the changes from literal to both. “New” divides former ties into right
and wrong. “Reversed” divides changed decisions into errors corrected and errors
introduced. “Withdrawn” counts formerly right and formerly wrong decisions
becoming ties.

| Source and check | New right / wrong | Reversed to right / wrong | Withdrawn right / wrong |
| ---------------- | ----------------: | ------------------------: | ----------------------: |
| Brown, fresh     | 398,238 / 331,393 |          100,686 / 93,912 |           3,007 / 3,250 |
| Brown, nouns     |   30,233 / 18,744 |           26,978 / 25,088 |               864 / 740 |
| Brown, first     |     1,933 / 1,749 |             1,502 / 1,625 |                 79 / 39 |
| Books, fresh     |   15,119 / 15,529 |         138,867 / 125,955 |               297 / 324 |
| Books, nouns     |         257 / 177 |             8,989 / 8,730 |                 30 / 24 |
| Books, first     |           68 / 58 |                 787 / 828 |                   4 / 5 |

**Does alignment help when separate positions tie?** This follow-up found 32,085
such Brown choices on fresh positions. Literal earned 50.65% of those and both
earned 50.77%. On 2,712 noun choices the figures were 54.26% and 54.85%. In the
books, only 679 fresh and 56 noun choices tied, with alignment changing just 49
and two, respectively.

### Where the evidence runs out

Across the five smaller English samples only `is / was` survived in A, in sample
3, fold `s2`. It changed 40 of 502,105 fresh decisions, 52 of 198,369 noun
decisions and none of 24,658 first-sense decisions. A single pair cannot be
exchanged. The other four samples gave zero changes. In Voynich, 20 mutual
choices passed the pooled A check across the five folds, 15 under joined
spacing. **None survived both disjoint checks** in either reading. This left no
comparison of transfers to make, despite 307,980 and 248,097 fresh questions
respectively. The [earlier search](../../reciprocity.md) used individual
contacts and overlapping checks.

## Second application

In Brown, B kept eight of 13 direct links, dropped five and added four across
folds. The additions were `if / when` twice, `did / does` and `had / has`. In
books B kept 46 of 55, dropped nine and added eight, including `face / head` and
`black / white`. These new pairs passed the same three checks as the original
links. Both halves of B share A's prior decisions.

**Did the newly selected pairs themselves pass the noun check?** In a
[follow-up inspection](review.py), only five of the eight additions in books had
two noun entries. Two of those five passed the all-senses check, `face / head`
and `black / white`. Only the former passed on first senses. Four of the nine
dropped pairs had two noun entries and none passed. None of the three distinct
additions in Brown had two noun entries. These small counts illustrate how
little of the transfer itself this examiner can verify.

On C's questions, compare using only A, adding links from literal B and adding
links from B aligned using A. The last two columns compare the two versions of
B. The signed comparison still has higher scores on fresh positions, 54.55% on
Brown and 54.18% on books.

| Source and check |    Choices | A alone | Direct B added | Aligned B added | Changed | Net points |
| ---------------- | ---------: | ------: | -------------: | --------------: | ------: | ---------: |
| Brown, fresh     | 11,125,067 | 52.230% |        52.246% |         52.244% |  15,766 |     −282.5 |
| Brown, nouns     |    887,944 | 61.978% |        62.019% |         61.996% |   1,578 |       −206 |
| Brown, first     |     75,598 | 61.764% |        61.844% |         61.828% |      48 |        −12 |
| Books, fresh     |  4,971,158 | 53.510% |        53.532% |         53.523% |  15,050 |       −425 |
| Books, nouns     |    408,525 | 66.666% |        66.620% |         66.627% |   1,680 |        +28 |
| Books, first     |     42,903 | 64.936% |        64.999% |         64.988% |     126 |       −4.5 |

For fresh positions in books, changing B's links settled 952 ties correctly and
776 incorrectly, fixed 5,929 errors, introduced 6,245 and withdrew 771 correct
and 377 wrong decisions. The net change across the three panels was +78, −249.5
and −253.5 points. We can demonstrate further inferences after transfer. We
found no consistent advantage from using those inferences in C.

## Reproduction

Use the [same texts and WordNet archive](../../similarity.md#reproduction). The
follow-up uses [prepared PG-19 training books](../../../../corpus/README.md).
Each panel takes six batches of whole books in prepared order, each reaching at
least a million words, for A1, A2, B1, B2, C and H. This changes both genre and
evidence size.

```sh
python3 -m unittest ai.training.voynich.construct.conditional.transfer.test_transfer
python3 -m ai.training.voynich.construct.conditional.transfer.run
python3 -m ai.training.voynich.construct.conditional.transfer.run --books
python3 -m ai.training.voynich.construct.conditional.transfer.review
```

- [Checks](checks.tsv) and [book checks](books-checks.tsv) give candidate counts
  and how many pairs survived each test. [Links](links.tsv) and
  [book links](books-links.tsv) list unanimous pairs. `B_literal` learns
  directly, `B` uses A.
- [Evidence](evidence.tsv) and [book evidence](books-evidence.tsv) count center
  pairs with additional matches, then extra placements by number of changed
  sides.
- [Scores](scores.tsv) and [book scores](books-scores.tsv) give the nine
  transitions for each contrast. Sum all nine counts across panels for the
  denominator. For each method add its right counts and half its tie counts.
  `literal_ties` restricts to choices where separate positions tied.
  `AB_literal` uses direct B links alongside A, `AB` uses aligned B links.
