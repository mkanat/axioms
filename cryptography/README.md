# Relational Foundations of Cryptography — A Plain-English Guide

The paper starts with a sender who can recognize two objects. How can the sender show one of them to everyone and still keep the message secret? [Relational Foundations of Cryptography](relational_foundations_of_cryptography.md)

The geometry comes from *Relational Foundations of Space*. The rules for how an observer can act when a difference changes come from *Relational Foundations of Observable Time*. Both have plain-English guides. The proof plan lists the claims checked by computer in Lean and the questions that remain open. [Space guide](../space/README.md) · [Observable time guide](../time/README.md) · [Lean proof plan](lean/PROOF_PLAN.md)

---

## Summary

Modern cryptography usually starts with numbers, computer bits, and probability already built in. This paper starts with an observer who can create things and compare them. It asks what else two observers need to keep a message secret. [Base axioms](../README.md)

* **A single output can leave both messages possible.** The sender and receiver privately agree whether to show the chosen object or the other one. Someone who sees only the object shown can explain it either way.
* **Simple geometric scrambling can be undone.** For a whole chain of slides, rotations, zooms, or flat slants, knowing where the three corners of a triangle went lets you undo the chain. On a line, the paper also shows when a “higher or lower?” search works.
* **Reversible scrambling on circles.** The sender can scramble a pair of points with a compass and straightedge, and the receiver can reverse every round. How much work it takes an outsider to break a reusable cipher remains open.
* **Why use separate spots on a dial?** Some chains bring two different messages so close that a tiny error can confuse them. Suppose each allowed spot has its own patch around it and every round carries allowed spots onto allowed spots. If the error stays within the right patch, snapping back to its spot after every round gives exact recovery.

---

## The Big Question

Almost all modern cryptography starts with a big toolkit already on the table: whole numbers, computer bits (`0` and `1`), probability, clock/remainder arithmetic, and computers that count steps.

This paper asks: **what if you throw all of that away?**

Starting only from the axioms in the [base README](../README.md)—an observer with no space, no time, no energy, and no numbers, who can only create things, tell them apart, compare differences, change differences, and tie changes together with rules—can you still build real cryptography?

### A quick note on "without numbers," messages, and the axioms

* **The observer never uses numbers.** Inside the world being constructed, the observer never counts, measures lengths in centimeters, or writes down coordinates. Whenever the paper uses algebra or calculus in its proofs, it explicitly treats them as an *outside analyst's ruler* for studying what the number-free observer built.
* **What is a "message" without an alphabet?** Because there are no letters or numbers here, a "message" (called a **plaintext** in cryptography) is simply a chosen creation—or later, a chosen point in space. The scrambled public result is called the **ciphertext**. Keeping a message secret means hiding *which* creation or position was chosen, as well as how different messages relate to one another (like whether two messages are equal, or which two are closer together).
* **Why the papers number seven axioms.** The space paper spells out the first four base axioms as five. It distinguishes comparing existing differences from choosing how new differences rank when an object is created. Axiom 6 lets the observer change a difference. Axiom 7 lets the observer set a rule for its own actions. For example, when a clock hand returns to its starting position, the observer can automatically create a mark. [Space guide](../space/README.md) · [Observable time guide](../time/README.md)

---

## Act 1: The Smallest Possible Secret (No Space, No Time)

Before building geometry or clocks, the paper asks: **do the axioms by themselves guarantee that secrets exist?**

**No.** Imagine a world where every observer sees every creation and every rule. All seven axioms are satisfied, yet nothing is secret.

So the paper names the first extra assumption needed for secrecy:

> **Postulate E (private rules).** The sender and receiver know which rule they privately chose from a public menu. An outsider knows the menu. Before seeing an output, the outsider considers every message possible with every choice.

### Form 0: The Two-Creation Mask

The message is one of two familiar objects, $a$ or $b$. The private choice tells the sender what to show. **Keep** means show the message itself. **Swap** means show the other object. The sender only has to recognize the objects to do this. An automatic device would also need something to trigger it, even when the sender wants to send the same message twice.

