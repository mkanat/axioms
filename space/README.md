# Relational Foundations of Space — A Plain-English Guide

This directory contains the paper [**Relational Foundations of Space: Constructive Synthetic Geometry Without Numbers**](relational_foundations_of_space.md), which builds constructive Euclidean geometry from the shared [Lean observer axioms](../lean/ObserverAxioms.lean) (with computer-checked geometry proofs in [../cryptography/lean/](../cryptography/lean/)).

Here is an intuitive, high-level walkthrough of what the paper asks, how flat geometry grows out of pure difference comparisons, and which choices separate Euclidean space from other possible spaces.

---

## Summary

School geometry usually starts with rulers, coordinates, real numbers, and an infinite flat sheet of points already in place. This paper explores how you can build geometry from scratch using only the [base axioms](../README.md)—starting with an observer who has no space, no time, and no numbers, and can only create things, tell them apart, and compare how different pairs of things are.

* **Circles and straight lines come from comparing differences alone.** You don't need a ruler to define a straight line: imagine blowing two bubbles around two points so both reach a third point. The only time the two bubbles kiss at that single point instead of overlapping is when that point sits straight between the other two.
* **The axioms allow many kinds of space—not just flat 2D.** Just being able to compare differences does not force a flat plane. You could just as easily build a world where every distinct pair of things is equally different (no straight lines at all), or a curved or three-dimensional space.
* **Flat 2D space comes from five clear forks in the road.** The paper names each choice that narrows a general comparison space step by step: clean synthetic geometry (**neutral space**), two dimensions (**neutral plane**), flat parallel lines (**Euclidean plane**), no infinitely tiny or huge gaps (**Archimedean Euclidean plane**), and building only points you can reach with compass-and-straightedge steps (**constructible Euclidean plane**).
* **Proportions and zooming work without arithmetic.** Once you have parallel lines, you can compare ratios and stretch or shrink shapes uniformly using only straight lines—no numbers, rulers, or division required.

---

## The Big Question

Almost all modern geometry starts with a huge amount of machinery already on the table: real numbers, $(x, y)$ coordinates, distance formulas, and an uncountably infinite sea of points existing before anyone draws a single line.

This paper asks: **what if you throw all of that away?**

Starting only from the axioms in the [base README](../README.md)—an observer with no space, no time, no energy, and no numbers, who can only create things, tell them apart, compare differences, change differences, and tie changes together with rules—how do circles, straight lines, flat 2D space, and proportions emerge?

### A quick note on "without numbers," the analyst, and the axioms

* **The observer never uses numbers.** Inside the world being constructed, the observer never counts, measures lengths in centimeters, or writes down coordinates. Whenever a proof uses tallies, "mark records," algebra, or $(x, y)$ coordinates to show a consistent choice exists, those tools belong strictly to an *outside analyst* (a separate observer studying what the number-free observer built), not to the observer itself.
* **Nothing exists until it is created.** There is no pre-existing infinite canvas of points sitting around in advance. Points exist only when the observer posits them.
* **From 6 base axioms to 7 formal ones.** The [base README](../README.md) lists 6 informal axioms. The paper writes these out as 7 formal axioms by making two things explicit:
  1. Knowing *how different* two creations are is purely **comparative**—the observer can tell whether pair $(a, b)$ is less different than pair $(c, d)$, or equally different, without assigning a number (Axiom 4).
  2. Whenever the observer creates something new, they get to **choose how its new differences rank** against existing differences, as long as the rankings stay self-consistent and don't rewrite old rankings (Axiom 5).

---

## Part 1: What You Get Before Choosing Any Geometry

Before making *any* assumption about flat planes or dimensions, just having self-consistent difference comparisons already gives you a **comparative dissimilarity space**—and surprisingly much of geometry's vocabulary comes for free:

1. **Disks and circles come for free.** Pick a center $a$ and a boundary point $b$. The "disk" around $a$ reaching $b$ is simply every creation that is no more different from $a$ than $b$ is. The "circle" is every creation *equally* different from $a$ as $b$ is.
2. **Straight lines come from kissing bubbles.** Imagine blowing two bubbles—one centered at $a$ and one centered at $c$—just big enough that both pass through $b$. If $b$ is off to the side, the two bubbles overlap in a lens shape containing lots of points. The *only* time the two bubbles touch at that single point $b$ and nowhere else is when **$b$ lies straight between $a$ and $c$**.
3. **Basic shapes and rulers follow.** Once you have "betweenness" and equal differences, you can define straight lines, segments, rays, dividing lines of points equally far from $a$ and $b$ (perpendicular bisectors), exact **midpoints**, planes, and parallel lines. You can also build any finite self-consistent comparison table one creation at a time—including an equilateral triangle seed or a straight 1D ruler with midpoints.

![Finding a straight line without a ruler via kissing bubbles](images/betweenness_bubbles.svg)

**Keeping the accounting honest:** Comparison rules alone don't automatically force space to be a flat 2D sheet. For example, imagine a world where *every* pair of distinct creations is equally different: it obeys all the comparison rules, yet every bubble swallows the entire world, so two bubbles can never kiss at just one point and there are no straight lines or midpoints at all. Even a four-point world can obey every rule while destroying an earlier "between" relationship!

