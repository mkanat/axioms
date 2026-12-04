# Space From Any Triangle

Max Kanat-Alexander

December 4, 2026

## Abstract

You can build space exactly as we experience it (with orientation, dimension,
distance, and scale) from any set of three initial points.

## 1. A Relative Universe

To start off with, we must imagine that there is nothing. No space, nothing to
look at, nowhere to look _from_. Then, we have a single point:

![A single point with no dimension](figures/single_point.svg)

_Figure 1: A single point, with no dimension._

This is not very useful or interesting. We need a second point to start to be
able to reason about anything. When there is no space, what is a “second point?”
The simple definition of a second point is: **A second point is not the first
point.** We don’t know anything about its relationship to the first point except
that they are _different._

![Two points that are not each other](figures/two_points.svg)

_Figure 2: Two points that are not each other._

Specifically, this gives us two rules:

1. **Non-Coincidence:** Any two points that exist in the same universe have a
   difference.
2. **Comparability:** The difference between any two points in the same universe
   can be known.

As an interesting side note, that also gives us a definition of “a universe,”
because two points that _cannot_ be compared would live in different universes.
(And the corollary, “two universes cannot be compared.”)

One could go on happily adding more points to this universe and simply saying
that points simply _are_ different from each other. With no way to distinguish
_how_ different, you would simply have an equality of differences: all
differences are just “these two particles are different.” However, you would not
be able to define space as we experience it in the physical universe that way.
You could express an equilateral triangle in two dimensions, and an equilateral
pyramid in three dimensions, but all additional points would force you into
higher dimensions. That’s a fun thought experiment, but not helpful if our goal
is to describe anything that could actually be built in the physical universe.
There is also very little that is _creatable_ with pure equalities---you can
build exactly _one_ static universe out of any set of points.

Thus, we must be able to ask: _how_ different are two points? This requires at
least three points, which we can refer to as A, B, and C for the sake of
convenience. We can say that A and B have some difference, which we will call
AB. B and C have some difference, which we will call BC.

![Two differences AB and BC where AB is less than BC](figures/two_differences.svg)

_Figure 3: Two differences_

In Figure 3 we see a situation in which B and C are _more_ different than A and
B are. We can say AB < BC, as a shorthand. Since BC > AB and AB < BC say the
same thing, we just picked < arbitrarily. We could also have two differences
that are equal, and could say BC = AB.

Now, remember that we said that _all_ points had to be comparable. So there
_must_ be some AC as well, and it must have some relationship to the comparisons
of AB and BC. We can no longer simply say any difference just “exists,” it must
_always_ have some relationship to other differences that is logically
consistent with those other differences. This gives us our next axiom:

**Ordering:** The differences in a universe can be ranked from most to least in
exactly one way (with ties allowed).

This gives us five possible relationships for our points:

- AB = BC = AC
- AB < BC < AC
- AB = BC < AC
- AB < BC = AC
- BC < AB = AC

If we were to draw those out as triangles, they would be:

![Triangles representing each possible set of inequalities](figures/triangle_inequalities.svg)

_Figure 4: Triangles representing each possible set of inequalities._

However, we don’t really have space yet, we just have relationships. An
intuitive way to think about these relationships is imagining you have three
people, Alice, Bob, and Charlie, and you want to compare their heights. You can
say:

- **AB = BC = AC:** Alice, Bob, and Charlie are all equal heights
- **AB < BC < AC:** Alice is shorter than Bob, and Bob is shorter than Charlie
- **AB = BC < AC:** Alice and Bob are the same height, but shorter than Charlie
- **AB < BC = AC:** Alice is shorter than Bob and Charlie, who are both the same
  height.
- **BC < AB = AC:** Bob is shorter than Alice and Charlie, who are both the same
  height.

![Three height analogy examples for Alice (AB), Bob (BC), and Charlie (AC): AB = BC = AC, AB < BC < AC, and AB = BC < AC](figures/height_analogy.svg)

_Figure 5: Three examples of the height analogy for Alice (AB), Bob (BC), and
Charlie (AC)._

