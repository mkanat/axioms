# Can we even decide whether halfway fits?

> **[Traditional physics and experiments](../README.md)** · The halfway test
> uses the weak field formula as an exact allowance. The limit on finite
> comparisons is a separate theorem.

[Gravity](../../../README.md) ·
[The present and finite Changes](../../topics/present.md)

_Research notes, December 21, 2026_

Put a body on one end of a line and a stationary source at the other. Give the
body one tick. Could it go halfway without exceeding the
[allowance for a step](../propagation/six_readings.md)?

We aren't asking the Observer to make it go there. The midpoint is already a
Collection. We just want a yes or no about that one trial.

**In some arrangements even this much fails.** It matters what records the
Observer starts with.

## The trial

Take the distance a signal would travel in one tick as one. Use the weak formula
as an exact proposed decision for this test. If the separation is $r$ and twice
the source strength is $d$, halfway takes $r/2$ of spatial motion. Its spare
amount is

$$
D=1-\frac{r^2}{4}-\frac{d}{r}\left(1+\frac{r^2}{4}\right).
$$

Require yes for positive $D$ and no for negative $D$. At zero let the Rule
choose either. Even give the Observer the exact numerator and denominator of a
positive rational $d$.

Suppose we also gave it the numerator and denominator of $x=r^2$. For $1<r<2$
the whole question could be answered by comparing two rational numbers,

$$
x(4-x)^2\quad\text{and}\quad d^2(4+x)^2.
$$

But having two points at a certain separation and having the **numbers written
down** are different preparations. We can
[recover the numbers](../../axioms/rational_questions.md#what-if-the-observer-made-the-whole-arrangement)
if the Observer began with a single ruler and every creation and Change since
then fixed all the new squared distances uniquely.

## Suppose we have just the points

Keep the material line perpendicular to the clock. Start the first body at the
spatial origin. The only variable is the squared separation $x$. Use the
[clock apparatus](../../../../gravity_from_similarity.md#91-how-to-keep-a-position)
with references and records at fixed rational combinations of the positions and
clock marks.

There is a precise limit here. Suppose one Rule has to work on every separation
in the interval, must finish in finitely many decisions on every allowed
history, and can create or Change one Entity at a time.

> At any **irrational** squared separation the yes or no has to be the same
> throughout some open interval about that separation.

To see why, keep a possible history on either side of our input. The squared
distances at both ends of this bracket can be kept rational at every step. We
can combine the two histories to get a possible history at the input.

![Strict answers narrow a rational bracket about an irrational value. The value remains strictly inside after any finite number of questions.](../../figures/bracket.svg)

If a comparison is strict it stays strict nearby. Narrow the bracket. If it's a
tie at our input it must be a tie at **both** ends. Otherwise a weighted average
of the two rational readings would switch sign at a rational value of $x$.

This also works when the next question depends on earlier answers and the
Observer brings in temporary Entities. See
[how to keep the bracket](../../axioms/rational_questions.md). When this history
ends there is still a nonzero interval giving the same answer.

## Where does halfway stop fitting?

We can choose a source for which the required answer switches at an irrational
$x$. Take any integer $n\ge2$. Set

$$
d=\frac{4n^2-1}{n(4n^2+1)}.
$$

This is a family of test inputs. We chose it because $r=1/n$ is one root of the
equation $D=0$, making the other roots easy to study. Make $n$ as large as you
like to make the field weak on $1<r<2$.

On this interval the sign of $D$ is the opposite of the sign of

$$
K(x)=(4n^2+1)x+8n\sqrt x-4(4n^2-1).
$$

It increases strictly from a negative to a positive value as $x$ goes from 1
to 4. The [algebra](#one-explicit-cutoff) shows its zero $x_*$ is irrational.
The answer must be yes just to the left of $x_*$ and no just to the right. There
is no correct answer at the middle that would also work throughout a
neighborhood.

## One explicit cutoff

For the example above put $r=\sqrt x$. Clearing the positive factors gives

$$
4n(4n^2+1)rD=-(nr-1)K(x).
$$

For $n\ge2$, $K(1)=-12n^2+8n+5<0$, $K(4)=16n+8>0$. At the zero $x_*$,

$$
\left(\frac{4n^2+1}{2}\sqrt{x_*}+2n\right)^2
=(4n^2)^2+4n^2-1.
$$

If $x_*$ were rational, $K(x_*)=0$ would make $\sqrt{x_*}$ rational as well. But
the integer on the right is strictly between the squares of $4n^2$ and $4n^2+1$.
A rational number squaring to an integer has to be an integer. Thus $x_*$ is
irrational.

## What failed?

We tried to take a **first-order** formula all the way to an exact yes or no at
the boundary. The argument rules out doing that from the stated inputs. A small
correction could move the boundary. A different preparation could supply an
algebraic record of the distance. No experiment could establish an irrational
tie with unlimited precision.

This tells us where a derivation from the axioms still needs work. Giving a
formula for an allowance in a drawing hasn't by itself given the Observer the
decisions it would have to make. Supplying more digits when a difference is
small works for every nonzero difference. If we require it to work on every
input, we also need an instruction that finishes at equality.

[Which questions are possible?](../../axioms/rational_questions.md) ·
[One finite approximation and a test with the cylinders](finite_pull.md) ·
[Check the proof in Lean](../../checks/Cut.lean)
