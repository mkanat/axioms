# Relational Foundations of Cryptography — A Plain-English Guide

This directory contains the paper [**Relational Foundations of Cryptography: Deriving Space, Time, and Secrecy Without Numbers**](relational_foundations_of_cryptography.md), along with companion computer-checked proofs in [lean/](lean/) (written in Lean 4, a proof-checking language). The [Lean proof plan](lean/PROOF_PLAN.md) tracks verified results, assumptions, and remaining proofs.

Here is an intuitive, high-level walkthrough of what the paper asks, how it builds cryptography from scratch, what it proves, and what remains open.

---

## Summary

Modern cryptography usually starts with numbers, computer bits, and probability already built in. This paper explores how much of cryptography you can rebuild from the [base axioms](../README.md) alone—using only creations, difference comparisons, and rules linking changes together.

* **Secrecy needs only a privately chosen rule.** Once two parties secretly agree on *which* rule from a public menu is turned on, just two objects and two rules already give an unbreakable single-use code.
* **Simple geometric scrambling collapses.** Stacking thousands of slides, rotations, zooms, or flat slants can still be undone from just two or three examples—and any scrambling along a line that keeps points in order can be tracked down quickly like a "higher-or-lower" guessing game.
* **Reversible ciphers need folding and wrapping.** The paper demonstrates that you can build a reusable, reversible cipher using only compass-and-straightedge steps on circles (though proving it is genuinely hard to crack remains an open problem).
* **Why cryptography goes digital.** If messages can sit smoothly anywhere on a circle, running many rounds of scrambling magnifies tiny measurement errors so much that decryption can land on a completely wrong message. To stop errors from piling up, you have to limit messages to separate fixed spots—like notches on a dial—and click back into the notch to erase small errors after every round.

---

## The Big Question

Almost all modern cryptography starts with a big toolkit already on the table: whole numbers, computer bits (`0` and `1`), probability, clock/remainder arithmetic, and computers that count steps.

This paper asks: **what if you throw all of that away?**

Starting only from the axioms in the [base README](../README.md)—an observer with no space, no time, no energy, and no numbers, who can only create things, tell them apart, compare differences, change differences, and tie changes together with rules—can you still build real cryptography?

### A quick note on "without numbers," messages, and the axioms

* **The observer never uses numbers.** Inside the world being constructed, the observer never counts, measures lengths in centimeters, or writes down coordinates. Whenever the paper uses algebra or calculus in its proofs, it explicitly treats them as an *outside analyst's ruler* for studying what the number-free observer built.
* **What is a "message" without an alphabet?** Because there are no letters or numbers here, a "message" (called a **plaintext** in cryptography) is simply a chosen creation—or later, a chosen point in space. The scrambled public result is called the **ciphertext**. Keeping a message secret means hiding *which* creation or position was chosen, as well as how different messages relate to one another (like whether two messages are equal, or which two are closer together).
* **From 6 base axioms to 7 formal ones.** The [base README](../README.md) lists 6 informal axioms. The paper writes these out as 7 formal axioms by making two things explicit:
  1. Knowing *how different* two creations are is purely **comparative**—the observer can tell whether pair $(a, b)$ is less different than pair $(c, d)$, without assigning a number (Axiom 4).
  2. Whenever the observer creates something new, they get to **choose how its new differences rank** against existing differences, as long as the rankings stay self-consistent and don't rewrite old rankings (Axiom 5).

---

## Act 1: The Smallest Possible Secret (No Space, No Time)

Before building geometry or clocks, the paper asks: **do the axioms by themselves guarantee that secrets exist?**

**No.** Imagine a world where every observer sees every creation and every rule. All seven axioms are satisfied, yet nothing is secret.

So the paper names the first extra assumption needed for secrecy:

> **Extra Assumption 1 — Private Rules** *(called Postulate E in the paper)*: There is a public menu of allowed coupling rules, and two authorized observers secretly agree on *which* rule from the menu is currently active. An outsider knows the menu, just not which rule was picked.

Notice there is no special new substance called a "secret key." The secret *is* simply which rule is turned on.

### Form 0: The Two-Creation Mask

With just **two** distinct creations ($a$ and $b$) and **two** rules on the menu—**"keep it the same"** and **"swap it"**—you already get a working cipher:

| Message (plaintext) | Secret Rule | Public Output (ciphertext) |
| :--- | :--- | :--- |
| $a$ | Keep same | $a$ |
| $a$ | Swap | $b$ |
| $b$ | Keep same | $b$ |
| $b$ | Swap | $a$ |