However, knowing Alice is shorter than Bob and Bob is shorter than Charlie does
not tell us whether all three are nearly the same height or Charlie towers over
the other two.

To solve this, we have to build up a series of concepts.

## 2. Relative Comparison of Differences

The first is that if we can observe differences between two points, we can also
observe differences between two or more _differences_. It is hard to describe
this with just two differences. Look back at the two lines in Figure 3. _How_
different are those two differences? We simply know that one is more different
than the other. All we can say is that they have some knowable difference.

We need a new concept from ancient Greek geometry, **Excess:** If AB and BC are
two differences, where BC is more different than AB, then BC - AB is the
difference (or “excess”) between their differences. (If BC = AB, there is no
difference between their differences.)

To really understand this, we need three differences: AB, BC, and AC. If we have
AB < BC < AC, that gives us three possible excesses: BC - AB, AC - BC, and AC -
AB. Note that an excess can also be nothing, because two differences can be
equal, so some of those might logically be 0. With AB < BC < AC, there are three
valid rankings of excesses:

1. BC − AB = AC − BC < AC − AB
2. BC − AB < AC − BC < AC − AB
3. AC − BC < BC − AB < AC − AB

![Three excess rankings for AB < BC < AC shown as points A, B, C on a line](figures/excess_rankings_on_line.svg)

_Figure 6: What each of these excess relationships would look like on an
imaginary line._

The first one gives us an exact 1/3 position for B, closer to A than C. Then we
can see the range of locations that B can be for the other two. Interestingly,
the second one gives us the idea "1/3 of the line between A and the midpoint of
A and C" (which is 1/6 of the line) and the third one gives us the idea of "2/3
of the line between A and the midpoint of A and C" (which is 2/6, or 1/3, of the
line).

So we are starting to be able to get more specific than just "these are more or
less different" and talk more specifically about exactly how they are different.

## 3. Dimension

We now have another problem to tackle if we want to define space.

![Three points A, B, C satisfying AB < BC < AC as (a) a single line or (b) a scalene triangle](figures/collinear_vs_triangle.svg)

_Figure 7: Three points where the relationships are the same whether they are
formed into (a) a single line or (b) a scalene triangle._

With just three relationships, we could have either three collinear points or a
scalene triangle and we wouldn’t be able to describe those two things as being
different. In other words, we cannot differentiate _dimensions._ There are
multiple possible ways to accomplish this.

### 3.1 The Triangle Inequality

The standard solution to this problem is Euclid's **triangle inequality**. From
what we have worked out so far, all we have to say is AC − BC < AB (where AC is
the largest difference) and that forces those three points to represent a
triangle in two dimensions; they can never collapse onto a line.

![The three regimes of AC minus BC compared to AB: greater than leaves a gap, equal collapses to a 1D line, and less than forces a 2D triangle](figures/triangle_inequality_forces_2d.svg)

_Figure 8: Why AC − BC < AB forces three points into two dimensions._

You can extend that to force three dimensions through a more complex set of
rules that we won't get into here other than to note that it is possible and
already a standard, proven mathematical concept. Essentially, the rule is "these
four points cannot all be on the exact same 2D plane."

### 3.2 Equilateral Triangles

Another way you can force 2 dimensions is simply AB = BC = AC, which can't be
represented as a line.

This is actually the simplest basis for forming a universe, which is why most
descriptions of space start with an equilateral triangle like that. It doesn't
require enforcing any other arbitrary rule, you just _get_ two dimensions. It
doesn't even require defining excesses. And then you can describe everything
else about space in terms of those three points.

For 3 dimensions, you just require four points that are all equally distant from
each other (an equilateral tetrahedron). You can then get higher dimensions by
continuing to require equal differences between all the points in a set.

### 3.3 Some Isosceles Triangles

AB = BC < AC can be a line, but AB < BC = AC (and BC < AB = AC) never can.

![Comparison of three isosceles orderings: AB = BC < AC can collapse to a 1D line, while AB < BC = AC and BC < AB = AC force a 2D triangle](figures/isosceles_forces_2d.svg)

_Figure 9: Forced two dimensions from certain orderings._

This creates 2D space in a similar way as an equilateral triangle. You can move
it into 3D as demonstrated in Figure 10.

