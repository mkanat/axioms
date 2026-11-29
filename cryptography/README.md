# Relational Foundations of Cryptography — A Plain-English Guide

This directory contains the paper [**Relational Foundations of Cryptography: Deriving Space, Time, and Secrecy Without Numbers**](relational_foundations_of_cryptography.md) (along with companion Lean 4 formalizations in [lean/](lean/)). The [Lean proof plan](lean/PROOF_PLAN.md) tracks verified results, assumptions, and remaining proofs.

Here is an intuitive, high-level walkthrough of what the paper asks, how it builds cryptography from scratch, what it proves, and what remains open.

---

## The Big Question

Almost all modern cryptography starts with a big toolkit already on the table: integers, bits (`0` and `1`), probability, modular arithmetic, and computers that count steps.

This paper asks: **what if you throw all of that away?**

Starting only from the axioms in the [base README](../README.md)—an observer with no space, no time, no energy, and no numbers, who can only create things, tell them apart, compare differences, change differences, and tie changes together with rules—can you still build real cryptography?

### A quick note on "without numbers" and the axioms

* **The observer never uses numbers.** Inside the world being constructed, the observer never counts, measures lengths in centimeters, or writes down coordinates. When the paper uses algebra or calculus in its proofs, it explicitly treats them as an *outside analyst's ruler* for studying what the number-free observer built.
* **From 6 base axioms to 7 formal ones.** The [base README](../README.md) lists 6 informal axioms. The paper writes these out as 7 formal axioms by making two things explicit:
  1. Knowing *how different* two creations are is purely **comparative**—the observer can tell whether pair $(a, b)$ is less different than pair $(c, d)$, without assigning a number (Axiom 4).
  2. Whenever the observer creates something new, they get to **choose how its new differences rank** against existing differences, as long as the rankings stay self-consistent and don't rewrite old rankings (Axiom 5).

---

## Act 1: The Smallest Possible Secret (No Space, No Time)

Before building geometry or clocks, the paper asks: **do the axioms by themselves guarantee that secrets exist?**

**No.** Imagine a world where every observer sees every creation and every rule. All seven axioms are satisfied, yet nothing is secret.

So the paper names the exact extra ingredient needed for secrecy:

> **Private Rules (Postulate E):** There is a public menu of allowed coupling rules, and two authorized observers secretly agree on *which* rule from the menu is currently active. An outsider knows the menu, just not which rule was picked.

Notice there is no special new substance called a "secret key." The secret *is* simply which rule is turned on.

### Form 0: The Two-Creation Mask

With just **two** distinct creations ($a$ and $b$) and **two** rules on the menu—**"keep it the same"** and **"swap it"**—you already get a working cipher:

| Message | Secret Rule | Public Output |
| :--- | :--- | :--- |
| $a$ | Keep same | $a$ |
| $a$ | Swap | $b$ |
| $b$ | Keep same | $b$ |
| $b$ | Swap | $a$ |

* **Reversible:** Knowing which rule is active, applying it a second time always restores the original message.
* **Unconditionally secret (for one use):** Suppose an eavesdropper sees output $a$. Could the message have been $a$ (with "keep same")? Yes. Could it have been $b$ (with "swap")? Also yes. Even with infinite effort, the output rules out *neither* message. This is a number-free, probability-free version of the **one-time pad**.
* **The catch (the Law-Reuse Barrier):** If you reuse the *same* secret rule on two messages, the eavesdropper immediately learns whether the two messages were equal or different (same output means same message; different output means different message).

To hide richer messages—and to explore reusing a fixed secret rule across multiple messages—we need richer structure: **space** and a way to measure **effort (time)**.

---

## Act 2: Building Space Without Numbers

How do you get flat 2D Euclidean geometry—circles, straight lines, midpoints, parallel lines, and even proportions—when all you can do is compare whether two things are more or less different than two other things?