* **Reversible:** Knowing which rule is active, applying it a second time always restores the original message.
* **Unconditionally secret (for one use):** Suppose an eavesdropper sees output $a$. Could the message have been $a$ (with "keep same")? Yes. Could it have been $b$ (with "swap")? Also yes. Even with infinite effort, the output rules out *neither* message. This is a number-free, probability-free version of a **one-time pad** (a secret scrambling rule used once and then thrown away).
* **The catch (the Law-Reuse Barrier):** If you reuse the *same* secret rule on two messages, the eavesdropper immediately learns whether the two messages were equal or different (same output means same message; different output means different message).

To hide richer messages—and to explore reusing a fixed secret rule across multiple messages—we need richer structure: **space** and a way to measure **effort (time)**.

---

## Act 2: Building Space Without Numbers

How do you get flat 2D geometry—circles, straight lines, midpoints, parallel lines, and even proportions—when all you can do is compare whether two things are more or less different than two other things?

1. **Disks and circles come for free.** Pick a center $a$ and a boundary point $b$. The "disk" around $a$ reaching $b$ is simply every creation that is no more different from $a$ than $b$ is. The "circle" is every creation *equally* different from $a$ as $b$ is.
2. **Straight lines come from kissing bubbles.** Imagine blowing two bubbles—one centered at $a$ and one centered at $c$—just big enough that both pass through $b$. If $b$ is off to the side, the two bubbles overlap in a lens shape containing lots of points. The *only* time the two bubbles touch at that single point $b$ and nowhere else is when **$b$ lies straight between $a$ and $c$**.
3. **Everything else follows.** Once you have "betweenness" and equal differences, the rest of school geometry snaps into place: every point equally far from $a$ and $b$ forms the straight dividing line (perpendicular bisector) between them, and where it crosses the straight line from $a$ to $b$ is the exact **midpoint**. From perpendiculars you get **parallel lines**, and using parallel lines to form similar triangles lets you compare ratios and stretch shapes uniformly—**scaling and proportions without arithmetic**.

![Finding a straight line without a ruler via kissing bubbles](images/betweenness_bubbles.svg)

**Keeping the accounting honest:** Comparison rules alone don't automatically force space to be a flat 2D sheet. For example, imagine a world where *every* pair of distinct creations is equally different: it obeys all the comparison rules, yet every bubble swallows the entire world, so two bubbles can never kiss at just one point and there are no straight lines or midpoints at all. To get flat geometry, the paper explicitly starts with a three-point equilateral triangle seed inside a flat 2D Euclidean world and lets the observer build new points one **compass-and-straightedge** intersection at a time. Nothing exists until it is constructed—there is no pre-existing infinite sea of unbuilt points sitting around in advance.

---

## Act 3: Building Time, Effort, and the Collapse Theorem

### Time without a clock

How does a timeless observer measure how long a process takes—without numbers?

1. Create a tiny two-state **pendulum** that toggles back and forth between two states ($\alpha$ and $\beta$).
2. Couple each back-and-forth toggle to sliding a **marker** one equal-sized step outward along a straight ray (like making tally marks along a line).
3. Charge **one tick** for every basic act: checking if two points are equal, comparing two differences, drawing a line or circle, or finding an intersection.

To tell whether Process A took less time than Process B, you don't count ticks—you just check whether Process A's final marker lies **between** the starting point and Process B's marker!

![Measuring time along a witness ray without counting numbers](images/witness_ray_time.svg)

### Bounded work, attacker access, and "possibilistic" secrecy

The paper adds its second explicit assumption:

> **Extra Assumption 2 — Bounded Work** *(called Postulate B in the paper)*: Even if you chain many rules together into one big transformation, nobody gets to teleport to the answer in one step. Every step of the chain costs ticks, and running the encryption or decryption machine costs the same ticks for everyone.

Cryptographers test ciphers against increasingly powerful attackers: a passive eavesdropper who only sees ciphertexts, an attacker who also has a few old plaintext–ciphertext examples, or an interactive attacker who can feed chosen test inputs into the encryption or decryption machine (called **forward queries** and **inverse queries**).

Because there is no probability in this universe, secrecy is framed **possibilistically**: a *sound* attacker is never allowed to guess if rival explanations still fit everything they have observed—if multiple answers remain possible, the attacker must abstain. That splits secrecy into two clean regimes:

* **Unconditional secrecy:** Even with infinite ticks, multiple answers always remain compatible (proved for single-use ciphers).
* **Bounded-work secrecy:** The answer *is* eventually discoverable in finite ticks, so the question is whether every sound attacker with a limited tick budget is forced to abstain.

### What must a geometric cipher hide? — And why simple chains collapse

In a purely relational world, hiding exact distances isn't enough. If a cipher still preserves *which points are closer* or *which point lies between which*, an attacker can zero in on a secret point by repeatedly cutting the search space in half. So a geometric cipher must hide **all** difference relations (equal distances, closer/farther, and betweenness).

Naturally, you might try chaining many simple geometric moves together—say, 100 rounds of sliding, rotating, zooming, or slanting. The paper's **Collapse Theorem** proves why naive chaining fails completely:

* **Slides, rotations, uniform zooms, and flat slants/stretches** *(the straight-line-preserving maps—called isometries, similitudes, and affine maps in geometry)*: Chaining 10,000 of them together just produces *one* single map of the exact same kind. Just as knowing where 3 corners of a rubber sheet landed tells you how the whole sheet was stretched, slanted, and turned—no matter how many times it was turned along the way—an attacker given just 2 or 3 known plaintext–ciphertext examples can reconstruct the entire inverse in a fixed handful of compass-and-straightedge steps, **with zero extra queries**, no matter how many rounds you used.
* **Order-preserving warps on a line:** Chaining any number of them stays order-preserving, so an attacker who can test inputs can locate any hidden target rapidly by repeatedly cutting the remaining range in half (binary search).

**Moral of the Collapse Theorem:** To avoid instant collapse, a reusable geometric cipher must leave the straight-line, order-preserving world by combining incompatible operations—**folding**, **curved (non-linear) stretching**, and **wrapping around closed loops**.

---

## Act 4: Four Geometric Constructions (Forms I–IV)

With space, time, and the Collapse Theorem in hand, the paper builds four compass-and-straightedge building blocks—each solving a problem left open by the previous one.

### Form I: Parallelogram Displacement (Geometric One-Time Pad)
* **How it works:** Pick a secret shift (a point $k$ relative to a public origin $o$). To encrypt a plaintext point $m$, slide it by that same shift by completing the parallelogram. To decrypt, slide back.
* **What it achieves:** **Proved unconditionally secret on a single use**—any plaintext point on the sheet could have produced the observed ciphertext via some secret shift.
* **Its limit:** Reuse the same shift on two messages, and the distance and direction between them are preserved identically.

### Form II: Iterated Bisector Folding (One-Way Ambiguity)
* **How it works:** Pick a dividing mirror line and fold the plane in half—points on one side stay put, points on the other side reflect across the crease.
* **What it achieves:** Instantly destroys betweenness and ordering. Folding repeatedly across different lines splits every output into a branching tree of many possible original inputs.
* **Its limit:** Because two points land on the same spot, it **loses information**. Even the authorized receiver who knows the mirror line cannot tell which side of the crease the original point came from. It is an information-losing folding step, not a reversible cipher (and not a cryptographic hash either, since anyone who knows the crease can trivially unfold backward to find *some* matching input).

![Sliding versus folding space: Form I and Form II](images/forms_1_and_2.svg)

### Form III: The Dual-Circle Chord-Swing Cipher (Reversible Geometric Cipher)
This is the centerpiece of the paper: a purely compass-and-straightedge cipher that folds, stretches, wraps around circles, and **still decrypts cleanly** for the insider.

![How one round of the Dual-Circle Chord-Swing Cipher works](images/form3_chord_swing.svg)

