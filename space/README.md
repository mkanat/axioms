# Relational Foundations of Space — A Plain-English Guide

This directory contains the paper [**Relational Foundations of Space: Constructive Synthetic Geometry Without Numbers**](relational_foundations_of_space.md), which builds familiar flat geometry from scratch without numbers or coordinates, starting from the shared [observer rules](../lean/ObserverAxioms.lean) (with computer-checked proofs in [lean/](lean/), written in Lean 4, a proof-checking programming language).

Here is an intuitive, high-level walkthrough of what the paper asks, how shapes and straight lines grow out of pure difference comparisons, and which choices separate ordinary flat 2D space from other possible spaces.

---

## Summary

School geometry usually starts with measuring sticks, $(x, y)$ grids, continuous numbers, and an infinite flat sheet of points already in place. This paper explores how you can build geometry from scratch using only the first four [base axioms](../README.md)—starting with an observer who has no space, no time, and no numbers, and can only create things, tell them apart, and compare how different pairs of things are. In this world, **how different two creations are plays the role of distance.**

* **Circles and straight lines come from comparing differences alone.** Pick a center point and an edge point: the "bubble" around the center is just everything at least as close (no more different) to the center as that edge point is. You don't need a measuring stick to define a straight line—imagine blowing two bubbles around two points so both just reach a third point. The only time the two bubbles kiss at that single point instead of overlapping is when that third point sits straight between the other two.
* **The rules allow many kinds of space—not just flat 2D.** Just being able to compare differences does not force a flat sheet. You could just as easily build a curved surface, a 3D space, or a strange world where every pair of distinct things is equally different (and no straight lines exist at all).
* **Flat 2D space comes from five clear forks in the road.** The paper names each choice that narrows a general comparison space step by step: clean, unbroken shapes (**neutral space**), two dimensions (**neutral plane**), flat space where parallel lines never bend together or drift apart (**Euclidean plane**), no infinitely tiny or infinitely huge gaps (**Archimedean Euclidean plane**), and keeping only points you can actually build step by step with a compass and an unmarked straightedge (**constructible Euclidean plane**).
* **Proportions and zooming work without arithmetic.** Once you have parallel lines, you can compare ratios and stretch or shrink shapes evenly using only straight lines—no numbers, measuring sticks, or division required.

---

## The Big Question

Almost all modern geometry starts with a huge amount of machinery already on the table: continuous numbers (decimals and fractions), $(x, y)$ coordinate grids, distance formulas, and an infinite sea of points already existing before anyone draws a single line.

This paper asks: **what if you throw all of that away?**

Starting only from the first four axioms in the [base README](../README.md)—an observer with no space, no time, no energy, and no numbers, who can only create things, tell them apart, and compare how different pairs of things are—how do circles, straight lines, flat 2D space, and proportions emerge?

### How the rules work (and why "without numbers" is honest)

* **The five static rules used for space.** The [base README](../README.md) lists 6 informal axioms. Static space needs only the first 4 (leaving change and rules linking changes to [time/](../time/README.md), where they become Axioms 6 and 7). The space paper writes those first 4 out carefully as **5 formal axioms**:
  1. **No head start (Axiom 1):** The observer starts with no background space, energy, mass, or clock time.
  2. **Creation (Axiom 2):** The observer can create things—and **nothing exists until it is created**. There is no pre-existing infinite canvas of points sitting around in advance.
  3. **Telling things apart (Axiom 3):** Given any two creations, the observer knows whether they are the same creation or two different ones.
  4. **Comparing differences without numbers (Axiom 4):** Given two pairs of creations, $(a, b)$ and $(c, d)$, the observer can tell whether pair $(a, b)$ is *less different* than pair $(c, d)$, or *equally different*—without ever assigning a number.
  5. **Choosing rankings for new creations (Axiom 5):** Whenever the observer creates something new, they get to choose how its differences from existing creations rank against all existing differences, as long as the rankings stay **self-consistent** and never rewrite old rankings.
* **What "self-consistent" means.** Rankings have to make logical sense: nothing is different from itself; comparing $a$ to $b$ gives the same difference as comparing $b$ to $a$; and rankings can't loop in a circle (if pair 1 is smaller than pair 2, and pair 2 is smaller than pair 3, then pair 1 must be smaller than pair 3).
* **If the observer chooses rankings, what is being proved—and who is the "outside analyst"?** Choosing rankings isn't a free-for-all, because every new creation has to fit cleanly with *all* previous rankings without creating a contradiction. The observer inside this world never counts, uses numbers, or writes down $(x, y)$ coordinates. Whenever a proof in the paper uses tallies, algebra, or $(x, y)$ coordinates to prove that a contradiction-free choice really exists at every step, those tools belong strictly to an **outside analyst** (a separate observer studying what the number-free observer built), never to the observer itself.