1. **Disks and circles come for free.** Pick a center $a$ and a boundary point $b$. The "disk" around $a$ reaching $b$ is simply every creation that is no more different from $a$ than $b$ is. The "circle" is every creation *equally* different from $a$ as $b$ is.
2. **Straight lines come from kissing bubbles.** Imagine blowing two bubbles—one centered at $a$ and one centered at $c$—just big enough that both pass through $b$. If $b$ is off to the side, the two bubbles overlap in a lens shape containing lots of points. The *only* time the two bubbles touch at that single point $b$ and nowhere else is when **$b$ lies straight between $a$ and $c$**.
3. **Everything else follows.** Once you have "betweenness" and equal differences, you can define straight segments, lines, midpoints, perpendicular bisectors, and parallel lines. Using parallel lines and similar triangles (Thales's theorem from Euclid), you can even compare ratios and stretch shapes uniformly—**scaling and proportions without arithmetic**.

![Finding a straight line without a ruler via kissing bubbles](images/betweenness_bubbles.svg)

**Keeping the accounting honest:** Comparison rules alone don't force space to be Euclidean. (For example, a world where *every* pair of distinct creations is equally different obeys all the comparison rules, yet has no straight lines or midpoints at all.) So the paper explicitly embeds the observer's constructions inside an ambient flat Euclidean world: starting from a three-point equilateral triangle seed, the observer generates a countable **compass-and-straightedge plane** one intersection at a time. Nothing exists until it is constructed—there is no uncreated continuum of transcendental points sitting around in advance.

---

## Act 3: Building Time, Effort, and the Collapse Theorem

### Time without a clock

How does a timeless observer measure how long a process takes—without numbers?

1. Create a tiny two-state **pendulum** that toggles back and forth between two states.
2. Couple each back-and-forth tick to sliding a **marker** one fixed step outward along a straight ray (like making tally marks along a line).
3. Charge **one tick** for every basic act: checking if two points are equal, comparing two differences, drawing a line or circle, or finding an intersection.

To tell whether Process A took less time than Process B, you don't count ticks—you just check whether Process A's final marker lies **between** the starting point and Process B's marker!

![Measuring time along a witness ray without counting numbers](images/witness_ray_time.svg)

### Bounded work and "possibilistic" secrecy

The paper adds a second explicit assumption (**Postulate B — Bounded Evaluation**): even if you chain many rules together into one big transformation, nobody gets to teleport to the answer in one step. Every step of the chain costs ticks, and querying an encryption box costs the same ticks it takes to run it.

Because there is no probability in this universe, secrecy is framed **possibilistically**: a *sound* attacker is never allowed to guess if rival explanations still fit everything they have observed—if multiple answers remain possible, the attacker must abstain. That splits secrecy into two clean regimes:

* **Unconditional secrecy:** Even with infinite ticks, multiple answers always remain compatible (proved for single-use ciphers).
* **Bounded-work secrecy:** The answer *is* eventually discoverable in finite ticks, so the question is whether every sound attacker with a limited tick budget is forced to abstain.

### What must a geometric cipher hide? — And why simple chains collapse

In a purely relational world, hiding exact distances isn't enough. If a cipher still preserves *which points are closer* or *which point lies between which*, an attacker can zero in on a secret point by repeatedly cutting the search space in half. So a geometric cipher must hide **all** comparative dissimilarity relations (equal distances, closer/farther, and betweenness).

Naturally, you might try chaining many simple geometric moves together—say, 100 rounds of sliding, rotating, stretching, or warping. The paper's **Collapse Theorem** proves why naive chaining fails completely:

* **Slides, rotations, scalings, and affine warps (shears/stretches):** Chaining 10,000 of them together just produces *one* single map of the exact same kind. Given just 2 or 3 known plaintext–ciphertext pairs, an attacker can reconstruct the entire inverse in a fixed handful of compass-and-straightedge steps—**with zero extra queries**, no matter how many rounds you used.
* **Order-preserving warps on a line:** Chaining any number of them stays order-preserving, so an attacker with query access can locate any target rapidly using binary search (repeated midpoint halving).

**Moral of the Collapse Theorem:** To avoid instant collapse, a reusable geometric cipher must leave the linear/order-preserving world by combining incompatible operations—**folding**, **non-linear stretching**, and **wrapping around closed loops**.

---

## Act 4: Four Geometric Constructions (Forms I–IV)

With space, time, and the Collapse Theorem in hand, the paper builds four compass-and-straightedge primitives—each solving a problem left open by the previous one.

### Form I: Parallelogram Displacement (Geometric One-Time Pad)
* **How it works:** Pick a secret shift (a point $k$ relative to a public origin $o$). To encrypt a point $m$, slide it by that same shift by completing the parallelogram. To decrypt, slide back.
* **What it achieves:** **Proved unconditionally secret on a single use**—any plaintext point in the plane could have produced the observed ciphertext via some secret shift.
* **Its limit:** Reuse the same shift on two messages, and the distance and direction between them are preserved identically.

### Form II: Iterated Bisector Folding (One-Way Ambiguity)
* **How it works:** Pick a dividing mirror line and fold the plane in half—points on one side stay put, points on the other side reflect across the crease.
* **What it achieves:** Instantly destroys betweenness and ordering. Folding repeatedly across different lines splits every output into a branching tree of possible pre-images.
* **Its limit:** It is two-to-one, so it **loses information**. Even the authorized receiver who knows the mirror line cannot tell which side of the crease the original point came from. It is a geometric compression/folding primitive, not a reversible cipher.

![Sliding versus folding space: Form I and Form II](images/forms_1_and_2.svg)

### Form III: The Dual-Circle Chord-Swing Cipher (Reversible Geometric Cipher)
This is the centerpiece of the paper: a purely compass-and-straightedge cipher that folds, stretches, wraps around circles, and **still decrypts cleanly** for the insider.

![How one round of the Dual-Circle Chord-Swing Cipher works](images/form3_chord_swing.svg)

* **The setup:** A message is a pair of points $(x, y)$ sitting on two matching public circles—like two dials on a combination lock. The secret chain is a sequence of **off-center anchor points**, strictly inside the disks of the two circles.
* **One round:** Hold $x$ still on the first circle. Open your compass to the chord from $x$ to the secret anchor $k_a$ inside that circle. Carry that chord over to the second circle and swing $y$ forward **twice** by that chord length (a *double swing*, which can sweep nearly all the way around the circle without hitting any boundary).
* **Alternate:** In the next round, hold the new $y$ still, measure its chord to a secret anchor $k_b$ inside the second circle, and double-swing $x$ on the first circle!
* **Why it is 100% reversible:** Because one point stays untouched during each round, the receiver (who knows the anchors) measures the exact same chord and simply swings **backward**! (This is a geometric cousin of a *Feistel network*, the alternating architecture behind many classical block ciphers.) Every round takes an exact, fixed **28 ticks** regardless of the message or anchor.
* **Why it escapes collapse:** Because the anchor is off-center, measuring distance to it naturally folds the circle two-to-one (points symmetric across the anchor's diameter give the same swing), wraps seamlessly around the circle, and the paper proves that chains up to 4 rounds can never collapse to a simple affine map.
* **Why 1, 2, and 3 rounds aren't enough:**
  * *1 or 2 rounds:* Two messages that share the same first dial position $x$ keep the exact same distance between their second dial positions $y_1, y_2$.
  * *3 rounds:* Even though 3 rounds fix that leak, the paper proves a clever **4-query fingerprint** (using forward and inverse queries, exploiting the fact that circle rotations commute) that holds for *every* 3-round chord-swing cipher—so any bijection that breaks this identity can be ruled out immediately. (This mirrors a famous 3-round weakness in standard digital Feistel ciphers.)

### Form IV: Difference-Controlled Modulation (Three Circles + Public Nonce)
Bare Form III is deterministic: encrypt the exact same message twice, and you get the exact same ciphertext. Trying to fix this by just adding a public shift at the end fails (an attacker simply undoes the public shift).

![Steering the secret anchor with a public nonce in Form IV](images/form4_modulation.svg)

* **How it works:** Add a **third circle** and a fresh, non-repeating public point (a *nonce*) placed on it. Before each round swings one dial using another, the third dial dynamically **steers the secret anchor** by replacing it with the **midpoint** between the secret anchor and the transported point from the third circle. Because the midpoint of an interior point and a circle point always stays strictly inside the circle (and off-center), every swing remains valid and fully reversible!
* **What it achieves:** A fresh public nonce changes the active secret anchor right inside Round 1 (and gets mixed across all three circles in subsequent rounds), ensuring identical messages with different nonces produce completely different ciphertexts while staying 100% compass-and-straightedge reversible.

### Summary of the Five Forms

| Construction | Setting | Reversible? | Reusable? | Key Takeaway |
| :--- | :--- | :--- | :--- | :--- |
| **Form 0** (Two-Creation Mask) | Pre-geometric (2 points) | Yes | No | Minimal unconditional single-use secrecy; no space or time needed |
| **Form I** (Parallelogram Displacement) | Flat plane | Yes | No | Geometric one-time pad; reuse leaks exact distances & directions |
| **Form II** (Bisector Folding) | Flat plane | No (2-to-1) | — | Breaks ordering & betweenness, but loses information |
| **Form III** (Dual-Circle Chord-Swing) | 2 circles (torus) | Yes (28 ticks/round) | Yes (core) | Escapes affine collapse; needs $\ge 4$ rounds to pass short-chain tests |
| **Form IV** (Difference-Controlled Modulation) | 3 circles | Yes | Yes (nonce mode) | Feeds a public nonce directly into the active round anchors |

---

## Act 5: Noise, Stretching, and Why Cryptography Goes Digital

Up to this point, the receiver is assumed to operate with perfect geometric precision. What happens in a slightly noisy world, where points can wobble a tiny bit?

Here the paper uncovers a deep geometric tension—and shows how **digital cryptography** naturally arises to solve it:

1. **Well-behaved at fixed depth:** For a Form III cipher of $m$ rounds, the paper proves an **exact, sharp worst-case sensitivity bound**: tiny input differences can grow by at most a factor of $L_m$—the Pell–Lucas numbers ($1, 3, 7, 17, 41, \dots$, growing roughly like $(1 + \sqrt{2})^m$). Remarkably, this bound holds uniformly *no matter how close the anchors get to the edge of the circle*, and extends cleanly when the anchors themselves have small errors.
2. **Stretch forward means amplify noise backward:** Every chord-swing round preserves total area on the two-circle torus. So wherever encryption *stretches* tiny regions in one direction, it must *squeeze* them by the exact opposite factor in the perpendicular direction. When you decrypt, that squeezed direction **stretches back out**—amplifying tiny ciphertext errors!
3. **Antipodal collapse across deep chains:** Even if you force all anchors to stay safely inside a small disk near each circle's center, the paper proves (**Theorem 6**) that there exists a single infinite sequence of anchors that drives two completely opposite (antipodal) plaintexts **arbitrarily close together**. Over enough rounds, an arbitrarily tiny wobble in the ciphertext can decrypt to the opposite side of the circle!
4. **The cure — constructive discretization:** How do you survive noise at *any* depth? Inside the exact same seven axioms, you can designate a finite set of official marker points around a circle, surround each marker with a non-overlapping "catch basin" (decoding arc) wider than the per-round noise, ensure each round cleanly shuffles (permutes) the official markers, and **actively snap** every slightly drifted point back to its basin's marker after each round. Because errors are wiped out before the next round starts, exact recovery is guaranteed at **arbitrary depth**—showing how noise-immune digital symbols emerge naturally inside a purely relational world.

![Continuous area-preserving noise amplification versus discrete active snapping](images/noise_and_snapping.svg)

---

## What Is Proved vs. What Remains Open

One of the paper's core goals is keeping a strict boundary between proved theorems and open conjectures.

### Proved in the paper
* **Pre-geometric single-use secrecy (Form 0)** and **geometric single-use secrecy (Form I)** are unconditionally unrecoverable against ciphertext-only observation.
* **Synthetic Euclidean geometry** (lines, circles, proportions, and order–transport agreement) can be generated finitely from comparative dissimilarity inside an ambient flat Euclidean model where no nonzero difference is infinitely larger than another.
* **The Collapse Theorem:** Chains of isometries, similitudes, affinities, and 1D order-preserving maps collapse to constant-step or binary-search shortcuts.
* **Exact reversibility** of Form III (with a constant 28-tick schedule per round and non-affinity proved through 4 rounds) and Form IV (with injective Round 1 nonce modulation).
* **Short-chain structural leaks** in Form III at 1, 2, and 3 rounds (including the 4-query chosen-inverse fingerprint at 3 rounds).
* **Sharp fixed-depth worst-case sensitivity** $L_m = O((1 + \sqrt{2})^m)$ (the exact Lipschitz constant), local reciprocal area-preserving stretch, and **bounded-margin antipodal collapse** in Form III.
* **Conditional arbitrary-depth exact recovery** in the discrete snapping-permutation regime.

### Open questions
* **Bounded-work security lower bounds:** Proving that *any* reusable geometric cipher (such as 4+ round Form III or nonce-mode Form IV) genuinely forces every sound attacker to do a large amount of work—without cheating by padding dummy steps—remains open. (Just as proving strong lower bounds in standard computational cryptography remains famously hard.)
* **Typical-case collapse:** Theorem 6 builds an anchor sequence specifically tailored to collapse one antipodal pair. Whether collapse also happens for *generic* anchor sequences (and in Form IV) is still open.
* **Synthetic one-way functions:** Can a compass-and-straightedge chain take *linear* ticks forward while forcing *exponential* (iterated-scaling) ticks to invert?
* **Hyperbolic geometry:** What happens if you drop Euclid's parallel postulate? In hyperbolic space, paths naturally diverge exponentially—could that make geometric mixing even simpler?

---

## Contents of This Folder

* [relational_foundations_of_cryptography.md](relational_foundations_of_cryptography.md) — The full technical paper with formal definitions, theorems, and proofs.
* [images/](images/) — Vector diagrams illustrating the core geometric constructions in this guide.
* [lean/](lean/) — Lean 4 formalizations verifying foundational pieces of the framework (comparative dissimilarity and betweenness, finite creation tables, Form 0 masking, countermodels, Eudoxean ratios, and square-root comparisons).
