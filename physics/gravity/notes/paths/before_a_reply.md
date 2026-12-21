# What can the source keep before a reply?

[Gravity](../../README.md) · [Matter on different paths](README.md)

_Research notes, December 21, 2026_

Take [the pair of interferometers](one_pair.md). They let us split each body
along two paths and recombine it. When we change an angle at the recombination,
one exit gets brighter and dimmer. Call the size of that swing divided by the
sum of the maximum and minimum the **contrast**. Zero means a flat line. One
means the exit can go completely dark.

Let A be a source and B a probe. For this experiment we want to read the source
**before the probe can send anything back**. We can record the result of A's
experiment even before we choose what to do at B. We will still allow an earlier
[signal from A](../propagation/one_moving_step.md) to reach B.

Can B read a gravitational phase perfectly and leave A with some contrast? That
might seem easy if the phase is very small.

**Even an arbitrarily small difference can cost A all its contrast.** The key
condition is that B gets perfect contrast for each fixed path of A. With even a
little loss at B, the answer can be very different.

## Give the signal a record

We are adding a physical Rule. Allow a separate amplitude for each history and
each possible state of everything left outside the two paths. Join amplitudes
ending with the same records. Add the squared magnitudes for different,
distinguishable records. This is ordinary quantum interference. It doesn't
follow just from Change or Similarity.

Write the leftover amplitudes as one vector for each pair of paths.

|           | B takes 0 | B takes 1 |
| --------- | --------- | --------- |
| A takes 0 | $m_0$     | $n_0$     |
| A takes 1 | $m_1$     | $n_1$     |

Include any path phase in its vector. Assume the interaction preserves the
population in each path for every input, with no selection of favored results at
the end. All four vectors have length one. They may include many records, even
ones we will never read.

Write $\langle u,v\rangle=\sum_k\overline{u_k}v_k$ for the overlap of two
records. Interfere equally weighted alternatives with records $u,v$ and an extra
angle $a$ at one input. The fraction at an exit is

$$
\frac14\|u+e^{ia}v\|^2
=\frac12\left(1+\operatorname{Re}(e^{ia}\langle u,v\rangle)\right).
$$

The overlap tells us both the contrast and the shift. Distinguishable paths with
disjoint records have zero overlap, even when we ignore those records.

## What the direction of travel requires

Changing B's choice cannot affect any reading of A. The full fringe must stay
the same, including its position. Therefore

$$
\langle m_0,m_1\rangle=\langle n_0,n_1\rangle=t.
$$

Conversely this equality is enough to keep A's local readings unchanged in this
model. When B is ignored its two distinct paths contribute separately, with the
same multiplier on A's interference term. A change to B's readout also leaves
that sum unchanged. We never condition on a later outcome at B.

Write $V=|t|$ for the contrast at A and $w_i=\langle m_i,n_i\rangle$ for what B
measures with A fixed to $i$. Suppose $|w_i|=1$ for each $i$. Then
$n_i=w_i m_i$. The equality above becomes

$$
t=\overline{w_0}w_1 t.
$$

If $w_0\ne w_1$, this forces $t=0$.

## How good can both readings be?

Set $s_i=\sqrt{1-|w_i|^2}$. The exact limit in this model is

$$
\boxed{|w_0-w_1|\,V\ \le\
(s_0+s_1)\sqrt{1-V^2}.}
$$

One overlap, $u=\langle m_0,n_1\rangle$, has to agree with two estimates.

- Project both records onto $n_0$. Their projections contribute $w_0 t$ to $u$.
  The remainders have lengths $s_0$ and $\sqrt{1-V^2}$, so their contribution
  has magnitude at most the product.
- Project both onto $m_1$. This gives $t w_1$ with error at most
  $s_1\sqrt{1-V^2}$.

The separation of the estimates cannot exceed the sum of the two errors.
[Lean checks this calculation](../checks/pair.md) in a complex inner product
space of arbitrary dimension.

For example, let the probe give contrast $c$ for either choice and a difference
$\Omega$ between the two angles. For different readings we have

$$
V^2\le\frac{1-c^2}{1-c^2\cos^2(\Omega/2)}.
$$

A bound on the difference in exit populations at just one angle would miss the
sharp result at $c=1$.

## Reach the limit with two possible messages

Mark $w_0,w_1$ in the unit disk. For distinct points extend the line through
them to the circle. Call the ends $L,R$. Each reading is an average
$w_i=p_i L+(1-p_i)R$. Send the records

$$
m_i=(\sqrt{p_i},\sqrt{1-p_i}),\qquad
n_i=(L\sqrt{p_i},R\sqrt{1-p_i}).
$$

The probe adds one of two phases on its second path. The two source overlaps
agree and attain the limit. To check it, write $p_i=a_i^2$ and $1-p_i=b_i^2$
with nonnegative roots. For $D=|L-R|$,

$$
s_i=D a_i b_i,\qquad V=a_0a_1+b_0b_1,\qquad
\sqrt{1-V^2}=|a_0b_1-a_1b_0|.
$$

Substitute and expand. If the two readings coincide, the same record can be used
on both source paths. Extra unrelated path information can reduce $V$ from its
maximum.

For a [finite example](finite_phases.md) take $L,R=(3\pm4i)/5$ and $p_0=4/5$,
$p_1=1/5$. The probe gets $0.60\pm0.48i$ and the source retains four fifths
contrast. All the coefficients are algebraic. The example needs no infinitely
precise dial.

## What kind of signal was that?

In the last example A could have made an ordinary measurement with two possible
outcomes and sent the answer. Measuring the records in the displayed basis
leaves exactly the same joint statistics on A and B.

In fact **this works for every two-path probe in this one-way model.** The two
lists $m_0,m_1$ and $n_0,n_1$ have the same lengths and overlaps. The map
$m_i\mapsto n_i$ preserves the length of every linear combination, so it is
well-defined even when the two records are dependent. Extend it to a unitary $U$
on their combined span by matching orthonormal bases of the complements. In a
basis of eigenvectors, $U$ only adds a phase to each component.

Now A can measure the component label and send it. For outcome $k$ multiply each
source amplitude by the corresponding component of $m_i$. B adds the angle of
eigenvalue $k$ to its second path. Summing over $k$ reproduces every overlap in
the table. This reproduces the whole operation on the two bodies, including
correlations. It presumes the same two probe paths throughout. Starting with
independent bodies it cannot entangle them.

The last step uses a known
[argument for a single interaction](https://doi.org/10.1103/PhysRevD.97.125002).
See also [signal transmission](https://doi.org/10.1103/PhysRevD.101.036014) and
[a gravitational field calculation](https://doi.org/10.1103/PhysRevD.108.105019).
Here preservation of the path populations and the earlier reading of A put us in
that situation. Our measurement can disturb A. A random phase chosen
independently of A could never give $w_0\ne w_1$. That difference matters in
proposals to test
[measurement disturbance](https://doi.org/10.1103/PhysRevLett.133.180201) and
[conditional phase shifts](https://arxiv.org/abs/2611.12229v3).

## After a reply

Keep A available instead of finishing its experiment. A reversible operation can
copy its path label into a blank two-state record, carry the record to B, apply
a phase depending on both labels, bring the record back and undo the copy using
A. With no other copies left, all four histories again end with the same blank.
We recover [one angle per pair](one_pair.md). The operation cannot restore
fringes already read out at A.

This is an example of how the timing can work. It doesn't supply a physical
mechanism to return every gravitational signal. Two checks matter immediately.
[What if the probe has a third path?](third_path.md)
[Could an atom send out a fresh copy at every mark?](a_fresh_copy.md)
