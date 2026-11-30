# Relational Foundations of Time — A Plain-English Guide

Imagine a clock with a hand that swings away and comes back. You walk up just as the hand returns. Can you tell this return from the one before it, just by looking at what is there?

This paper builds on the [space paper](../space/README.md), where an observer can create points and compare the distances between them. Here the observer can also make things move and set rules for what happens when they move. There is no outside stopwatch.

## A hand that keeps coming back

Start with three points at the corners of a triangle with equal sides. A fixed mark on one side sets the stops for a hand that swings along another side. Two rules from the [base axioms](../README.md) make the clock possible:

* **Changing distances:** the observer can change how far apart two things are.
* **Automatic rules:** the observer can set a rule for itself ahead of time—when a distance changes in a particular way, the observer automatically makes something new or changes another distance.

First, use a rule to move a point the paper calls the *witness*. On the outward swing, the hand pulls the witness forward. On the way back, the hand pulls a second point the other way. A fixed corner stays halfway between the two points, so this pulls the witness farther forward again. A follower can stay halfway between the corner and the witness throughout. The same eight things make up the clock for as long as it runs.

## Why a moving witness is hard to read

On the third return, try every question you can ask about the distances among those eight things. Which pair is closer together? Are these two distances the same? On the fourth return, **every answer is the same again**, even though the witness has moved farther. Knowing that it moved is different from being able to tell which return you are looking at.

This difficulty applies to any clock built from a fixed handful of things. There are only so many pairs to ask about and only so many ways the answers can come out. Sooner or later two returns look alike. If you want to walk up to the clock and keep telling later returns from earlier ones, there can be no last time the observer makes something new.

## A clock you can read when you arrive

Now give the observer one more rule: **each time the hand comes back to its starting stop, make a new mark.** Put the marks in a straight row, one equal step beyond the last. Starting at the stop makes no mark. Sitting at the stop makes no extra marks. The hand has to leave and come back.

Walk up to this clock and the marks are still there. The latest one is farthest from the start of the row. You can tell which of any two returns came later by looking at their marks. You can do that without counting them and without having watched the hand swing. This clock marks completed swings. Telling every moment *within* a swing apart is still an open question.

## Comparing how much work two tasks take

The paper also asks how much work it takes to answer a question. Each time the observer checks which of two distances is smaller, or checks whether they are equal, that is one tick of work. Recognizing a point it already knows takes no distance check.

Picture two tasks starting at the same place on a ruler and taking one equal step for every check they make. If the first task stops at an earlier mark, it used fewer checks. If they stop at the same mark, they used the same number. The ruler helps us compare the work even if nobody drew it while doing the tasks.

![Two tasks compared on a ruler](images/witness_ray_time.svg)

## Where to read more

* The [time paper](relational_foundations_of_time.md) gives the full argument and the clock construction.
* The [Lean proof guide](lean/PROOF_PLAN.md) points to the computer-checked proofs, including the example of the third and fourth returns.
* The [figures](figures/) illustrate the clock and the ruler. The [cryptography guide](../cryptography/README.md) explains how the companion paper uses the idea of inspection work.