![Three four-point equality configurations showing one that collapses to 2D and two that force 3D: a tall triangular pyramid and a 3-equality folded rhombus](figures/isosceles_forces_3d.svg)

_Figure 10: 3D translations of isosceles-style equality orderings._

### 3.4 Four-Point Relationships

There is yet another way to force two dimensions without using Excess, the
triangle inequality, or any same-sided triangles, but it requires four points
with particular relationships between them. In particular, any of these
relationship sets force two dimensions:

- **Interior point (`DA < DC < DB < AB < BC < AC`):** Point D is closer to A, B,
  and C than any of them are to each other.
- **Crossing diagonals (`AB < BC < CD < DA < BD < AC`):** Two completely
  separate sets of points (BD and AC) are the two largest.
- **Mirror reflection (`AD = AB` and `CD = BC`, with `D ≠ B`):** Point D has the
  same differences to A and C that B does.

![Three four-point relationships that force two dimensions: an interior point, crossing diagonals, and a mirror reflection](figures/four_point_2d.svg)

_Figure 11: 2D shapes from each of these relationships._

Even if you don't use `=` at all, that leaves you with 30 allowed orderings of
six differences among four points. Only 5 of those orderings can fit on a 1D
line---the other 25 automatically force at least two dimensions using pure `<`
comparisons alone.

There are also orderings that force three dimensions, once you reach five
points.

## 4. Alignment

Our next step is that we need some way to tell if a point P is aligned with A
and C (on the same line with them).

Each of the approaches from Section 3 gives us a different way to test or build
alignment.

### 4.1 Via Excess

If we already have **Excess** (Section 2 and Section 3.1), then a point P is
aligned with A and C whenever one of three excess equalities holds:

- **AC − PC = AP** (P lies straight between A and C)
- **AP − CP = AC** (P lies straight past C)
- **CP − AP = AC** (P lies straight past A)

![Three ways point P can be aligned with A and C via Excess: between A and C, past C, and past A](figures/alignment_via_excess.svg)

_Figure 12: P aligned with A and C via Excess._

There you can start to see that alignment gives us a sort of "left," "between,"
and "right," too.

### 4.2 Via Equilateral Tiling

If we start from an equilateral triangle (`AB = BC = AC`, Section 3.2) and want
to avoid Excess, we can use symmetry instead: in a flat 2D plane, six identical
equilateral triangles fit snugly around a central point C with no gap or overlap
(forming a regular hexagon).

![A regular hexagon made of six equilateral triangles around central point C, with the top three triangles ABC, BCD, and CDC1 highlighted to show straight alignment of A, C, and C1](figures/equilateral_tiling_hexagon.svg)

_Figure 13: A regular hexagon composed of six triangles made out of points. For
those curious, the top half of that hexagon represents the ordering AB = BC =
AC = BD = CD = CC₁ = DC₁ < AD = BC₁ < AC₁._

That means three of them carry you exactly halfway around the center point,
straight across to the opposite side from A, as you can see in Figure 13. And,
as you can see, this means that the points **A, C, and C₁** are automatically
aligned. It takes five points to express it, but it works every time.

![Betweenness along AC via equilateral triangles: Past A has AP = AC < CP, Between A and C has AP = CP < AC, and Past C has AC = CP < AP](figures/equilateral_betweenness.svg)

_Figure 14: Determining left, between, and right with equilateral tiling._

As you can see in Figure 14, this also gives us a sort of left, between, and
right for the fifth point.

This tiling shortcut _only_ works for an equilateral triangle. In an isosceles
or scalene triangle, three identical copies arranged around a single point will
not carry you cleanly halfway around to the exact opposite side.

### 4.3 Via Mirror Reflection (Any Triangle)

To test alignment from _any_ two-dimensional triangle ABC without using Excess,
you can use the **mirror reflection** system from Section 3.4.

Add a fourth point D in the same 2D plane with two equalities:

- AD = AB
- CD = BC

![Mirror reflection of B across AC to point D where AD = AB and CD = BC, with aligned point P satisfying PB = PD](figures/alignment_via_mirror.svg)

