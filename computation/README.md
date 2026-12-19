# Computation

How can the Observer compute using the axioms of
[Space From Reason Alone](../space/space_from_reason_alone.md)?

The [computational models](#computational-models) show how to build a machine.
The [computability papers](#computability) ask which questions a program can
answer and what information it needs.
[Traditional computation research](#traditional-computation-research)
investigates questions that can be stated independently of the space axioms.

## Computational models

### How Little Do We Need to Compute?

[Read the paper](minimal_computation.md) · [PDF](minimal_computation.pdf) ·
[TeX](minimal_computation.tex)

Imagine a computer with two counters. It can add one, subtract one and check for
zero. To double a number, start with that number on the first counter and zero
on the second. Each time you subtract one from the first, add two to the second.
Stop when the first reaches zero.

How far can you take that idea? With the right instructions, these two counters
can
[do anything a Turing machine can do](minimal_computation.md#43-is-this-machine-turing-equivalent).

[Part I](minimal_computation.md#part-i-computing-with-three-individuals) shows
[how to build the counters](minimal_computation.md#6-which-axioms-did-the-work)
from three things the Observer can tell apart. The Observer can group two things
into a **Collection** and use that Collection in another pair. The Observer can
also ask a **Similarity** question. Is A more like B, more like C, or equally
like both? One question of this kind tells us whether a counter is zero.

[Where is the memory?](minimal_computation.md#34-could-another-observer-resume-with-just-a-b-and-c)
The Observer can forget every step taken so far, provided it still knows the
next instruction and which Collections represent the two counts. The two counts
[share four references](minimal_computation.md#23-can-we-use-the-same-x-and-y-for-both-counts).

[Could three references do the same job?](minimal_computation.md#52-what-if-a-comparison-can-choose-every-operation)
Suppose each pair of counts has just one representation. With three references,
no fixed time limit per operation can work for all pairs of counts.

[What if a different Observer takes over after every step?](minimal_computation.md#7-what-if-we-allow-creation)
In [Part II](minimal_computation.md#part-ii-computing-by-creation) the Observer
creates one individual for each step of a Turing machine. Each new individual
records the bit the machine just read. The next Observer can recover where the
computation left off just by comparing the individuals. Nobody has to pass along
the current instruction or point out which individuals to use.

The first machine follows the
[instructions of a Minsky two-counter machine](minimal_computation.md#25-which-machine-have-we-built).
The second
[reads its history with two heads](minimal_computation.md#83-which-machine-have-we-built).
One follows the bits in order while the other keeps track of how far the
simulated tape head has moved.

### Computation on a Line

[Read the paper](computation_on_a_line.md) · [PDF](computation_on_a_line.pdf) ·
[TeX](computation_on_a_line.tex)

[Mathematical formalization](formalized.md) · [PDF](formalized.pdf) ·
[TeX](formalized.tex) · [Lean proofs](lean/README.md#computation-on-a-line)

How do you change **BAD** to **DAD** and keep both words? Give each word its own
point on a line. From the point for **BAD**, two Similarity questions tell you
that the first letter is **B**. Undo the construction that put **B** there and
you find the point for **AD**. Put **D** in front of **AD** and you have
**DAD**. The point for **BAD** is still there.

![Writing a letter with two midpoint decisions.](figures/push.svg)

A program can now consist of instructions like “If the word starts with **B**,
replace that **B** with **D**.” Four rules, one for each letter A, B, C and D,
suffice to
[reverse a word](computation_on_a_line.md#7-moving-a-letter-from-one-word-to-another)
by moving its letters to the front of a second word. The paper shows how the
same kind of rule can run any program.

What if somebody else has to pick up where you left off?
[A Computer on a Line](../computer/) shows how to leave the instructions and
your place in the computation on the line as well.

### Computing with Three Individuals

[Read the paper](reading_and_writing_collections.md) ·
[PDF](reading_and_writing_collections.pdf) ·
[TeX](reading_and_writing_collections.tex) ·
[Lean proofs](lean/README.md#computing-with-three-individuals)

Suppose you have only three things, A, B and C, and you can never add a fourth.
How do you store a word a million letters long?

Use just two letters, A and B. Let the pair (A, B) stand for the empty word. To
add a letter at the front, pair it with the whole word. So (B, (A, B)) means
**B**, and (A, (B, (A, B))) means **AB**. The longer the word, the deeper the
nesting.

What is C for? With only A and B, the Observer cannot ask a single Similarity
question under the space axioms. With C, one question tells the Observer whether
the word starts with **A**, starts with **B**, or is empty. The paper shows how
to read the rest of the word and use this memory to run any program.

## Computability

A program can often check a proposed answer. Can it also find one? These papers
explore that question using a simple programming language introduced in
[What Can an Arithmetic Proof Do?](../math/arithmetic_proofs.md). Every program
in that language finishes on every valid input.

### Finite Evidence and Computation

[Read the paper](finite_evidence_and_computation.md) ·
[PDF](finite_evidence_and_computation.pdf) ·
[TeX](finite_evidence_and_computation.tex) ·
[Lean proofs](lean/README.md#finite-evidence-and-computation)

Can you write a program in this language that takes any program in the same
language, runs it on a given input and returns its answer?

No, but you can get surprisingly close. You can write a program that tries the
calculation up to a limit you supply. If the instructions call for more levels
of calculation than you allowed, it reports that it ran out of room. For every
valid input some limit works. Yet no program in the language can always choose a
large enough limit.

Now allow one more instruction. Try successively larger limits until one works.
That gives us the program we wanted. More generally, allowing a search to
continue until it finds evidence that passes a finite check gives us the full
computing power of a Turing machine.

### How Far Must a Rule Look?

[Read the paper](how_far_must_a_rule_look.md) ·
[PDF](how_far_must_a_rule_look.pdf) · [TeX](how_far_must_a_rule_look.tex) ·
[Lean proofs](lean/README.md#how-far-must-a-rule-look)

Number the entries of a list starting at zero. Read entry zero, then use the
number you find there to choose which entry to return. If you find 1,000, you
need to look as far as entry 1,000. If every entry is either zero or one, the
first two entries always suffice.

What if the rule fills a hundred pages? Given its instructions in the arithmetic
language, we can calculate exactly how many entries at the start of a list of
zeros and ones suffice to determine the answer, even in the worst case. The
paper also shows why being able to run the program and see its answers gives us
less information than reading its instructions.

### Which Programs Name a Number?

[Read the paper](which_programs_name_a_number.md) ·
[PDF](which_programs_name_a_number.pdf) ·
[TeX](which_programs_name_a_number.tex) ·
[Lean proofs](lean/README.md#which-programs-name-a-number)

Suppose a program describes a number by giving you a narrower range each time
you ask for more precision. First it says the number is between 0 and 1. Then it
says between ½ and 1. Then it says between 0 and ⅓. Which number could it
possibly mean?

No number fits the last two ranges. The paper shows how to correct such answers
while leaving every answer of an already consistent program untouched. The
correction works without first deciding whether the program will ever make a
mistake.

That distinction matters. The paper constructs a program that always returns
exactly zero, yet neither of the two arithmetic proof systems studied here can
prove or disprove that its answers agree.

### When Can the Observer Find the Evidence?

[Read the paper](searching_without_a_prepared_table.md) ·
[PDF](searching_without_a_prepared_table.pdf) ·
[TeX](searching_without_a_prepared_table.tex) ·
[Lean proofs](lean/README.md#when-can-the-observer-find-the-evidence)

A test fails four times and succeeds on the fifth try. Was the number of
failures even? Yes. Now suppose we have numbered all computer programs. Will
program number four eventually stop if we give it zero as input?

The same five observations tell us exactly which number both questions are
about. Yet only the first question has a procedure that always gives a yes or no
answer for every possible number of failures. The paper asks when the Observer
can find evidence for a yes, and when it can also recognize a no.

## Traditional Computation Research

### Can a one-dimensional piecewise fractional-linear dynamical system perform universal computation?

**This draft is incomplete. It does not answer the question in its title.**

[Read the draft](piecewise_fractional_linear.md) ·
[PDF](piecewise_fractional_linear.pdf) · [TeX](piecewise_fractional_linear.tex)

Imagine a computer whose entire memory is one fraction between zero and one. A
table tells you how to change it depending on which interval it falls in. Could
a single table run any program, with the starting fraction encoding the program
and its input?

The paper rules out universality for a class of tables. For those tables we can
always tell whether the computer will stop. The proof shows how to run those
tables with one stack. To handle every table, it suffices to add instructions
that multiply or divide the number represented by the stack by fixed primes. The
paper shows what changes even with just the prime 2 and explains what remains
unresolved.

[What if we try to store two counters in one fraction?](piecewise_fractional_linear.md#64-can-one-number-hold-two-counters-in-bounded-time)
Pick a time limit for adding one or subtracting one. If the machine always meets
it, the same pair of counts must sometimes have a hundred different
representations. The same goes for a million, or any limit we choose. The proof
uses what happens when we keep adding and subtracting the same amount.

[What if we store a stack of bits alongside a counter?](piecewise_fractional_linear.md#65-can-we-keep-a-counter-alongside-a-binary-stack)
One fraction can store the stack on its own. Add a counter that we can use
without disturbing the stack, and no fixed time limit works for all pushes, pops
and counter operations, however many representations we allow.

[Two attempts to build a universal machine](piecewise_fractional_linear.md#7-can-we-run-a-two-counter-program)
illustrate the difficulty. In one encoding, adding to either counter is easy,
but testing for zero can destroy the other count. In the second, we can test
both counts and restore the input exactly. Now even adding one requires changing
the stored number to its square or cube.

[Could we put the counts in the positions of two digits?](piecewise_fractional_linear.md#75-could-we-store-one-count-inside-the-other)
On a repeating expansion we can move one digit by reading up to another. But a
fixed list of such loops cannot implement both additions, even if each loop can
run as long as needed. The result covers any rational formula in two powers of
the same rational base.

[Can we prove that a calculation will run forever?](piecewise_fractional_linear.md#9-can-we-always-certify-that-an-orbit-misses-the-target)
One approach is to find a set of numbers that the calculation can never leave
and that excludes its stopping point. The paper shows when a finite automaton
can describe such a set, gives a counterexample where it cannot, and explains
why a universal table would need infinitely many calculations that escape the
test and never meet one another.