| Message (plaintext) | Sender’s instruction | Object shown (ciphertext) |
| :--- | :--- | :--- |
| $a$ | Keep same | $a$ |
| $a$ | Swap | $b$ |
| $b$ | Keep same | $b$ |
| $b$ | Swap | $a$ |

* **Reversible.** The receiver follows the same instruction. Keeping twice or swapping twice gives back the original message.
* **Unconditionally secret (for one use):** Suppose an eavesdropper sees output $a$. Could the message have been $a$ (with "keep same")? Yes. Could it have been $b$ (with "swap")? Also yes. Even with infinite effort, the output rules out *neither* message. This is a number-free, probability-free version of a **one-time pad** (a secret scrambling rule used once and then thrown away).
* **The catch (the Law-Reuse Barrier):** If you reuse the *same* secret rule on two messages, the eavesdropper immediately learns whether the two messages were equal or different (same output means same message; different output means different message).

For the geometric ciphers, everyone can see the same reference triangle. They can also prepare public points in advance, such as the midpoint of a side. This gives them a head start. Every point they can reach using that midpoint was already reachable from the triangle. [Public setup in the paper](relational_foundations_of_cryptography.md#2-relational-foundations-space-and-time)

---

## Act 2: Bounded Effort, Possibilistic Secrecy, and the Collapse Theorem

### Bounded work, attacker access, and "possibilistic" secrecy

The paper adds its second explicit assumption:

> **Postulate B (bounded work).** The evaluator follows the chosen rounds in order. Count one inspection each time it asks whether two differences are equal or whether one is smaller than the other. If it asks another procedure for help, count the inspections that procedure performs too. Someone who finds a shortcut pays for the inspections the shortcut actually uses.

For example, recognizing an object you have already been shown costs **zero inspections**. Checking whether a point lies on a circle costs **one** when you compare its distance from the center with the radius. Both counts make sense even if nobody runs a clock. To display the count, you could arrange for a clock hand to make one full return per inspection and leave a mark on each return. The paper’s experiment explicitly tells the caller how many inspections a call has used. [Inspection cost in the paper](relational_foundations_of_cryptography.md#41-geometric-schedules-and-oracle-query-cost) · [Illustrated example](images/inspection_ruler.svg)

Cryptographers test ciphers against increasingly powerful attackers: a passive eavesdropper who only sees ciphertexts, an attacker who also has a few old plaintext–ciphertext examples, or an interactive attacker who can feed chosen test inputs into the encryption or decryption machine (called **forward queries** and **inverse queries**).

The paper asks which answers are still possible given what the outsider has seen. A confident answer must hold for every explanation that still fits. Two kinds of secrecy matter here.

* **Unconditional secrecy.** Even with unlimited work, both answers to the question being asked remain possible. That is what happens when someone sees a single output of the two-object mask.
* **Bounded-work secrecy.** There is a way to find the answer with finitely many inspections. Can we prove that a given inspection budget is too small to guarantee a correct answer?

### What must a geometric cipher hide? — And why simple chains collapse

Suppose you want to hide which of two messages was closer to a public point. If the ciphertexts always preserve that ordering, the outsider can learn the answer without finding either message. The same question applies to equal distances and to whether one point lies between two others. In the planar examples, “between” refers to the whole constructed plane. Looking only at the few points already on display can give a different answer.

Naturally, you might try chaining many simple geometric moves together—say, 100 rounds of sliding, rotating, zooming, or slanting. The paper's **Collapse Theorem** proves why naive chaining fails completely:

* **Slides, rotations, uniform zooms, and flat slants or stretches.** Imagine knowing where all three corners of a triangle ended up. Those three input–output pairs determine how to undo the whole chain, however long it was. For moves that preserve all distances or scale them all alike, two distinct pairs suffice if you also know whether the move flips the triangle over. Either reconstruction needs zero extra queries.
* **Scrambling along a line.** Suppose the scrambling keeps points in order or exactly reverses their order. Two known input–output pairs tell you which. On a line in the paper’s plane, you can double a segment outward until it brackets the hidden input, then construct its midpoint. If you can ask for the output at any point, each midpoint answer either identifies the input or tells you which half contains it. You can narrow the interval below any chosen positive length. Each answer costs one query, and the comparisons needed to construct the midpoint and answer the query count toward the work. [Collapse theorem](relational_foundations_of_cryptography.md#44-the-collapse-theorem)

These results explain why the paper next tries folding a plane and moving points around circles. Whether its reusable ciphers can hide a relation for a given inspection budget is a further question.

---

## Act 3: Four Geometric Constructions (Forms I–IV)

The paper uses compass-and-straightedge constructions to try four ways of scrambling points in the shared plane.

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
* **Why the receiver can undo the swing.** A point on Circle 1 and its mirror image across the anchor’s diameter can produce the same swing. The receiver still has $x$, because it stayed fixed throughout the round. They can open the compass to the same width and swing **backward** twice.
* **What a round costs.** The paper lists **28 geometric instructions** for the two swings together. Once the points for a swing are ready, one comparison selects the endpoint to use. That gives **two selection inspections** per round. Preparing the points can require further comparisons. The full inspection count per round remains open. [Form III in the paper](relational_foundations_of_cryptography.md#53-form-iii-the-dual-circle-chord-swing-cipher-minimal-reversible-geometric-cipher)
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
| **Form III** (Dual-Circle Chord-Swing) | 2 circles | Yes | Yes (core) | 28 geometric instructions per round. Total inspection cost is open. |
| **Form IV** (Difference-Controlled Modulation) | 3 circles | Yes | Yes (nonce mode) | Mixes a public nonce directly into the secret round anchors |

---

## Act 4: Noise, Stretching, and Why Cryptography Goes Digital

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
* **The Collapse Theorem.** Tracking a triangle suffices to undo a chain of slides, rotations, zooms, or flat slants. On a line in the constructed plane, two distinct known pairs and unrestricted queries let you narrow down an input to any chosen precision if the scrambling preserves or reverses order.
* **Exact reversibility of Forms III and IV.** The receiver can undo both ciphers with a compass and straightedge. In Form IV, holding the secret anchor fixed and changing the public nonce always changes the first round’s anchor.
* **Short-chain weaknesses in Form III:** 1 and 2 rounds leak shared-dial distances, and 3 rounds obey an exact 4-query fingerprint using forward and inverse queries.
* **Exact noise limits and deep collapse in Form III:** Proves the sharp worst-case error growth factor ($\approx 2.41^m$ over $m$ rounds), proves that area-preserving stretching forces noise amplification in reverse, and proves that even when anchors stay safely away from the circle edge, deep chains can crush opposite plaintexts arbitrarily close together.
* **Arbitrary-depth reliability once discretized:** Under a fixed per-round noise limit, shuffling a finite set of markers and actively snapping after every round guarantees exact message recovery at any depth.

### Open questions

* **How much work does breaking a reusable cipher require?** The paper leaves open whether, for Form III or Form IV, a hidden relation can be determined but every correct method must sometimes make many inspections. Adding needless comparisons to the sender’s instructions would tell us little about the best method available to an outsider.
* **Do typical deep chains collapse?** Theorem 6 crafts a special anchor sequence tailored to crush one pair of opposite plaintexts. Whether *typical* anchor sequences also cause collapse (and whether Form IV behaves the same way) is still open.
* **One-way functions with compass and straightedge.** Could the inspections needed to scramble a message grow in proportion to the number of rounds while the work needed to undo it grows exponentially?
* **Curved (hyperbolic) space:** Flat geometry assumes parallel lines never drift apart. What if you relax that rule to saddle-curved (hyperbolic) space, where nearby paths naturally fan out exponentially—could that make geometric scrambling even simpler?

---

## Contents of This Folder

* [relational_foundations_of_cryptography.md](relational_foundations_of_cryptography.md) — The full technical paper with formal definitions, theorems, and proofs.
* [images/](images/) — Vector diagrams illustrating the core geometric constructions in this guide.
* [lean/](lean/) — Computer-checked Lean 4 proofs verifying the paper's claims, and certificates that these claims match standard statements in mathlib.