_Figure 15: A straight line guaranteed by a mirror image._

A and C are of course aligned, because any two points are aligned with each
other. But as you can see in Figure 15, you can now align a fifth point P with A
and C merely by setting PB = PD.

![Betweenness along AC using mirror reflection PB = PD: Past A has CP largest, Between A and C has AC largest, and Past C has AP largest](figures/mirror_betweenness.svg)

_Figure 16: Determining left, between, and right via mirror reflection._

We can then set left, between, and right via other comparisons, as you can see
in Figure 16.

Note that B and D are the two points that are _not_ A and C, so you need all
four of them to align the fifth point. In fact, without Excess, you always need
at least four points to align a fifth point, in two dimensions. In three
dimensions, you need five points to align a sixth, and so on up the dimensions.

---

## **1.5 Fixing Shapes**

Now that we have dimensions, our next barrier to creating deterministic space is
having fixed shapes.

Up to this point, all we could state about three points A, B, and C was the rank
order of their distances, d(A,C) < d(C,B) < d(A,B). To understand why this
cannot fix a shape, imagine we know that Alice is shorter than Bob and Bob is
shorter than Charlie. This does not tell us whether all three are nearly the
same height or Charlie is _much_ taller than other two.

![][image8]

_Figure 17: Three different scalene triangles that all satisfy d(A,C) < d(C,B) <
d(A,B)._

You can see the same problem with our scalene triangles in Figure 17: they could
be any shape!

We solve this with two components:

1. A reference frame.
2. Comparing proportions.

For a reference frame, we just take any scalene triangle and use its distances
as the basis for the rest of our measurements. In other words, we hold every
relationship in that triangle fixed and all other distances and positions are
defined in terms of the distances in that triangle. This means that in order to
perceive a fixed triangle, we actually need _six_ points: the reference triangle
and three points of the triangle we are viewing.

![][image9]

_Figure 18: A reference triangle and its distance relationships to another
triangle._

That’s the inequality d(C,F) < d(B,E) < d(A,D) < d(D,F) < d(E,F) < d(C,E) <
d(A,B) < d(B,D) < d(D,E) < d(A,C) < d(B,C) < d(C,D).

That gives us the general form of the triangle, but it still leaves “wiggle
room” for each point (there are still multiple triangles that could fit that
inequality).

To fully fix the shape, we need to know the relative proportions of distances,
like AB:AC (the relative proportion of AB to AC), and then we need to be able to
state that two _proportions_ are equal, like DE:AB = EF:BC. Note that this does
not break our statement about absolutes—there are no absolute distances or
absolute positions for particles, still. There are just equivalent relationships
between purely-relative distances. It also does not violate any of our
pre-existing rules around coincidence or totality.

With equivalent proportions, we can finally fix a shape.

![][image10] _Figure 19: A triangle of known shape._

That is d(D,F) < d(C,D) < d(A,C) < d(E,F) < d(A,D) < d(D,E) < d(B,C) < d(B,F) <
d(A,B) < d(B,D) < d(A,E) < d(B,E) with the two proportion equivalences listed in
the figure. Setting two equivalences fixes the _shape_.

![][image10]

_Figure 20: A triangle of known shape and scale_

Setting four fixes the shape and scale.

Setting six fixes the shape, scale, and position. Our inequalities (plus our
totality rules that prevent equilateral triangles) prevent mirror-image flips
around to the other side of the reference triangle.

Thus we have deterministic two-dimensional space.

If we want Euclidean space, we also need to set the Triangle Inequality as a
rule: For any three points A, B, and C where d(A,C) < d(B,C) < d(A,B), d(A,B)

- d(B,C) < d(A,C).

You can get other forms of space by subtracting any of the properties above. It
can be especially interesting to subtract the Triangle Inequality,or each of the
position, scale, or shape properties introduced by proportion equivalences.

