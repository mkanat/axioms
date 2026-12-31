# What if we open every useful matrix cell?

This is a test of one way of giving a recursive matrix a meaning. It uses the
[paper's signed positions](../../../symbols.md#4-combining-the-matrices),
[Collections](../../../symbols.md#alignment-of-collections) and
[change of origin](../../../symbols.md#3-changing-the-origin). The choices of
what to keep and when to write are our experimental rules. We know the
[earlier pooled results](../../mobility/README.md).

## What goes inside a cell?

Every alphabetic occurrence in a training row is a possible origin for
alignment. At each such occurrence label every other position in the row by its
signed distance from the origin and its Mass, including punctuation. A question
supplies a set Q of these labels. The alphabetic Mass at the origin is hidden.
We use no explicit boundary symbols.

At a node keep a set E of training occurrences. Its square matrix has a row and
column for every supplied label. The entry at a,b is the child matrix for the
occurrences in E which have **both** labels. Diagonal entries add just one. The
node also supplies the actual origin Masses among its occurrences. Start with
every training origin. Investigate every pair recursively. Skip the empty child.
If two paths select the very same training occurrence IDs, share their matrix
and never count it twice. Keep the shortest number of individual labels required
to reach each set. This is a finite calculation even if we impose no maximum
number of levels. Test against literal enumeration of subsets on small inputs.
Separately check a case where every level through an arbitrary chosen depth
fails to force the answer and one more level succeeds.

For deployment construct only cells involving labels present in Q, since our
decision asks about subsets of Q. Verify that this computes exactly what
filtering an exhaustive set of questions would give. Equal support _counts_ are
insufficient to identify a set. Distinct paths that coincide in training can
differ on new text. A path that includes a missing label cannot be used to
answer a request.

## How to choose

Call a nonempty question decisive when all its occurrences give one Mass and
include at least two distinct source documents. This is observed unanimity. It
need not hold on another page. Prefer the decisive state with most distinct
documents, then fewest required labels, then the first supporting occurrence in
corpus order. A tie on that occurrence can only give the same answer. Measure
depth one (at most two labels), depth two (four) and full closure. Separately
abstain if any decisive state in the closure says something else. We will also
count disagreement, depth needed for the first decisive state and the size of
the pooled answer set on a chosen shortest path. Keep one shortest path by
enumerating nearer labels first, left before right. The pooled check
independently unions labels over all uses of each Mass.

Include two controls using exactly the same available occurrences. The first
counts for each training origin how many immediately adjacent positions match
without gaps, summing left and right. The second counts all matching signed
positions in the supplied question, allowing gaps. For each control keep all
origins attaining the largest count, take the most frequent Mass there and break
ties by first occurrence among those matches. Use the global mode if there are
no matches. Compare decisive choices over the same first control as fallback.
Also count the cases on which a distinct document requirement is removed. Only
change this one criterion.

## Comparisons before scoring

Use [prepared Brown and Books](../../corpus/README.md), separately. Each already
has document-disjoint partitions. They have appeared in earlier experiments. Use
all training rows in corpus order and the preselected single alphabetic gaps,
case folded, for development and then test. At the same gaps repeat with only
the prefix visible. This latter comparison is conditioned on having an
alphabetic next position and room for a right neighbor. It cannot measure
stopping. Never use a hidden word or later position in a prefix decision. Keep
question IDs and freeze the replies before the label join.

Primary question on Brown, both sides visible. Does complete closure gain more
correct answers than it loses relative to one level with the same fallback?
Report gains, losses, total opportunities, answers before fallback, and signs by
document. Separately compare with the two controls and repeat in the other
panels. Report success on additional questions where a single level had no
decisive evidence and the effect of reversing a shallower answer. Keep test
fixed after development and mark any corrections. No selection or tuning from
the reserved answers. These data measure agreement with a single author.
Agreement cannot establish equivalence of Meaning.
