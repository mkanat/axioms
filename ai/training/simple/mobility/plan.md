# Can a learned correspondence reveal another one?

[Similarity from Symbols](../../../symbols.md) asks if alignment by Mass can
give us enough evidence of Mobility to suggest a Meaning and if this could put
still other words in correspondence. Here the unit above a word is sometimes a
short Collection and sometimes an entire paired introduction. We test an effect
on new positions after **two successive changes of origin**.

Suppose two rows about one place have `a port in` and `a harbor in`. If this
recurs elsewhere with varying neighbors, try aligning on `port` ↔ `harbor`
itself. Now `major port of` and `large harbor of`, with `the` on both left
edges, can suggest `major` ↔ `large`. With a third set of rows the same
procedure might align the next interval. These are invented examples. A change
between articles can also replace one person, time or location with another.

## Evidence for the first table

These choices precede the preparation of the matched introductory texts. Use
only [the paired introductions](../../corpus/simple/plan.md) in the **train**
file of the same-title cohort. Read one row in each English edition per article.
No metadata or outside words enter the learner. Fold case, preserve punctuation
and add Start and End, one position each. At each point we can ask which
Collection occurs immediately after one origin and immediately before another.

1. Begin with equal Masses as origins, including the boundaries. A pair of
   matching origins delimits X in ordinary English and Y in Simple English.
   Allow every interval of one to three consecutive tokens, all alphabetic. Its
   length can differ between editions. X and Y must share no token, and each
   **complete** phrase must occur just once in its own row and nowhere in the
   other. This prevents one spelling copied to several positions from making its
   own alignment look strong.
2. Count at most one observation of X ↔ Y per row pair. Preserve the actual
   positions and the two immediate neighbors on each side. Count the distinct
   pairs of neighbors separately in each edition. **Publish** a correspondence
   if three or more row pairs demonstrate it with at least two different pairs
   of neighbors in **each** edition. The matched positions show one candidate
   relationship between uses. The same X can have many Ys.
3. For the second table use a qualifying X ↔ Y as a new origin. It can stand for
   one or several positions on either side. Still require a literal origin on
   the opposite edge of any new interval. Do not use a learned origin sharing
   any word with either new interval. Keep every earlier observation. A newly
   placed origin can supply an observation of another pair of phrases,
   strengthen an earlier pair insufficiently supported for publication, or make
   no difference. A third table repeats the process. Save the first table in
   which each X ↔ Y qualifies and its support **in that table**. Later counts
   stay available separately.

## Keep each new observation independent of its origins

Assign training rows to three sets by their zero-based row number modulo three.
For the second table, when making an observation in set C, qualify the origins
on A and B alone. For the third table, make observations on C using origins
qualified on A and B, including those whose observations on A used origins
learned only on B, and conversely. Do the same with each set in turn. In these
smaller origin tables we require at least **two** different supporting articles
and the same diversity requirement in each edition. Start fresh on each round
and include all earlier observations for that set. The full-table publication
requirement stays at three.

The only way a new pairing can become an origin here is by reading other
training rows. Three disjoint sets permit a chain of three steps. A shared topic
or repeated passage across articles can still produce several votes.

## Controls and unresolved questions

- Keep only the first table. Also loosen its count requirement to two.
- In place of learning a new origin, permit a match one position beyond an
  unmatched neighbor. Also try a wider version. This asks how much the proposed
  correspondence adds beyond one more available displacement.
- Exchange the partners of learned origins within bands of width and support.
  Retain any accidental matches and count the effect on actual observations.
  Also test whether the correspondence matters relative to simply seeing the
  same words anywhere in the paired rows.
- Measure training without supplied pairings using
  [another discovery procedure](../align/). Measure the resulting coverage and
  loss of precision together.
- Distinguish the effect of more proposals from the effect of better proposals.
  Compare the uses made in independent article pairs, external evidence from
  [the dictionary inventory](../../corpus/entries/) **after saving all
  proposals**, and blinded readings. Separately give
  [the other writer](../write/) the table with round numbers so it can try using
  newly exposed placements while continuing English.
- Develop the detailed writing and assessment procedures on `calibrate` and
  `dev`, without opening either `reserve` or `test`. Keep the two latter cohorts
  separate and include the different-title check. A paired page number is an
  observation of a common subject. It alone gives no assurance the authors
  retained the same information.

No language categories or labels are supplied to the learner. Case folding,
alphabetic words, interval widths, support and diversity requirements and the
choice of which origins to admit are decisions made here to test the paper's
proposal.