[image6]: data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAQQAAACsCAYAAACdMNI9AAAFgElEQVR4Xu3csWoUWwDH4fsKQdBYqaDptDEIKSy0sxC0UMQHsNHOBxAsRIIIYmqLYKUWgggiaKE2FsHG2lKIhSAogmjmZtbM39mTvZorG53Mfh8sO3POWc2sOb9d1M0/FcCaf8oBYHIJAhCCAIQgACEIQAgCEIIAhCAAIQhACAIQggCEIAAhCEAIAhCCAIQgACEIQAgCEIIAhCAAIQhACAIQggCEIHTY1NRUjh8/flydPHmyNfvf2o+rj/fu3duaHa1eV9/ev3+fsdnZ2erJkyetVfSdIHRUs0Hb59evXx8a+/btW47b2mtqb9++HRpbXl5uzX7XzLfvr169uu7Xot8EoaPaQXj58mUx+10ZjdqOHTuqCxcuDI3V2uv27du37nGjgsDkEYSOam/IU6dOtWbWa69tjs+cOZPz+vbixYusaZSPawdGECaTIHRUszkvXrxYvXr1KuP12/jGysrKYM3du3czVm7s9nh5funSpaHz2qNHj4bOmSyC0EEfP37McfsVe2FhYWijjtq0165dG9yXc796XPv3ae6vXLkyci39JQgdNGrzfvr0qTpx4kTGR5mZmclxe2NvZFM3686ePZuxubm56tmzZ61V9J0gACEIQAgCEIIAhCAAIQhACAIQggCEIAAhCEAIAhCCsGYj/99/EtTPw9GjR8vhzjhw4EA5xBgJwpr79++XQxPt4cOH5dBfV34ik/EThFWLi4uD+1u3bhUzk2d+fr6zG+7evXvlEGMmCNX3V5wub4Q/rd54G/2Brn+Sd3GbTxAqb0VH6eJz4c9p8wnCqunp6cH97t27i5nJs9EfqPI3XL58efC1NT/mjfETBCAEAQhBAEIQgBAEIAQBCEGofvxTW1f/ue1P6vLz0Hxthw8fLqcYE0GoBKFx8+bNTj8XXf7a+kIQquFvNLetcWNzCELllaextLSU52H//v3l9F/nz2nzCcKq06dPD77J6vtJ1+UN13xtT58+LacYE0EAQhCAEAQgBAEIQQBCEIAQBCAEAQhBAEIQgBAEIAQBCEEAQhCAEAQgBAEIQQBCEIAQBCAEAQhBAEIQgBAEIAQBCEEAQhCAEAQgBAEIQQBCEIAQBCAEAQhBAEIQgBAEIAQBCEEAQhA66t27d9XU1FTO6+P2+c/8zuOadTt37lw3xuQQhI4qN+OdO3cy3hi1WR88eDByvHxc+es3x+U9k0UQOqrekAsLC4Pj8+fPF7M/1Ovm5uaGzr98+dJa8d309HQ5NKQMgSBMJkHoqG3btuX43LlzrZn1Rr3Sb9++Peflu4FRynW/Wk8/CUJHNZtzZmam+vr169B449ChQ+s2brmx2+Pt43JNc/zmzZuh89qHDx9yTL8JQgfdvn07x+1X7HITLy4u5ri2srJSvX79enD8s8eNUq6bnZ3d0OPoF0EAQhCAEAQgBAEIQQBCEIAQBCAEAQhBAEIQgBAEIAQBCEFY07cP8TQfTNqzZ085tWWVH8Bi/ARhzefPn8uhLa39ace+6OM1dY0grDp+/Pjg/tixY8XM1tW8ki4vL5dTW9bS0lI5xJgJQtXPt6J9fDW9ceNGOcSYCULVz81TX8v8/HzvrunIkSO9uqauEQQgBAEIQQBCEIAQBCAEAQhBWLNr165yaMvr4zUdPHiwHGKMBKHq739Mck38X4JQDX+jPX/+vBe3vl8Tm0MQquEguG2NG5tDEKp+vhV1TfwOQVjTx7+A6+M1+UvFzSUIQAgCEIIAhCAAIQhACAIQggCEIAAhCEAIAhCCAIQgACEIQAgCEIIAhCAAIQhACAIQggCEIAAhCEAIAhCCAIQgACEIQAgCEIIAhCAAIQhACAIQggCEIAAhCEAIAhCCAIQgACEIQAgCEIIAhCAAIQhA/AsBgZmOtjdSiAAAAABJRU5ErkJggg==
[image8]: data:image/png;base64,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
[image9]: data:image/png;base64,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61//evbKEzcsysRfvf5ds1898eTitl2m9RevO9UWzb3vQ59cWm/3+lNPPTW77sZb1pWLU8/48NLtXNjX8fjjv1pcP/Gt/zj7r7vuXdz+3u13zf72789e3BZ/c2SeRx59bH794ss+v/hsnnr66cU8rzxpw+zgY4dqA6nqs3js0C8X11/+2lMW1+361pXlaml7O/IePvzIwfn1iy793PzyHe/54Oz17zhzMa9M26791vz26952xuxjWz579MFHfPWGm2dnH/kenHPhpxZl8hl+4KOfXtwW7vfLJd9DXR/5Hp51/ubFfe56yvN+97Y7FuV6nzuPbCeXbf2P+XXZTsQbTzl7aTt54ynvm23+zBfm1zWQ/vLItvHowaPbl7tceU2nn3vR0QfOjv6AkecoXdaBtG9t/2z7jjt6TVXsjqFqw7RlVfe99s3vXZQ9+NAjR8vecrRM5jl8+KnFdffyHUdqK+5te9315JOH1933s7X/mV/aX+RV13+4+0eL67HdvLa311Tl0YOH5q/rP7//w6VyCXghIX/Lbd+fff1b35s9/fQz8zJ9H05448b55UlvO31++a9f+ErtZyPqAkk+C7dWKtxAEieefPQ57GdWV5Yr+1r0tgTSk4cPryvXH27u42Qn7pbJjwRR9Rnq56zfL5d+D2+6defie2g/V7289kj4KbtOup3ItrHlii/Ot5O/O/X9S/O463/Dt7fPA0m/j3Yed943vPOsxXVh37/SZB1Iz3v+i3pPEmaWbAzu1FTuXtr73vP+j88vv3nzjnX32eWK17/96C9Gt9w+ziW/2KtULdstky+6/FIU9+356aI8pudsvmDQVEeCR17rmzacM79t30P7Pn7jptuWbv/bl74+39EonV+DRFQFkn4W8svdZQNJfk0Lux5aVreeoWzeev3S1Kesil1/va01JLn9td/U0oXbPGbfA6ntu+yy7ffrtp13L92v38Oq91cvHzv0+KJ89wM/mZfZQHJJWdV28u5zNs2vP/PM0cB0m+zsc7rLdcuu/vINi/JSZR1IvlVtKPa6Lau677yPXTq/dJvgVNVy9fLxXz2xbp5V3HndYLPLbluem1Pe+6Gl2/o6vvO9nZXlQnYW8tnsvPNorWrnnffOm+SqdjTu46oCyeXO6wZS1WfuqirLlftapClUazcaSErnq9r563X9HtlyoZ+h/Zxd+viq91fLtAlXmrLrAkm3Ey2r2k5c0iTZNZDqbpeGQHLYjUFv77r/x/Oq9cb3fXT2letvWnmf+0XSDbhpY5RjDNIu3bRMdflV25ZuK7vuSsrdTg2Hfvn4vFyaMeT2m9/1/trH5kCOGcn6v3XjB+aX9953tClSrsuxBvt+f+gTly+OK8ntSz/774t5qnY0cnnGeRfPLzd9auvifneeKm6nBmlqUu7n4XZqmAp9fXLpvi4JJKk9SNOaHB913185ViqXcszor9+wcXGfDSQh98ky3M/Q/X652nwP9XkfevjR2ave9O519+llm+1EjgnJpfwYWRVI0jyv8wo5DnnepssqX0dJCKTMXHX1tbao+I04JXwWWIVtpB6BBAAREUj1CCQAQBIIJABAEggkAEASCCQAQBIIJABAEggkAEASCCQAQBIIJABAEggkAEASCCQAQBL+H9/uVW8exhFcAAAAAElFTkSuQmCC
[image10]: data:image/png;base64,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