---

## Part 2: Five Forks in the Road to Flat 2D Space

Because the axioms allow many different kinds of spaces, arriving at flat 2D geometry requires the observer to make a specific sequence of choices when ranking new differences. The paper separates those choices into **five named breakpoints**:

1. **Neutral Space:** Choose rankings that behave like clean synthetic geometry (you can extend segments, compare triangles, and lines/circles cross whenever they pass from inside a disk to outside). This rules out discrete or broken worlds while still leaving dimension, curvature, and scale open.
2. **Neutral Plane:** Choose **two dimensions**—a 2D surface rather than a 1D line or 3D+ space.
3. **Euclidean Plane:** Choose **flatness** (Euclid's parallel rule: through a point off a line, at most one line stays parallel) instead of curved/hyperbolic geometry where parallel lines fan apart.
4. **Archimedean Euclidean Plane:** Choose **comparable scales**—no nonzero difference is infinitely larger or smaller than another (stepping a small segment end-to-end eventually passes any larger segment).
5. **Constructible Euclidean Plane:** To avoid assuming an uncreated infinite continuum, start from a three-point equilateral triangle seed (plus any finite setup) and include only the points you can reach by finite **compass-and-straightedge** intersections (line–line, line–circle, and circle–circle). Nothing exists until it is constructed.

### Proportions and scaling without arithmetic

Once those choices are in place, you get number-free ratios and zooming for free:

* **Stepping along a line (Eudoxean comparison):** Repeatedly copying a segment end-to-end lets you compare multiples of lengths without counting numbers.
* **Zooming with parallel lines (Thalesian proportion and homothety):** Using parallel lines to form similar triangles lets you check whether two ratios are equal and stretch or shrink any shape uniformly—**scaling and proportions without arithmetic**.

---

## What This Paper Proves

* **Geometry's building blocks need no numbers:** Disks, circles, product dissimilarity, metric-free betweenness, lines, bisectors, midpoints, and finite comparison tables (including equilateral seeds and rulers) follow from Axioms 2–5 and comparison consistency alone.
* **Comparison consistency doesn't force Euclidean space:** Explicit finite counterexamples show how non-Euclidean and discrete worlds obey all seven axioms.
* **Coherent Euclidean choices exist and match standard geometry:** Inside an Archimedean Euclidean model, finite compass-and-straightedge constructions from an equilateral seed generate a countable constructible plane $\Pi$ whose primitive difference comparisons agree identically with segment transport and with standard Euclidean distance in an external $\mathbb{R}^2$ view, supporting Eudoxean and Thalesian proportions without numbers.

To see how relational time, bounded effort, and number-free ciphers are built on top of this foundation, see [**Relational Foundations of Cryptography**](../cryptography/README.md).

---

## Contents of This Folder

* [relational_foundations_of_space.md](relational_foundations_of_space.md) — The full technical paper with formal definitions, named breakpoints, propositions, and proofs.
* [figures/](figures/) — Technical vector figures referenced in the paper.
* [images/](images/) — Intuitive diagram illustrating kissing-bubble betweenness in this guide.

## Lean equivalences with mathlib

In the constructible plane of §4.2, Lean proves that the observer’s comparisons agree with familiar Euclidean constructions in mathlib. Coordinates enter the proof when it maps the constructed points into the Euclidean plane. In the theorem statements, `↔` means “if and only if.”

* **Midpoints.** A point $x$ is between $a$ and $b$ and equally different from both exactly when its image is mathlib’s `midpoint ℝ` of their images. A companion proof shows that this midpoint belongs to the constructible plane. [Midpoint equivalence](lean/RelationalSpace/Constructible/PlaneConstructions.lean#L59) · [Midpoint construction](lean/RelationalSpace/Constructible/PlaneConstructions.lean#L40)
* **Betweenness.** Take the closed balls centered at $a$ and $c$ that reach $b$. Their intersection is exactly $\{b\}$ if and only if $b$ lies on the closed segment from $a$ to $c$ in the Euclidean embedding. Mathlib calls this relation `Wbtw`, and it includes the endpoints. [Two-ball definition](lean/RelationalSpace/Comparison/Betweenness.lean#L9) · [Betweenness equivalence](lean/RelationalSpace/Constructible/PlaneBetweenness.lean#L79)
* **Distance comparisons.** The observer judges one pair of points less different than another exactly when mathlib’s `dist` is smaller for the first pair of images. [Distance comparison theorem](lean/RelationalSpace/Constructible/EuclideanPlane.lean#L80)
* **Ratios.** Eudoxus’s test asks whether every comparison of repeated copies gives the same ordering for both pairs of magnitudes. For positive magnitudes in an Archimedean ordered field, Lean proves `SameRatio a b c d ↔ a / b = c / d`. A second theorem connects the observer’s test on constructed segments to this criterion. [Eudoxean equivalence](lean/RelationalSpace/Proportions/Eudoxus.lean#L81) · [Constructed-segment test](lean/RelationalSpace/Proportions/Geometry.lean#L21)

The [space proof guide](lean/PROOF_PLAN.md) indexes the Lean results by section of the paper.
