# When can individual answers settle a question about phrases?

Suppose we know some
[Similarity answers about individual Entities](../../../../../inference.md#discovering-a-particular-answer).
Can they tell us whether $(A,B)$ favors $C$ or $D$ even when $A$ and $B$
disagree? Can they tell us which of two other pairs $(A,B)$ favors?

Yes. We can decide **exactly when** a conclusion follows. The proof uses chains
of individual answers. If the test fails in both directions, we can draw three
universes with precisely the same supplied answers, one for each possible
conclusion.

The drawings use the
[Euclidean representation](../../../../../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem)
in unrestricted finite dimension. Whether a particular measurement on a language
model describes these Collections is a [separate experiment](README.md).

## Four words

In “The math here is actually quite simple.” let $A$ be `quite`, $B$ be
`simple.`, $C$ be `is`, and $D$ be `actually`. The two words disagree. $A$
favors $D$ and $B$ favors $C$.

Write $AB$ for the **squared** distance between $A$ and $B$. Squaring preserves
every individual comparison. Write $M$ for the midpoint of $A$ and $B$.
Expanding the square gives

$$
\|M-C\|^2 = \frac{AC+BC}{2}-\frac{AB}{4}.
$$

The same last term appears for $D$. So $M$ favors $C$ just when $AC+BC < AD+BD$.
Here are four individual answers obtained from Pythia-70M.

$$
BC < AB < AD \qquad AC < CD < BD.
$$

The first chain proves $BC<AD$. The second proves $AC<BD$. Add them and we have
the result. **The pair favors `is`.** Each link is a genuine question about
three words. For instance, $BC<AB$ says that `simple.` favors `is` over `quite`.
The conclusion of that chain compares two disjoint differences, which we could
never ask as one individual Similarity question.

[Agreement](../../../../../../space/space_from_reason_alone.md#29-agreement)
uses the other way of pairing the terms, comparing $AC$ with $AD$ and $BC$ with
$BD$. Here it leaves the question open. The two ways of pairing the terms
exhaust the possibilities, as we prove below.

For a fixed pair and two fixed alternatives, the
[exhaustive test](test_forcing.py) checks all
[3,147 possible individual answer sheets](../../../../../inference.md#the-math-of-four-entities).

| What we can conclude                                   | Sheets |
| ------------------------------------------------------ | -----: |
| Agreement settles it                                   |  2,169 |
| Members disagree but the crossed comparisons settle it |    124 |
| All three answers remain possible                      |    854 |

These are counts of different answer sheets. They give no probabilities for the
answers of an LLM.

## Even a complete Ordering can leave it open

Write $T,Q,B,F$ for the four occurrences in `the quick brown fox`. The
[ordered prediction experiment](gain.md) on SmolLM2-135M gave the order

$$
BF < QB < BT < TF < TQ < QF.
$$

Every neighboring comparison shares a word. Thus the individual questions alone
already tell us this **entire** order. Assign the first five squared distances
$100,101,102,103,104$ in that order. Set the final one to $105$, $106$ or $107$.
All three drawings exist by the bound below.

The sum for `the` is $BT+TQ=206$. The sum for `fox` is $BF+QF$, which is $205$,
$206$ or $207$. The pair can favor either word or give a tie. Even learning the
order of all disjoint differences would add nothing here.

## Three pairs

Let $X=(A,B)$ choose between $Y=(C,D)$ and $Z=(E,F)$. Expand the two squared
distances and multiply their difference by four.

$$
4(\|X-Z\|^2-\|X-Y\|^2)
= AE+AF+BE+BF+CD - (AC+AD+BC+BD+EF).
$$

A positive result favors $Y$. A negative one favors $Z$. This time the distances
**inside the alternatives** enter the answer.

For example, consider these five individual answers.

$$
AE < EF,\quad AF < AD,\quad BE < BC,\quad BF < BD,\quad CD < AC.
$$

Each positive term is smaller than its partner on the negative side. Thus $X$
must favor $Z$. [Five is the minimum](counts.md) for three disjoint pairs when
we can choose the individual answers.

We found all five answers in a model on
[`what data would be required to`](gain.md#three-pairs-in-a-model). The measured
phrase preference went the other way. These five questions suffice to rule out
that interpretation of the three phrases.

## The general test

Take three disjoint groups $X,Y,Z$. Form each by a balanced binary tree of
Collections, so each leaf has equal weight in its group. Write $h$ for the size
of $X$ and $k$ for the common size of $Y$ and $Z$. They may be different powers
of two. An individual has size one.

Write $D_{ij}$ for the squared distance between individuals, $S(X,Z)$ for the
sum of all $hk$ squared distances across two groups and $W(Y)$ for the sum over
unordered pairs within $Y$. Averaging the expansion of $\|x_i-z_j\|^2$ gives the
squared distance of the two means plus the variances within each group. The
variance within $Y$ is $W(Y)/k^2$. The variance within $X$ cancels. Hence

$$
\|X-Z\|^2-\|X-Y\|^2 =
\frac{S(X,Z)-S(X,Y)}{hk}+\frac{W(Y)-W(Z)}{k^2}.
$$

Clear denominators and write repeated terms as separate copies. There are
equally many terms on each side. To determine its sign, the
[algorithm](forcing.py) uses just the supplied individual answers.

1. Use the
   [chains of individual comparisons](../../../compression/tokens/particular.md)
   to find every known inequality or equality between distances.
2. Try to match every negative term to a distinct positive term known to be at
   least as large. Each copy needs its own partner. If successful, any strict
   link forces $Y$. If every link is an equality we have a tie.
3. Try the same test with the two sides exchanged. A strict result now forces
   $Z$.
4. If neither matching exists, all three answers remain possible.

The procedure can use paths through other individuals. An answer it leaves open
could become determined with extra assumptions such as a known dimension or the
actual distances.

## Why a failed matching proves something

Start with any consistent individual answers. To find a matching, give each new
term an unused partner if possible. If its possible partners are taken, try
moving their owners, continuing until a free partner turns up. This search can
rearrange a whole chain of earlier matches.

Suppose it fails. The negative terms visited include the starting term without a
partner. Every possible positive partner belongs to another visited term. Thus
these negative terms have strictly fewer available positive partners than their
number.

Let $U$ contain their distance variables and every distance known to be at least
as large as any of them. It contains more negative than positive copies,
counting multiplicity. Raising every distance in $U$ by the same amount
preserves all the supplied comparisons, including ties.

Here is an explicit construction. For $n$ individuals let $m=\binom n2$. Start
with integer ranks $r_e$ from $0$ through $m-1$ respecting all supplied
comparisons. If each side has $t$ terms, add $J=tm+1$ to the ranks in $U$. The
negative side now wins strictly, since the entire previous difference has
absolute value at most $t(m-1)$.

Can these numbers actually describe a drawing? Add the same constant
$B=(n-1)(J+m)$ to every off-diagonal entry. This cancels from our test. Let $D$
be the resulting symmetric matrix with zeros on the diagonal. For any nonzero
vector $v$ whose entries sum to zero,

$$
v^\mathsf{T}Dv
\leq \big[-B+(n-1)(J+m-1)\big]\|v\|^2 < 0.
$$

The constant term gives $-B\|v\|^2$. For the rest, use
$2|v_i v_j|\leq v_i^2+v_j^2$ on each pair. The same argument works whenever the
smallest squared distance exceeds $(n-1)$ times the spread of the off-diagonal
entries, as in the fox example.

Put the last point at the origin. The matrix $G_{ij}=(D_{in}+D_{jn}-D_{ij})/2$
for $i,j<n$ is positive definite. Indeed, extend any nonzero vector $u$ by one
final coordinate making the sum zero. For this $v$,
$u^\mathsf{T}Gu=-v^\mathsf{T}Dv/2>0$. So $G$ is a Gram matrix of real vectors
with exactly the required squared distances.

If the reverse matching also fails, repeat the construction for the opposite
strict sign. A positive weighted combination of the two matrices makes the
tested difference zero. It preserves every strict comparison and tie and remains
realizable by taking the correspondingly scaled drawings in perpendicular
spaces. This proves completeness and gives
[explicit alternative drawings](forcing.py) whenever the question is open.