---

## Part 1: What You Get Before Choosing Any Geometry

Before making *any* assumption about flat planes or how many dimensions space has, just having self-consistent difference comparisons already gives you what the paper calls a **comparative dissimilarity space**—and surprisingly much of geometry's vocabulary comes for free:

1. **Disks (bubbles) and circles come for free.** Pick a center $a$ and an edge point $b$. Think of the **disk** (or **bubble**) around $a$ reaching $b$ as every creation that is at least as close to $a$ as $b$ is (no more different from $a$ than $b$ is). The **circle** is just its rim—every creation *equally* different from $a$ as $b$ is.
2. **Straight lines come from kissing bubbles.** Imagine blowing two bubbles—one centered at $a$ and one centered at $c$—just big enough that both reach $b$. If $b$ is off to the side, the two bubbles overlap in a lens shape containing lots of points. The *only* time the two bubbles touch at that single point $b$ and nowhere else is when **$b$ lies straight between $a$ and $c$**.
3. **Basic shapes and evenly spaced lines follow.** Once you have "betweenness" and equal differences, you can define straight lines, line segments (the stretch between two endpoints), rays (a half-line starting at one point and heading in one direction), dividing lines of points equally far from $a$ and $b$ (*perpendicular bisectors*), exact **midpoints**, flat sheets (planes), and parallel lines. You can also build any finite self-consistent list of pairwise rankings (a *comparison table*) one creation at a time—including a three-point equilateral triangle to serve as a starting frame (a "seed"), or a straight chain of evenly spaced dots with midpoints (a number-free 1D *ruler* made of points rather than numbered inches).

![Finding a straight line without a ruler via kissing bubbles](images/betweenness_bubbles.svg)

**Why comparison rules alone don't force a flat 2D sheet:** Self-consistent rankings still allow bizarre spaces. For example, imagine a world where *every* pair of distinct creations is equally different: it obeys every consistency rule, yet if every other thing is just as different from $a$ as $b$ is, then $a$'s bubble reaching $b$ automatically catches *every point in the entire world*. Every bubble swallows everything, so two bubbles can never kiss at a single point—meaning there are no straight lines or midpoints at all. Even in a simple three-point world where $b$ sits between $a$ and $c$, adding a fourth point that falls inside *both* bubbles makes the two bubbles share two points instead of kissing at one—wiping out the earlier "between" relationship while still obeying every rule!

---

## Part 2: Five Forks in the Road to Flat 2D Space

Because the five static axioms allow many different kinds of spaces, arriving at ordinary flat 2D geometry requires the observer to make a specific sequence of choices when ranking new differences. The paper separates those choices into **five named forks in the road** (called *breakpoints* in the paper):

1. **Neutral Space (clean, unbroken geometry):** Choose rankings that behave like smooth, well-behaved geometry—you can always extend segments, compare triangles reliably, and any line or circle heading from inside a bubble to outside actually crosses its rim. This rules out broken worlds made of isolated dots with gaps between them, while still leaving the number of dimensions, curvature, and scale open.
2. **Neutral Plane (two dimensions):** Choose **two dimensions**—a 2D surface rather than a 1D line or a 3D (or higher) space.
3. **Euclidean Plane (flatness):** Choose **flat space**—through a point off a line, at most one line stays parallel to it—instead of saddle-curved (*hyperbolic*) geometry where parallel lines fan apart.
4. **Archimedean Euclidean Plane (no infinitely tiny or huge gaps):** Choose **comparable scales**—no difference between two distinct things is infinitely larger or smaller than another, so stepping a small segment end-to-end eventually passes any larger segment.
5. **Constructible Euclidean Plane (only points you can actually build):** To avoid assuming an uncreated infinite canvas of points already exists, start from a three-point equilateral triangle (plus any finite starting setup) and include *only* the points you can reach in finitely many **compass-and-straightedge** steps—drawing lines and circles from existing points and taking where two lines, a line and a circle, or two circles cross. Nothing exists until it is constructed.

### Proportions and zooming without arithmetic

Once those five choices are in place, you get number-free ratios and zooming for free:

* **Comparing ratios by stepping in lockstep** *(Eudoxean comparison)*: To test whether two pairs of segments have the same ratio without ever counting numbers, copy the segments end-to-end in lockstep—one step of the first pair's short segment for each step of the second pair's short segment—and check whether both chains always overtake their partner segments at the exact same stage.
* **Zooming with parallel lines** *(Thalesian proportion and homothety)*: Using parallel lines to form matching (similar) triangles lets you check whether two ratios are equal and stretch or shrink any shape evenly from a center point—**scaling and proportions using straight lines alone**.

---

## What This Paper Proves

* **Geometry's building blocks need no numbers:** Disks, circles, paired product spaces, kissing-bubble betweenness, lines, bisectors, midpoints, and any finite self-consistent comparison table (including equilateral starting triangles and evenly spaced 1D rulers) follow from Axioms 2–5 and comparison consistency alone.
* **Consistency alone doesn't force flat Euclidean space:** Explicit small examples prove that curved spaces and worlds of isolated dots obey all five static axioms just as well.
* **Contradiction-free flat 2D choices exist and match standard geometry:** Starting from an equilateral triangle and taking only finite compass-and-straightedge crossings produces a flat constructible plane (called $\Pi$ in the paper) where the observer's number-free difference comparisons agree identically with copying segments along a line and with ordinary ruler-and-coordinate distance as seen by an outside analyst—while supporting number-free ratios and zooming.

To see how relational clocks and duration comparison are built on top of this foundation (by adding Axioms 6 and 7), see [**Relational Foundations of Time**](../time/README.md); for bounded-work secrecy and number-free ciphers, see [**Relational Foundations of Cryptography**](../cryptography/README.md).

---

## Contents of This Folder

* [relational_foundations_of_space.md](relational_foundations_of_space.md) — The full technical paper with formal definitions, named breakpoints, propositions, and proofs.
* [figures/](figures/) — Technical vector figures referenced in the paper.
* [images/](images/) — Intuitive diagram illustrating kissing-bubble betweenness in this guide.
* [lean/](lean/) — Computer-checked Lean 4 proofs verifying the paper's constructions and theorems.

---

## Computer-Checked Proofs (Lean and mathlib)

How do we know this number-free geometry really matches ordinary school geometry? We checked it with **Lean**—a computer program that mechanically verifies every step of a mathematical proof—against **mathlib**, Lean's standard library of ordinary mathematics. In the constructible plane built in Section 4.2 of the paper, Lean maps each constructed point onto an ordinary flat $(x, y)$ plane and proves that the observer's number-free rules always give the exact same answer as mathlib's standard definitions. *(Below, "if and only if"—written `↔`—means both statements are always true or false together.)*

* **Midpoints.** A point $x$ sits between $a$ and $b$ and is equally different from both *if and only if* its coordinate position is mathlib's ordinary `midpoint ℝ` of $a$ and $b$. A companion proof shows that this midpoint can always be constructed inside our plane. [Midpoint equivalence](lean/RelationalSpace/Constructible/PlaneConstructions.lean#L59) · [Midpoint construction](lean/RelationalSpace/Constructible/PlaneConstructions.lean#L40)
* **Betweenness.** Take the two bubbles (closed disks) centered at $a$ and $c$ that reach $b$. They kiss at the single point $b$ (and nowhere else) *if and only if* $b$ lies on the line segment from $a$ to $c$ in the standard flat plane (mathlib calls this `Wbtw`, short for "weakly between," which includes the endpoints). [Two-ball definition](lean/RelationalSpace/Comparison/Betweenness.lean#L9) · [Betweenness equivalence](lean/RelationalSpace/Constructible/PlaneBetweenness.lean#L79)
* **Distance comparisons.** The observer judges one pair of points less different than another *if and only if* mathlib's standard Euclidean distance (`dist`) is smaller for the first pair. [Distance comparison theorem](lean/RelationalSpace/Constructible/EuclideanPlane.lean#L80)
* **Ratios.** The lockstep stepping test (Eudoxus's test) asks whether comparing repeated copies always gives the same ordering for both pairs of lengths. For positive lengths with no infinitely tiny or huge gaps (an *Archimedean ordered field*), Lean proves `SameRatio a b c d ↔ a / b = c / d`—the number-free test agrees exactly with dividing lengths—and a second theorem links that result directly to the observer's constructed segments. [Eudoxean equivalence](lean/RelationalSpace/Proportions/Eudoxus.lean#L81) · [Constructed-segment test](lean/RelationalSpace/Proportions/Geometry.lean#L21)

The [space proof guide](lean/PROOF_PLAN.md) indexes all of the Lean results by section of the paper.
