# Which connections are needed after some answers are known?

Here is a lower bound that works for any number of Entities and any finite
initial list of direct comparisons. The additional answers can use arbitrary
nesting. The target can be just the individual Similarity answers.

**Draw a graph on the Entities. For each known comparison draw the shorter edge,
or both edges for a tie. Count isolated Entities as components. If there are $c$
components, at least $c-1$ more answers are necessary.** We assume at least one
comparison is known.

For example, suppose we already know that AB is strictly shorter than **every
other difference in the universe**. Draw only AB. There are $n-1$ components, so
we still need at least $n-2$ further answers. This is attainable. Put A and B
one unit apart and all other Entities successively two units apart beyond B on
the same line. Describe the line by $n-2$ [nested ties](lines.md). Even knowing
every comparison against the shortest difference saved no answers in the best
case.

The bound need not be sharp. Knowing $AB=BC$ on three Entities makes the graph
connected, but one more answer is still needed to learn how AC compares with
them.

## Proof

Write the $k$ additional questions as dot products of two displacement rows.
Start with any realization $X$ giving the supplied answers.

Give everyone in the same component the same additional height. The shorter
difference in every known strict comparison gains nothing, and the longer one
can only grow. In a known tie neither difference changes. For each additional
question select one of its two factors and require that factor to vanish on the
heights. This preserves the additional answers too.

Fix one component's height at zero. With $k<c-1$, every selection leaves at
least one nonconstant height assignment. If any leaves two independent
assignments, two other components can move independently. The fixed Entity can
favor either of their representatives, a contradiction. Thus every selection
must leave exactly one direction up to scale.

Pick a direction $t$ and a known edge AB drawn in the graph. We have $t_A=t_B$
in **every** direction. The
[single-switch argument](../archive/README.md#a-repeated-coordinate-must-split-after-a-single-switch)
now applies. Here are the details for the extra comparisons.

Write $u_i$ for each chosen factor and $v_i$ for the other. For every i with
$v_i t\ne0$, switch just this choice and append its new direction $s^i$ in a
separate perpendicular coordinate. In the enlarged drawing Y, the vectors $u_iY$
for those indices are independent in the new coordinates. Their matrix there is
diagonal since $u_j s^i=0$ for $j\ne i$ and $u_i s^i\ne0$. Otherwise $s^i$ would
belong to the original line, which fails $v_i s^i=0$.

The nonzero vector $Y_A-Y_B$ has zero in every new coordinate. Its projection
$w$ perpendicular to the span of those $u_iY$ is nonzero. Move each Entity j by
$\lambda t_j w$. The additional dot products are unchanged. Each first factor
stays fixed, and every second factor either stays fixed or changes
perpendicularly to the first.

All drawn edges keep their lengths. Every other difference either keeps its
length or grows without bound in both directions of $\lambda$. Thus all the
original comparisons hold for sufficiently large $|\lambda|$. But for any C with
$t_C\ne t_A$, the squared-length difference $CA^2-CB^2$ is affine in $\lambda$
with nonzero slope $2(t_C-t_A)w\cdot(Y_B-Y_A)$. The two signs of a sufficiently
large $\lambda$ give opposite answers. This proves the bound.
