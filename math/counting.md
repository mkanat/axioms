# Can We Count Before We Have Space?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

This entire note is an argument about possible histories. Each history is
finite. In the proof we range over all such histories, with no bound on their
length, and over the possible ways of recording them. No construction asks the
Observer to recover a previous universe. The axioms provide no such record.
[Mathematics from Collections](mathematics_from_creation.md) constructs
arithmetic directly on present individuals without using this comparison.

I show you two different Entities. You ask which one is first.

If I tell you the history of their creation, I can answer. If I give you only
the two anonymous Entities, exchanging them preserves everything you know and
changes the answer. No rule that respects every renaming can pick one of the
two. Yet you can still tell that there are two.

What survived when I took away the history?

## Two ways of comparing histories

Start with the
[first stage of the space formalization](../space/formalized.md#1-the-observer-and-a-stage-of-creation).
There are no individual Entities. Each Creation retains all the old individuals
and introduces one fresh individual. Stop after any finite history. We allow the
names to change at each step. We keep no record of Similarity.

Consider two ways to decide whether two histories agree.

1. **Look at what remains.** Can we pair each final individual on one side with
   exactly one on the other, leaving none over on either side?
2. **Watch what happens.** Take a register with finitely many states. Start it
   in the same state for both histories. Every time an individual is created,
   apply the same fixed update rule. The register receives no other information.
   Do the two histories give the same final state for every such register?

[These tests agree](lean/ReasonProblem/Counting.lean). The Lean theorem is
`matching_iff`. Neither test asks for a numerical label for a stage.

Suppose a pairing exists. Take the last creation on each side. If the two newest
individuals are paired to each other, remove that pair. Otherwise, remove the
newest individuals and pair their former partners to each other. Either way the
earlier stocks match. Repeat back to the empty stock. The registers started
alike and received the same update at every step, so they end alike.

Conversely, given just the first history, we can build one finite register that
recognizes an exact match against _every_ other history. For the empty history,
start in an accepting state and move permanently to a rejecting state on the
first Creation. To extend the history, put one new starting state in front of
the previous register. Its first update goes to the old starting state. This
delays acceptance by exactly one Creation.

For example, the following register recognizes a match to a history that created
A and then B.

| Current state  | After a Creation | Accept now? |
| -------------- | ---------------- | ----------- |
| Start          | Waiting          | No          |
| Waiting        | Match            | No          |
| Match          | Past the match   | Yes         |
| Past the match | Past the match   | No          |

The register can depend on the history we want to recognize. No single finite
register distinguishes all possible counts (`collision`). The proof compares
possibilities. It gives the Observer no extra operation, no free register and no
obligation to run infinitely many tests.

## What is a number here?

Call what the two tests preserve the **count**. Formally we group histories by
the first test. The theorem says that the second test would give precisely the
same groups. This is an instance of the question in
[The Requirements of a Mathematical Problem](the_requirements_of_a_mathematical_problem.md).
If we must be ready to answer any of these register questions, exactly which
distinctions must we retain?

Zero is the count of the empty history. The successor of a count is what we get
by creating one more individual. The pairing argument ensures that the answer is
independent of which history we extend. Zero is never a successor. Equal
successors have equal predecessors.

Where does induction come from? Every history starts empty and is built by
individual steps. A property true at the start and preserved by every step
therefore holds for every count. The requirement that histories be finitely
generated does real work here.

Choose an initial value and an update rule on any space of values. There is
exactly one function of the count that has that initial value at zero and obeys
that rule at every successor (`recursion`). The function retains the entire
count precisely when both of the following hold (`exact_register`).

- No update from a reachable value produces the initial value.
- Updates of different reachable values always give different values.

For example, alternating between light and dark records parity. It loses the
distinction between the empty history and the history that created A and B. It
violates the first condition even though it satisfies the second.

## What is an operation on numbers?

Suppose someone gives us a rule for answering a question about histories. It
defines a function of the count exactly when it gives the same answer for every
pair of matching histories (`descends`). This explains why we can forget the
names when adding and multiplying.

- To add A's count to B's, start with B's count and take a successor for each
  individual in A. This counts the roles in A and B kept separate, even if the
  two groups reuse names (`disjoint`).
- To multiply, start at zero and add B's count for each individual in A. This
  counts the ordered pairs with one member from each group (`pairs`).

An ordered pair here is a role in a mathematical description. Calling it a role
neither creates a new individual nor forms a Collection in the space paper. The
comparison with ordinary natural numbers comes last. The map `standard` is a
bijection preserving zero, successor, addition and multiplication.

## What have we assumed?

[Counting.lean](lean/ReasonProblem/Counting.lean) uses the empty start, fresh
addition and finite generation. It imports no geometry. The separate
[realizability proof](lean/ReasonProblem/CountingSpace.lean) checks that each
history admits a sequence of lawful stages preserving all previous answers,
including those concerning Collections. This is an existence result. It says
nothing about the cost of constructing a particular arrangement.

The question we ask matters. A register that sees only Creation cannot know
whether one individual favors another. For that question the count can be
insufficient. Even for a pair, being different does not make either member the
distinguished one (`no_selection`).

The comparison uses Lean's logic, types, equality, induction on finite histories
and quotients. It explains equality **of counts** and recovers ordinary
arithmetic within that setting. It leaves open how much of the reasoning used to
describe the histories could itself be developed from simpler principles.

## Connections

The pairing criterion has a classical counterpart in
[Hume's Principle and Frege's theorem](https://plato.stanford.edu/entries/frege-theorem/).
Here the objects being grouped are already restricted to finite creation
histories. The recursion property is the familiar one in
[Dedekind's theorem 126](https://sgslogic.net/t20/courses/math140/dedekind-book.pdf#page=48).
The register argument is the single-letter case of
[separating words with finite automata](https://drops.dagstuhl.de/storage/00lipics/lipics-vol003-stacs2009/LIPIcs.STACS.2009.1856/LIPIcs.STACS.2009.1856.pdf#page=3).
What connects these results here is the ability to compare the individual
Entities that remain with the distinctions recoverable from the events that
created them.
