# Which questions can a finite Rule settle?

[Gravity](../../README.md) · [The present and finite Changes](README.md)

[Halfway](halfway.md) · [Proofs in Lean](../checks/Cut.lean)

Take the one-parameter family in
[the example](halfway.md#suppose-we-have-just-the-points). At the beginning,
every squared distance is a rational affine function $a+bx$ of the squared
material separation $x$. In particular, if two labels differ by $u$ copies of
the material separation and $v$ clock gaps along the two perpendicular
directions, their squared distance is $u^2 x+v^2$. Here $u,v$ are rational.

The Observer may ask new questions, create labels and Change existing ones. Each
operation concerns one individual at a time. The Observer may choose the new
answers by finitely many decisions. Use only actual answers and finite reasoning
about the history available. In particular a request for an impossible placement
cannot serve as a test of whether that placement exists. A request must be
possible on the history where it is made.

We use the
[finite reasoning requirement](../../../../space/formalized.md#6-finite-reasoning-in-a-construction-paper-72-and-3639)
and
[Change](../../../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).
Require the reported answer to be correct on every allowed history. Keep a fixed
unit and allow additional perpendicular directions.

## Make a rational cut

We can compare $x$ to any positive rational $p/q$ with $p,q$ positive integers.
Let $T$ be the new mark, $P$ its predecessor, $A,B$ the bodies and $W$ the
[reflection of $A$ through $T$](../early_rules/equal_shares.md#can-we-ask-every-spatial-question-from-the-new-present).
Use the two perpendicular differences $X=B-A$, $V=P-T$ in the proof drawing.

From $T$, compare the two displacements

$$
(q+1)X+(p-1)V,\qquad
(q-1)X+(p+1)V
$$

after dividing both by one sufficiently large power of two. Their squared
lengths before division differ by

$$
(q+1)^2x+(p-1)^2-(q-1)^2x-(p+1)^2=4(qx-p).
$$

To build the two lists, put in one $B$ and one $W$ for each copy of $X$, one $P$
for each $V$, and fill the remaining places with $T$. This works because
$B+W-2T=B-A$. Pair each list down to one Collection. The distinct
representatives $T,B,P$ work even when $p=1$ or $q=1$. The sign of the answer
therefore gives the requested comparison at the present. We never had to
construct a ruler of length $\sqrt{p/q}$.

## What if the Observer made the whole arrangement?

A positive rational **squared** separation needn't be written down in advance.
List the positive fractions in order of increasing sum of numerator and
denominator. Use the question above for each. If the squared separation is known
to be rational the search ends with a tie. For example, at opposite corners of a
unit square the separation is $\sqrt2$. The test with $p=2$ and $q=1$ succeeds.

There is a natural preparation that gives exactly this promise. Begin with a
single retained ruler as unit. Suppose we make the arrangement in finitely many
stages, one Entity at a time, and each stage forces every new squared distance
uniquely from the preceding arrangement. The
[rational option at each operation](../early_rules/equal_shares.md#why-one-change-always-has-a-rational-option)
must then give the forced answer. By induction all resulting squared distances
are rational. One can allow choices of orientation in unused directions. The
distances alone have to be fixed.

This is a restriction on what the Observer does. The axioms also allow it to
leave distances open. At any given finite stage of the more restrictive
preparation the [halfway comparison](halfway.md#the-trial) works. The
[two-history obstruction](#keep-two-histories) applies when the Rule must cover
an interval of inputs including the others.

It still matters whether we want to _read_ a result or _move_ to it. At
separation $\sqrt2$, an inverse-square step toward the source of length $M/2$ in
gap units would leave squared separation $2-M\sqrt2+M^2/4$. For positive
rational $M$ that number is irrational. Even this restricted preparation cannot
force that exact move on every history. The yes or no about halfway is easier.

## Keep two histories

Here are the ingredients going the other way.

- **A rational option.** When all current squared distances are rational, a
  possible request on one new or changed label has a realization keeping them
  rational. The
  [proof](../early_rules/equal_shares.md#why-one-change-always-has-a-rational-option)
  includes a constraint tangent to the boundary of the available space.
- **Combining histories.** Given two histories taking the same steps with the
  same decisions, use perpendicular drawings with weights $\sqrt{1-t}$ and
  $\sqrt t$. Every squared distance in the result is $(1-t)$ times the first
  squared distance plus $t$ times the second. This works for Collections at any
  depth. See [the construction](finite_decisions.md#put-two-drawings-together)
  including how to align a Change on the fixed points.

Fix an irrational input $x$ strictly between rational $l,h$ in the input
interval. Start a history at $l$ and one at $h$. Combine with $t=(x-l)/(h-l)$.
The result is an allowed starting arrangement for $x$.

Keep these conditions after each decision.

1. The endpoint histories have rational squared distances and follow the same
   decisions. Their combination at $x$ gives the history we have followed so
   far.
2. Every parameter between the endpoints has a corresponding combined history
   following those decisions.

**A creation or Change.** The same requested answers have to be possible at both
endpoints, which are actual allowed histories. Choose a rational option at each.
Combine the new drawings on the unchanged labels as before. All specified ties
and strict answers hold across the interval, since they hold at both ends.
Distinct labels stay distinct. The combined history at $x$ keeps every answer it
already had among unchanged points. We don't have to know those answers to
preserve them.

**A question.** At both ends evaluate the difference between the squared
distances in question. Call the two rational results $u,v$. At the input the
answer is given by the sign of

$$
(h-x)u+(x-l)v.
$$

If this is zero and $u\ne v$, then $x=(lv-hu)/(v-u)$ is rational. That is
impossible. So a tie implies $u=v=0$. In the strict case choose closer rational
endpoints on opposite sides of $x$ where the answer has the same sign. The new
endpoint histories are rational mixtures of the old ones in squared distances.
Interpolating them again at $x$ recovers **all** the old squared distances
there, including the ones never asked about.

A trigger using a specified change of answer can be handled by keeping the
relevant comparison before and after the operation. Arithmetic on already
recorded counts is identical throughout a common path.

This constructs one allowed run at $x$. It must end after some finite number of
steps. There is still an interval about $x$ left at that point. Every member has
**some** allowed run giving that answer, which is enough if every run has to be
correct. We made no uniform bound on the number of decisions.

## One explicit cutoff

In the [halfway example](halfway.md#where-does-halfway-stop-fitting), put
$r=\sqrt x$. Clearing the positive factors gives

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

[Cut.lean](../checks/Cut.lean) verifies the rational test and the tie argument,
local persistence of a terminating run of rational comparisons, the existence
and irrationality of this cutoff for every $n\ge2$, and the contradiction for
any program of such tests. It allows any answer at equality. The two-history
argument for the paper's geometric operations is given above in prose.

[What if we settle for nearby answers?](finite_pull.md) ·
[Reproduce the checks](../checks/cut.md)
