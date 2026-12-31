# Can an earlier Collection tell us when to write a particular Mass?

## Before scoring

This plan fixes the writer and comparisons after development, before using
either reserved panel here. Other studies have used these books. In particular
the [bridge study](../bridges/prefix/plan.md) used later PG-19 training books as
witnesses. Two of its unusual completions on PG-19 test prompted this question.
No prompted spellings or grammatical lists enter our search.

Use B, the [first 1,218 complete books](../bridges/prefix/index.py) of PG-19
train, for all observations. Use the 32 PG-19 development books passing the
[existing screen](../corpus/overlap.md) for design. The broad search on
development overruled a better local answer more often than it helped. Requiring
both frequent eventual arrival and frequent arrival **at the requested
position** helped. We chose the two cutoffs below after checking these patterns
on development. Splitting by frequency of use did well too. Keep that control.

Order every PG-19 train book after B by ascending SHA-256 of the UTF-8 string
`Interval test/` followed by its ID including `pg`. Use 1–256 for the first test
and 257–512 for a separate repeat. Keep these two results separate. Write
answers on all books and designate those passing [this screen](overlap.py) as
primary. For each book compare casefolded words from the prepared parts against
B, PG-19 dev and test, and **every** earlier reserved book in digest order,
including those excluded. Ignore marks and paragraph breaks in screening alone.
Check every start against non-overlapping blocks of 16 words in each earlier
book. Extend each verified match maximally. This finds all runs of at least 31
words and some shorter ones. Exclude a book at 1,000 covered words in union or
one run of 256. Also give the effect of keeping all books.

Treat each paragraph as a Collection. After every prefix of at least four tokens
ending in a letter-only word x, retain the last ten tokens or the whole prefix
if shorter. The writer sees only casefolded B IDs and an unfamiliar code
distinct from End. Count every such request with known x, regardless of what
follows, including marks, paragraph End and unfamiliar words. Show unknown x
separately. No possible continuations, answers, completion lengths or following
context are supplied.

## Learn a range of positions

[Similarity from Symbols](../../symbols.md) supplies the observations. We choose
a way to turn them into writing decisions. At each occurrence of a word or
adjacent pair U, ask where the same Mass z appears relative to it, allowing
intervening Masses to change. Use letter-only words for U and z, with z distinct
from every member of U. Count U at least 64 times. Count signed positions +1
through +9 from its right edge and −1 through −9 from its left edge. Stop at
End. A gap can include marks.

Let F count U occurrences with **first** z at +2 through +9. Let R do the same
in reverse. Require F ≥ 12, F ≥ 3R, and at least two positive distances in that
range each with at least three books and three different immediately preceding
Masses among all occurrences of z there. We will test both the broad discovery F
at least 1/8 of U occurrences and the main restriction F at least 1/2.

At a requested distance d in 2…9 a closing remains possible if End and z have
not yet appeared in the gap G. For every U, z, d count such **opportunities** in
B, including those where End or another spelling came next. Count the fraction
that actually closed there. Do this also with letter-only x at the end of G.

### Align again by Mobility

In every confirmed broad interval count occurrences of each letter-only interior
x and how often it immediately precedes the closing. A one-Mass gap contributes
to both edge counts. If nested one- and two-word U end at the same position and
select the same z, count this interval once for learning these roles. For a
proposed z, subtract all intervals closing with that spelling from both x's
counts and the overall counts. With at least eight remaining occurrences of x,
assign it to the group whose final fraction exceeds the overall fraction or to
the remaining group.

Split the letter-only opportunity and closing counts by this independently
observed role of x at the same U, z, d. Keep the split only at 16 or more
opportunities there. Otherwise use unsplit letter-only evidence, falling back to
the whole column if that too has fewer than 16. This transfers position evidence
from other endpoints. It need not identify a Meaning.

## Write and compare

Local chooses the most frequent next Mass after the longest eligible suffix of
length one to three. For lengths two and three require eight observations and
the winner in two books. On count ties use B spelling order, End first. Compare
Last, the final word alone, and Second, the most common Mass at +2 from the
penultimate token, falling back to Local without evidence. Compete uses Second
only when its fraction strictly exceeds Local's.

Firm is the primary writer. Compare every possible earlier U in the visible
prefix. Require the half rule, at least four observed closings and a closing
fraction of at least a quarter **at d in the applicable role**. Overrule Local
only with a strictly larger fraction. Choose the largest such fraction, then
more closings, wider U, nearer d and earlier B spelling. No prior x z witness is
required. Also test the broad rule with at least four and a fraction of 1/16.

- Restrict Firm to one-word or paired U, to d = 2 or d ≥ 3. Compare ignoring a
  prior z in G. In particular inspect prompts where that would repeat an already
  visible closing, separately when x itself differs.
- Compare unsplit, letter-only, a split by position immediately after U, a split
  by at least 10,000 B uses of x on the same role-eligible words, a control
  borrowing the final role from the next word by frequency and a split retaining
  intervals ending in z. The last frequency rank uses the previous word.
- In the unsplit rule reflect the signs, or exchange the closing fractions for
  adjacent distances 2↔3, 4↔5, 6↔7 and 8↔9. These test direction and the
  particular position.
- For deliberate withholding, omit distance d on **both** sides before
  discovery. Use raw counts in the other positions since later first appearances
  could reveal a missing earlier occurrence. Keep the spread and direction
  checks, requiring at least half as many positive hits as U occurrences across
  the remaining distances. Use the raw fraction at the exchanged distance above,
  with the quarter and four rules. Also test pooling the remaining raw columns
  under the broad rules. Local retains its direct evidence throughout. Report
  separately where U, z, d really had zero witnesses in B.

## What would support the idea?

Compare exact next Mass against Local on all requests with known x. Give paired
changes, gains and losses, effects across books, concentration by U and z, and
results with the largest contributor removed. Measure proposed new x z
adjacencies, actual unseen adjacencies with both words known and unfamiliar x
separately. Conditioning on actual unseen pairs gives Local zero possible hits.
The cost of **proposing** a new pair is therefore essential. Check distance two,
longer distances and positions beyond Local's three-token reach separately.

For each changed Firm proposal at U G, seek the first other screened book and
visible position with exactly the same fully known G preceded by a different
fully known letter-only U of the same length. Compare how often the proposed z
really follows, and also after reducing repeated examples. For d ≥ 4 Local sees
identical input. These are observational comparisons. Disabling columns or
changing which one is used tests causation within the writer.

Write up to six Masses, stopping at End. Compare Local throughout, using Firm
just once and reapplying Firm after every generated word. After a mark use
Local. Include every request with known x and an eligible Firm closing before
competition and every sixteenth request in each book starting with request zero,
retaining known x. Report first-token changes separately from the systematic
sample. Check exact agreement through 1, 2, 3 and 6 positions, distinguishing
early matching End from six actual tokens. Include examples and failures.
