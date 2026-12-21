# What changes with a third path?

> **[Traditional physics and experiments](../README.md)** · The interference
> calculation assumes how amplitudes combine across alternatives.

[Gravity](../../../README.md) ·
[Matter on different paths](../../topics/paths.md)

_Research notes, December 21, 2026_

[Before a reply](before_a_reply.md) · [Numerical examples](../checks/pair.md)

Suppose we can send the probe along any of three paths. We test every pair of
them. Can all those tests succeed even though **no single record** could give
all the readings together?

Yes. Here is an example with a substantial gap between the two tests.

## Three equally spaced shifts

The source still has two alternatives. Hold it on the first. Adjust the probe so
all three paths are in phase. Say the contrast on every pair is $c$. Hold the
source on the other path. Let the three angles shift by zero, a third of a turn
and two thirds of a turn. Keep the same contrast. Only the differences of those
angles matter.

We could aim for those differences by adjusting the gaps and durations of
exposure to a source. This is a choice of test settings. No gravity experiment
is assumed to have achieved them.

With $c=4/5$, suppose a separate test allows the source to take both paths and
it retains **60 percent contrast**. No reply from the probe can have arrived.
Check each pair by the [two-path limit](before_a_reply.md). The answer is always
the same. Anything up to $\sqrt{3/7}$, about 65.5 percent, is possible for that
pair.

![The limit from all three paths lies below that from any pair. At a probe contrast of 0.8 the bounds are 0.547 and 0.655.](../../figures/three_arms.svg)

Now send the probe through all three paths equally. Recombine them at three
exits. The first exit favors three equal phases. The second favors phases
increasing by one third of a turn. The third favors the reversed sequence. If we
know the three pairwise fringes we can predict the probabilities at these exits.

| Source | First | Second | Third |
| ------ | ----: | -----: | ----: |
| 0      | 13/15 |   1/15 |  1/15 |
| 1      |  1/15 |  13/15 |  1/15 |

For each exit, the contribution to the source overlap can be at most the product
of the two square roots of its probabilities. The three contributions have to
add back up to the same source overlap, since ignoring the probe can't change
it. Thus

$$
V\le \frac{\sqrt{13}+\sqrt{13}+1}{15}=0.5474\ldots
$$

The 60 percent reading is impossible. Even an error of 0.01 in the complex
overlap of every pair would only raise our upper estimate to 0.580. This allows
each of the six off-diagonal terms contributing to an exit to be off by
$0.01/9$. The test assumes that selecting a subset of paths leaves its
interactions unchanged.

## Why these numbers?

For $n$ paths let $\zeta=e^{2\pi i/n}$. For source setting $a=0,1$ let $r_{aj}$
be the record left on path $j$. Our proposed readings are

$$
\langle r_{aj},r_{ak}\rangle=(1-c)\delta_{jk}+c\,\zeta^{a(k-j)}.
$$

For exit $l$ the leftover vector is $u_{al}=\sum_j\zeta^{-jl} r_{aj}/n$. Its
squared length is an exit probability. Summing a geometric progression gives

$$
p_{al}=\frac{1-c}{n}+c\,\delta_{al}.
$$

The same sum gives
$\sum_l\langle u_{0l},u_{1l}\rangle=\sum_j\langle r_{0j},r_{1j}\rangle/n$. Each
term on the right before averaging is the unchanged source overlap. The
resulting bound is

$$
\boxed{V\le \sum_l\sqrt{p_{0l}p_{1l}}=
\frac{2\sqrt{(1-c)(1+(n-1)c)}+(n-2)(1-c)}{n}.}
$$

This is attainable. Give record $r_{aj}$ the components
$\sqrt{p_{al}}\zeta^{jl}$ indexed by $l$. They have exactly the required
overlaps. For rational $c$ this uses just
[finite algebraic records](finite_phases.md). The construction is still possible
with a measurement at the source and an ordinary message. Its purpose is to test
consistency.

## Can a third path do something two paths can't?

Here is a different test. Let the source write one of two distinct labels into a
record. Keep both alternatives coherent. The probe acts on this record according
to the path it takes.

| Probe path | Action on the record                      |
| ---------- | ----------------------------------------- |
| 0          | Leave it alone.                           |
| 1          | Exchange the two labels.                  |
| 2          | Reverse the sign of the second amplitude. |

Each action preserves overlaps. The source still can't tell which path the probe
took. On any two paths the actions reduce to one relative operation, which
[can be simulated by an ordinary message](before_a_reply.md). The exchange and
sign reversal **in the opposite order** give opposite answers. There is no basis
that makes both actions into phase shifts on the same labels.

We can check directly that the three actions together can entangle the bodies.
Start with equal amplitudes on each side. List the paths with probe label first,
then source label, in the order $00,01,10,11,20,21$. The six records are

$$
(1,0),\ (0,1),\ (0,1),\ (1,0),\ (1,0),\ (0,-1).
$$

Form their matrix of overlaps divided by six. Transpose just the source indices
in each two-by-two block. For a product state this would transpose one positive
matrix and leave the other alone. Any mixture of product states would still give
a positive matrix. Here the vector $(-1,0,0,1,1,0)$ has eigenvalue $-1/6$ after
that transpose. No such mixture will do.

This example identifies an assumption that matters. If every path just reads the
same source position and adds a phase, all the operations commute. The last
experiment then fails even with many paths. Giving a signal a second,
incompatible operation is a new physical proposal. Nothing in the inverse-square
law tells us that a probe can perform it.
