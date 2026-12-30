# Discovering where to use each function

Suppose two functions together predict every rank correctly. On any given pair,
at least one of them gives the right integer. To recover the list the reader
still needs to know **which one to use**.

## The cost of choosing a function

Suppose the reader already has both functions. Run them on every pair. If they
agree, write nothing. If they disagree, write one bit indicating the correct
choice. If there are $D$ disagreements, this uses $D$ bits. All $2^D$ choices
give distinct lists, so in the worst case there is no shorter way to cover every
possibility.

A short rule for making those choices changes the cost considerably. Here are
two possible layouts for the [6,119-Entity word lists](../../). The counts
exclude the functions, their corrections and any common header.

| Layout                                                                 | Calculation                                        |     Bytes |
| ---------------------------------------------------------------------- | -------------------------------------------------- | --------: |
| One bit per unordered pair                                             | 18,718,021 bits                                    | 2,339,753 |
| One of 32 groups per Entity, then one bit per unordered pair of groups | 6,119 five-bit labels and 528 bits for the choices |     3,891 |

The second layout can choose a different function within each group and between
every two groups. The 528 choices include the 32 within-group cases. Even if the
groups make some wrong choices, there may be room to store the corrections and
still save space.

Both layouts let us look up the choice directly. Writing bits only for
disagreements makes sequential decoding straightforward. To find the bit for a
single pair, the reader also needs the number of disagreements before it. One
option is to store the count at the beginning of each block and evaluate both
functions from there to the requested pair.

## Finding regions

The papers below address different parts of the problem. The applications to a
symmetric table of ranks are proposals.

### Contiguous intervals

[Guerra and colleagues' NeaTS](https://arxiv.org/abs/2412.16266) assigns
different kinds of approximating functions to intervals of a time series. It
uses a shortest path to choose among candidate intervals and stores the
prediction errors for lossless reconstruction.

For a list of ranks, let $C(i,j)$ be the smallest cost of encoding positions $i$
through $j-1$ with one of our candidate functions. Include the end position,
function identifier, parameters and corrections. Allow storing the integers
directly. Starting with $B(0)=0$, compute

$$
B(j)=\min_{i<j}\left[B(i)+C(i,j)\right].
$$

Keep the winning $i$ and function for each $j$. Read the choices backward from
the end. This gives the cheapest partition among the candidates when costs add
independently. Exploring every interval of the word list would require over 175
trillion intervals. A practical alternative comes from
[Liu, Zeng and Zhang's LeCo](https://arxiv.org/abs/2306.15374). Start with many
short intervals, refit neighboring intervals together and merge when the
combined representation costs less. This can miss a better partition.

### Groups of Entities

[Chakrabarti and colleagues](https://www.cse.iitb.ac.in/~soumen/readings/papers/ChakrabartiMPF2004crossAssoc.pdf#page=4)
group the rows and columns of a binary matrix to minimize the cost of describing
both the groups and the data within each rectangular block.

For pair ranks, give an Entity the same group in its row and its column. Start
with one group. Propose splitting a group whose entries cost many bits to
encode. Fit a function to each affected pair of groups. Try moving one Entity at
a time, charging for changes in all affected blocks and counting each unordered
pair once. Keep the split only if the final byte count falls. This can group
Entities whose numbers are far apart.

### Rules that select other rules

In [switching linear regression](https://arxiv.org/abs/1707.05533), the observed
output lets us identify the function with the smallest error for each example.
This is useful during fitting. A reader trying to recover a rank cannot use that
rank to select the function.

[Alur, Radhakrishna and Udupa's EUSolver](https://www.microsoft.com/en-us/research/wp-content/uploads/2020/07/tacas2017.pdf#page=2)
searches separately for expressions that solve parts of a problem and tests that
choose among those expressions. A decision tree can use any correct expression
for an example when several work.

For the rank table, keep every matching function as a possible choice for each
sampled pair. Try tests the reader can evaluate, such as whether both Entities
are in the same group or whether the gap between their numbers exceeds a
threshold. Compare the bytes for a single function and its errors against the
bytes for a test and both branches. Verify all entries after choosing the tree.
Allowing several correct choices prevents arbitrary decisions on ties from
forcing unnecessary branches.

## Sharing functions between regions

[DreamCoder](https://people.csail.mit.edu/asolar/papers/EllisWNSMHCST21.pdf#page=1)
learns reusable program components from solutions to multiple problems. For
ranks, try sharing a formula that recurs in many regions. Count its definition
once, then count every reference and any local parameters.

For example, replacing a 20-byte formula in three regions with a one-byte
reference in each would cost 23 bytes instead of 60, assuming the reader already
knows the dictionary layout. This breaks the independence assumed by the
interval calculation. One practical search is to fix a dictionary, fit the
regions, revise the dictionary using the selected regions and repeat. Compare
complete files after each pass. A formula that saves little in any one region
can be worthwhile across many regions.

## Applying a second function to the errors

In
[Friedman’s least-squares boosting algorithm, Section 4.1](https://www.cmi.ac.in/~madhavan/courses/dmml2026/literature/Friedman-Gradient-Boosting-Machine-2001.pdf#page=7),
each new term fits the errors left by the previous terms.

For ranks, subtract the prediction at each position from the required integer.
Fit a second function to these differences, including the zeros. If the second
function costs 120 bytes and reduces the stored errors by 160 bytes, it saves 40
bytes before any extra instructions. Applying both functions everywhere avoids a
separate choice per entry.

If we apply the second function **only to the mistakes**, we need a rule or a
list of positions telling the reader where those mistakes are. For a list with a
million entries, a plain one-bit mask would cost 125,000 bytes. Compare that
with a compressed list of positions or a function that usually returns zero.
Accept a new term based on the total bytes after coding the remaining errors. A
lower sum of squared errors alone gives no guarantee of savings.

## Combining predictions during decoding

[Koolen and de Rooij](https://arxiv.org/abs/0802.2015) describe weighting
predictors under different assumptions about when the best predictor changes.
[Veness and colleagues](https://arxiv.org/abs/1211.0587) average over partitions
obtained by recursively halving a sequence. Both approaches let the decoder
account for uncertainty about where a change occurs.

For sequential decoding, give each predictor a probability distribution over
ranks. Combine the distributions using weights based on earlier decoded ranks.
An arithmetic coder can then encode the actual rank using the combined
distribution. Give every possible rank positive probability and specify the same
arithmetic and updates on both sides. The file needs no explicit sequence of
choices. When two equally weighted predictors are nearly certain of different
ranks, each of the two ranks still costs about one bit in the ideal code.

For direct lookup, test restarting the predictors at block boundaries. Count the
block offsets and any saved predictor state. Smaller blocks limit the work per
lookup but give the predictors fewer earlier entries to learn from.