* **The setup:** A message is a pair of points $(x, y)$ sitting on two matching public circles—like two dials on a combination lock. The secret chain is a sequence of **off-center anchor points**, strictly inside the disks of the two circles.
* **One round:** Hold $x$ still on Circle 1. Open your compass to the straight-line distance (the **chord**) from $x$ to the secret anchor $k_a$ inside Circle 1. Carry that compass width over to Circle 2, put the compass needle on $y$, and see where that width crosses Circle 2 in the forward direction—then do it **a second time** (a *double swing*, which can sweep nearly all the way around Circle 2 without ever hitting a wall).
* **Alternate:** In the next round, hold the new $y'$ still on Circle 2, measure its chord to a secret anchor $k_b$ inside Circle 2, and double-swing $x$ on Circle 1!
* **The magic trick — folding *without* losing reversibility:** Why didn't Form III break decryption the way Form II did? Because the anchor $k_a$ is off-center, measuring distance to it naturally folds Circle 1 two-to-one (a point on one side of the anchor's diameter and its mirror twin on the other side produce the exact same swing). **Yet $x$ stays untouched during the round!** So when decrypting, the receiver never has to guess which mirror twin produced the swing—$x$ is still sitting right there. They simply measure the exact same chord and swing **backward**. Every round takes an exact, fixed **28 ticks** regardless of the message or anchor.
* **Why it escapes collapse:** Each off-center swing bends and folds the circles non-linearly and wraps seamlessly around the loop. The paper proves that chains up to 4 rounds can never collapse into a flat straight-line warp.
* **Why 1, 2, and 3 rounds aren't enough:**
  * *1 or 2 rounds:* Two messages that share the same first dial position $x$ keep the exact same distance between their second dial positions $y_1, y_2$.
  * *3 rounds:* Even though 3 rounds fix that leak, the paper proves a clever **4-query fingerprint**—using up to 3 forward test queries and 1 inverse (decryption) query—that exploits a simple fact about circles: doing rotation A then rotation B gives the exact same result as B then A. That geometric identity holds for *every* 3-round chord-swing cipher, letting an attacker spot and rule out any scrambling rule that doesn't obey it. *(This mirrors a famous 3-round weakness in classical alternating digital ciphers.)*

### Form IV: Difference-Controlled Modulation (Three Circles + Public Nonce)
Bare Form III always produces the exact same ciphertext if you encrypt the exact same message twice. Trying to fix this by just adding a fresh public shift *at the end* fails, because an attacker can simply undo that public shift.

![Steering the secret anchor with a public nonce in Form IV](images/form4_modulation.svg)

* **How it works:** Add a **third circle** holding a fresh, non-repeating public point (called a **nonce**—a "number/value used once"). Before Round 1 swings Dial 2 using Dial 1, copy the nonce's position onto Circle 1 and replace the secret anchor with the **midpoint** between the fixed secret anchor and that copied nonce. Because the midpoint between an inside point and a rim point always stays strictly inside the circle (and off-center), every swing remains valid and fully reversible!
* **Why the attacker can't just undo the public nonce:** Unlike a public shift tacked on at the end, here the public nonce is averaged with a **secret** anchor *before* the curved chord-swing runs—and subsequent rounds mix all three circles together. Without knowing the secret anchor, knowing the public nonce doesn't tell you where the active midpoint landed, yet the authorized receiver can still unwind every round cleanly with compass and straightedge.

### Summary of the Five Forms

| Construction | Setting | Reversible? | Reusable? | Key Takeaway |
| :--- | :--- | :--- | :--- | :--- |
| **Form 0** (Two-Creation Mask) | No space (2 creations) | Yes | No | Minimal unconditional single-use secrecy; no space or time needed |
| **Form I** (Parallelogram Displacement) | Flat plane | Yes | No | Geometric one-time pad; reuse leaks exact distances & directions |
| **Form II** (Bisector Folding) | Flat plane | No (2-to-1) | — | Breaks ordering & betweenness, but loses information |
| **Form III** (Dual-Circle Chord-Swing) | 2 circles | Yes (28 ticks/round) | Yes (core) | Escapes flat collapse; needs $\ge 4$ rounds to pass short-chain tests |
| **Form IV** (Difference-Controlled Modulation) | 3 circles | Yes | Yes (nonce mode) | Mixes a public nonce directly into the secret round anchors |

---

## Act 5: Noise, Stretching, and Why Cryptography Goes Digital

Up to this point, the receiver is assumed to operate with perfect geometric precision. What happens in a slightly noisy world, where points can wobble a tiny bit?

Here the paper uncovers a deep geometric tension—and shows how **digital cryptography** naturally arises to solve it:

1. **Capped at fixed depth—but growing fast with each round:** For a Form III cipher of $m$ rounds, the paper proves an **exact, sharp worst-case error multiplier**: tiny differences in the input can grow by at most $3\times$ in 1 round, $7\times$ in 2 rounds, $17\times$ in 3 rounds, $41\times$ in 4 rounds, and so on (growing by roughly $2.41\times$ per round—specifically $(1 + \sqrt{2})^m$). Remarkably, this cap holds uniformly *no matter how close the anchors get to the edge of the circle*, and extends cleanly when the anchors themselves wobble slightly.
2. **Stretch forward means amplify noise backward:** Every chord-swing round slides circles without changing total area on the two-circle space. So wherever encryption *stretches* tiny regions in one direction, it must *squeeze* them by the exact opposite factor in the perpendicular direction. When you decrypt, that squeezed direction **stretches back out**—blowing up tiny ciphertext wobble!
3. **Deep chains can crush opposite messages together:** At a small fixed number of rounds, point 1 keeps small errors capped. But what if you stack *many* rounds to make the cipher stronger? Even if you force all anchors to stay safely inside a small disk near each circle's center, the paper proves (**Theorem 6**) that there exists a single infinite sequence of anchors that drives two completely opposite plaintexts **arbitrarily close together**. Over enough rounds, an arbitrarily tiny wobble in the ciphertext can decrypt to the opposite side of the circle!
4. **The cure — digital snapping:** How do you survive noise at *any* depth? Inside the exact same seven axioms, you can designate a finite set of official marker points around a circle, surround each marker with a non-overlapping "catch basin" (decoding arc) wider than the per-round noise, ensure each round cleanly shuffles the official markers onto one another, and **actively snap** every slightly drifted point back to its basin's marker after each round. Because errors are wiped out before the next round starts, exact recovery is guaranteed at **any depth**—showing how noise-immune digital symbols emerge naturally inside a purely relational world.

![Continuous area-preserving noise amplification versus discrete active snapping](images/noise_and_snapping.svg)

---

## What Is Proved vs. What Remains Open

One of the paper's core goals is keeping a bright line between what is actually proved and what remains an open question.

### Proved in the paper
* **Single-use secrecy works without numbers or probability:** Both Form 0 (no space or time at all) and Form I (on the flat plane) give unconditional ciphertext-only secrecy for a single message.
* **Flat geometry grows from pure difference comparisons:** Starting from a three-point triangle inside a flat Euclidean model (where no nonzero distance is infinitely bigger than another), compass-and-straightedge constructions generate lines, circles, proportions, and segment comparisons that match primitive dissimilarity.
* **The Collapse Theorem:** Chaining any number of slides, rotations, uniform zooms, or flat slants/stretches collapses into a single map solvable from 2 or 3 examples with zero extra queries; chaining 1D order-preserving warps collapses to binary search.
* **Exact reversibility of Forms III and IV:** Form III decrypts cleanly with compass and straightedge in an exact constant 28 ticks per round (and never collapses to a flat warp through 4 rounds); Form IV stays cleanly reversible while guaranteeing that different public nonces always produce different Round 1 anchors.
* **Short-chain weaknesses in Form III:** 1 and 2 rounds leak shared-dial distances, and 3 rounds obey an exact 4-query fingerprint using forward and inverse queries.
* **Exact noise limits and deep collapse in Form III:** Proves the sharp worst-case error growth factor ($\approx 2.41^m$ over $m$ rounds), proves that area-preserving stretching forces noise amplification in reverse, and proves that even when anchors stay safely away from the circle edge, deep chains can crush opposite plaintexts arbitrarily close together.
* **Arbitrary-depth reliability once discretized:** Under a fixed per-round noise limit, shuffling a finite set of markers and actively snapping after every round guarantees exact message recovery at any depth.

### Open questions
* **Proving reusable ciphers are actually hard to break:** Proving that *any* reusable geometric cipher (like 4+ round Form III or nonce-mode Form IV) genuinely forces every sound attacker to spend a huge number of ticks—without cheating by padding dummy steps—remains open. *(Just as proving strong work lower bounds in standard digital cryptography remains famously open.)*
* **Do typical deep chains collapse?** Theorem 6 crafts a special anchor sequence tailored to crush one pair of opposite plaintexts. Whether *typical* anchor sequences also cause collapse (and whether Form IV behaves the same way) is still open.
* **One-way functions with compass and straightedge:** Can a geometric chain take *linear* ticks forward (one step per round) while forcing *exponential* ticks (doubling over and over) to invert?
* **Curved (hyperbolic) space:** Flat geometry assumes parallel lines never drift apart. What if you relax that rule to saddle-curved (hyperbolic) space, where nearby paths naturally fan out exponentially—could that make geometric scrambling even simpler?

---

## Contents of This Folder

* [relational_foundations_of_cryptography.md](relational_foundations_of_cryptography.md) — The full technical paper with formal definitions, theorems, and proofs.
* [images/](images/) — Vector diagrams illustrating the core geometric constructions in this guide.
* [lean/](lean/) — Computer-checked Lean 4 proofs verifying foundational pieces of the framework (comparing differences and betweenness, building finite comparison tables, Form 0 masking, example worlds showing why extra geometric rules are needed, number-free ratios, and square-root comparisons).
