# Finite Evidence and Computation

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Can one program carry out all the programs that we extracted from arithmetic
proofs? We construct a program that checks any proposed depth of execution.
Every successful answer is right and a sufficient depth always exists on a
well-formed numerical program. Yet no program in the same language can always
select a sufficient depth, even on those inputs.

A second construction gives each numeral a well-formed program, covering all of
them. We derive the enumeration from a general result on finite rules.
Evaluation now has a unique answer for every input and a finite check of any
successful computation. These properties still do not suffice for a single
program of the original language.

We determine the additional reach of searching for finite evidence. With
single-valued answers it gives exactly the numerical computations of one fixed
table on three current individuals. The same graphs are exactly the ordinary
partial recursive functions. We prove both comparisons, including the inputs on
which there is no answer. We can fix the table and the ordinary program index
together. The arithmetic instructions themselves then serve as input.

In Sections 1–4 the finite operations check particular writings, runs and
certificates. The proof may ask whether **any** certificate exists, however
large. Section 5 uses ordinary computability theory in the proof. Section 6
returns to what can be carried out by the Observer.

## 1. What can a numeral describe?

Use distinct present individuals A and B. Write 0 for B and $Sx$ for the
Collection of A and the numeral $x$. These are the legal expressions of
[Mathematics from Collections](../math/mathematics_from_creation.md). They need
no further individuals. This paper uses the arithmetic and the
[finite programs](../math/arithmetic_proofs.md) derived for these expressions.
It asks what such programs can do with descriptions of one another.

A program has an input kind and an output kind. It can use the supplied entry,
combine programs in succession, return an empty answer, pair two answers, select
a component, mark an alternative or branch on that mark. It can retain a body
with its current arguments and fill its remaining slot later. The numerical
instructions are zero, successor and repetition with a specified numeral.
Repetition can return any kind of answer, including another instruction with a
slot to fill.

We call these **direct programs**. They are the finite writings of
[Code](../math/lean/ReasonProblem/Logic/Program.lean). A direct program has no
instruction to look for the first success for as long as that takes. The
[execution theorem](../math/lean/ReasonProblem/Logic/Execution.lean) gives a
completed finite run on every supplied datum of its input kind. That theorem
uses structural reasoning about writings. The Observer has no operation for
inspecting a completed infinity.

### 1.1 Giving a program as input

The [finite selection paper](../math/finite_membership.md) gives an ordered pair
of numerals $K(x,y)$. In the membership answers of that numeral write $x$
negative answers, one positive answer and then the answers of $y$. Both entries
are smaller than the result. The two projections can be computed by bounded
search and recover $x,y$ exactly. See
[Key](../math/lean/ReasonProblem/Finite/Key.lean) and
[Arguments](lean/ReasonProblem/Rules/Arguments.lean).

This coding allows equal entries. All the actual Collection pairings are still
the legal ones in numeral formation. In particular, $K(x,x)$ is a writing we can
make.

Give each instruction a different numeral. Write the instruction number paired
with its arguments, themselves encoded in the same way. For data, retain a
numeral as it is. Use $K$ for two entries, one leading answer for an
alternative, and a body paired with its saved data for an instruction awaiting
an argument. Write $[p]$ for the numerical description of a program $p$. Its
input and output kinds need not be stored in this first description.

[Spelling](lean/ReasonProblem/Interpreter/Spelling.lean) defines both encodings.
The numerals used to distinguish instructions are choices of notation. Nothing
in the axioms distinguishes a particular numeral as an instruction.

## 2. What can an interpreter promise?

We construct a direct program $T(k,i,x)$ with three numeral arguments. The value
0 means that the trial has given no answer. The value $Sy$ reports $y$. Thus
reporting zero is distinguishable from waiting.

### 2.1 One more level of execution

At depth zero return 0. At the next depth select the instruction indicated by
$i$ and use the preceding depth for each subordinate evaluation. If a needed
answer is pending, return 0.

For instance, an instruction using the input can immediately report $x$. Its
successor can report $Sx$ after the first instruction has reported $x$. A branch
obtains the tagged datum and passes the original input and the selected argument
to the chosen body. Filling a slot calls the saved body on its retained
arguments paired with the new one.

For repetition first evaluate the specified count. At 0 evaluate the starting
expression. At $Sj$ ask the preceding depth to evaluate the same repetition with
a literal count $j$. If this succeeds, apply the step instruction to the
original input, $j$ and the previous answer. Creating the literal is an
iteration of the successor instruction in the numerical spelling. It does not
require a new evaluation rule.

These cases give a finite transformation taking one trial program to the next.
Repeating the transformation $k$ times is itself an allowed repetition.
[Step](lean/ReasonProblem/Interpreter/Step.lean) specifies the cases.
[Program](lean/ReasonProblem/Interpreter/Program.lean) constructs `upgrade` and
`evaluate` in the direct language.

### 2.2 Safety and eventual success

**Theorem 1.** If a finite execution of $p$ on $x$ gives $y$, every trial on the
encoded data returns either 0 or the report of $y$. There is a depth after which
every trial returns the report of $y$.

_Proof._ Use the given finite execution. At an immediate answer one level
suffices. When an instruction waits for one result before using another, the
first trial can give only a pending answer or the required datum. In the second
case the next trial is precisely the one covered by the next part of the
execution. Adding the two sufficient depths gives a depth sufficient for both.
Allow one further level for the instruction itself. For a branch only the
selected case matters. For repetition the given execution includes the run with
the smaller literal count. The argument applies to that run just as to the
others. This induction covers every execution rule. $\square$

[Return](lean/ReasonProblem/Interpreter/Return.lean),
[Decode](lean/ReasonProblem/Interpreter/Decode.lean) and
[Simulate](lean/ReasonProblem/Interpreter/Simulate.lean) prove `run_ok` and
`all_runs`. In particular, for any direct unary numerical program $p$ and any
$x$, a sufficient depth exists. The audit actually runs the successor trial at
four depths.

### 2.3 Why can't the program supply its own depth?

Suppose a direct program $V$ always gives the answer of $p$ on $x$ when given
$[p],x$. Then

$$
d(x)=S(V(x,x))
$$

is itself a direct program. At $[d]$ its answer must equal its own successor.
The two numerals differ. This proves that $V$ cannot exist. Any direct rule
always supplying a sufficient depth on well-formed inputs would give such a $V$
by running $T$ and removing the reporting mark. This argument imposes no
condition at all on malformed inputs.

Even a yes-or-no question suffices. Define $H(i)$ to mean that $T(k,i,i)=S0$ for
some $k$. At $i=[p]$ this is equivalent to $p(i)=0$. If a direct answer were
positive whenever $H(i)$ holds and negative whenever it fails, turn the answer
into 1 for yes and 0 for no. At its own index a positive instance would require
both 0 and 1. Hence the instance fails. But then the program gives 0, which
proves the instance. In particular, one cannot even compute a search bound
guaranteed to find a success whenever there is one.

See [Diagonal](lean/ReasonProblem/Interpreter/Diagonal.lean), `no_universal`,
`no_depth`, `no_decision` and `no_bound`.

## 3. Can we give every numeral a well-formed program?

An arbitrary numeral might fail to describe a well-formed program. To remove
that difficulty we want an enumeration which always gives a well-formed program
and which includes every direct program. We derive it from a result about rules
of inference.

### 3.1 Finite rules on numerals

Write a finite list of rules using the following three forms.

1. Record an entry.
2. Require an entry already present before using further rules.
3. Do both of two groups of rules.

Each entry is computed by a direct program from a row of arguments. Each row has
a numeral spelling. The rules can be nested, so a conclusion may require several
entries at once. Call a property **closed** if for every row it holds of the
conclusions whenever it holds of all the required entries. This is a condition
in the proof. There is no instruction to ask whether a proposed property is
closed.

Begin with an empty selection $D_0$. At step $n$, use the row obtained by
reading the first projection of $n$. Read all premises in $D_n$ and insert the
conclusions into a copy to obtain $D_{Sn}$. The
[finite selection programs](../math/finite_membership.md) make each table,
including its membership question, a calculation on numerals. For any row code
$i$ and any proposed starting step $n$, the step $K(i,n)$ comes later and uses
exactly that row.

**Theorem 2.** An entry occurs in some $D_n$ if and only if every closed
property holds of that entry.

_Proof._ If a property is closed, the empty table contains no exception. Each
step preserves this fact, by the three forms of the rules. Hence the property
holds of every recorded entry.

For the converse, consider the property of occurring in some table. Each entry
once present stays present. For a particular rule and a particular row, take a
stage by which its required entries have all appeared. For two stages their sum
suffices, so any finite list of premises can be treated this way. The schedule
supplies a later step with this very row. Then the conclusion appears. Thus
occurrence in some table is itself closed. Apply the hypothesis to this
property. $\square$

The proof makes no simultaneous selection of a table for every row. For one use
of a rule it combines only the finitely many stages for its premises.
[Clauses](lean/ReasonProblem/Derivation/Clauses.lean) constructs the update
program. [Closure](lean/ReasonProblem/Derivation/Closure.lean) proves `stays`,
`least`, `closure` and `exact`. Quantification over closed properties occurs
only in this last characterization. The finite program has no property argument.

### 3.2 Which records certify programs?

Encode kinds by distinct tags and ordered pairs. Record a triple of the input
kind, output kind and program spelling. A record of the identity instruction at
a kind also confirms that the kind has been formed.

Start by recording identity at the empty and numerical kinds. Form the paired,
alternative and instruction kinds from two known kinds. For programs, use each
rule of the direct language. For instance, if there is a program $p$ from $A$ to
$B$ and a program $q$ from $B$ to $C$, record the program that runs $q$ after
$p$, from $A$ to $C$. Here the capitals stand for kinds. The branch rule needs
four kinds and three programs. It goes from a test with results in either of two
kinds and two matching branches to their common output kind. Four kind slots and
three program slots suffice for all the rules.

Every recorded triple is genuine. Distinct kind constructors have distinct tags,
and each projection recovers its argument. Thus when two premises mention the
same kind code, their programs really fit together. Apply the first half of
Theorem 2 with genuineness as the closed property.

Conversely, formation of each kind gives its identity record, and formation of
each program gives its corresponding program record. Use the second half of
Theorem 2 at each constructor. See
[Types](lean/ReasonProblem/Derivation/Types.lean),
[Typing](lean/ReasonProblem/Derivation/Typing.lean),
[Sound](lean/ReasonProblem/Derivation/Sound.lean) and
[Complete](lean/ReasonProblem/Derivation/Complete.lean), `iff_code`.

### 3.3 An enumeration without invalid entries

Read two numbers $p,n$ from $i$. Test in $D_n$ for the record that $p$ is a
program from numerals to numerals. Use $p$ on success and the constant zero
program otherwise. Call the resulting spelling $E(i)$.

This is a direct program. Every value describes a well-formed program, and for
any direct unary program $p$ there is a table containing its record. Pair $[p]$
with the index of that table to exhibit a suitable $i$. No uniqueness of indices
is needed.

## 4. How much does a finite certificate give us?

A **certificate check** is a direct program $C(x,k)$. It either returns 0 or
reports a numeral $y$ by returning $Sy$. Say it presents a relation $R$ when

$$
R(x,y)\quad\Longleftrightarrow\quad \exists k,\ C(x,k)=Sy.
$$

In a construction one can try every $k$ below a supplied bound. One can also try
successive candidates until a check succeeds. This gives a completed
construction on every promised input exactly when each has a successful
candidate. The existential quantifier in the proof gives no general failure
test. [Certificates](lean/ReasonProblem/Interpreter/Certificates.lean) proves
the equivalence with finite runs and constructs the bounded scan.

### 4.1 Every input can have an answer

Check the proposed depth $k$ by applying $T$ to $k,E(i),x$. Since $E(i)$ always
describes a well-formed program, every pair $i,x$ has a successful certificate,
and all its successful certificates agree. As $i$ varies, this evaluation
includes every direct unary program.

Suppose one direct program returned those answers on every encoded pair. On
argument $i$ run it on $K(i,i)$ and take the successor. This direct program has
some index $j$ in the enumeration. At $j$ the answer again equals its own
successor. Thus the separation persists even for a single-valued relation with a
successful certificate for **every** input.
[Universal](lean/ReasonProblem/Derivation/Universal.lean) proves `typed`,
`covers`, `universal`, `total` and `no_single`.

### 4.2 A question with two possible answers

Ask whether the program at $E(i)$ returns zero on $i$. A depth sufficient for
any completed answer certifies the yes-or-no reply. Every $i$ has such a depth.
Yet no direct program can give all these replies. If it could, convert yes to 1
and no to 0, then use an index of that program in the question itself. The
argument of §2.3 applies.

This particular question will separate two kinds of
[limits](../math/limits_of_increasing_sequences.md). See
[Separate](lean/ReasonProblem/Derivation/Separate.lean), `checkedReplies` and
`outside`.

## 5. Comparison with ordinary computation

We now use the ordinary natural numbers to compare two mathematical accounts.
The correspondence with Collection numerals sends 0 to 0 and $S$ to successor.
The [direct derivations](../math/lean/ReasonProblem/Direct.lean) above are
complete before this interpretation is imported.

**Theorem 3.** The graph of an ordinary partial numerical function has a
certificate check exactly when the function is partial recursive. Here a graph
includes precisely the defined input-output pairs.

### 5.1 Translating an actual execution

First translate each direct program to an ordinary partial recursive program.
Translate paired data by numerical pairing and alternatives by pairing their tag
and datum. To save a body with an argument, give the code of an ordinary program
with that first argument fixed. Filling a slot then uses the ordinary evaluator
on the saved code and the supplied argument. Both program operations are
available from the target's coding and evaluation theorems. The formalization
derives the required pair of programs in `available`.

Induct on the direct execution. In a branch the translated test selects the code
of the corresponding branch. In repetition, the ordinary recursion equations
give exactly the starting and step executions. In the step case the smaller
count's literal translates to that very number. Thus each completed direct run
has the same translated output. Since all runs on numerical inputs exist, each
direct unary numerical program translates to a **total** computable function.

Given a check on $x,k$, search the ordinary candidates $k$ in order until it
reports an answer. If it presents a function, any answer found equals the
required value. Existence of any report guarantees termination, and termination
exhibits a report. If answers can disagree but every input has a report, this
procedure still selects one reported value computably. We use this last
observation for numerical approximations.

See [Machine](lean/ReasonProblem/Translation/Machine.lean),
[Output](lean/ReasonProblem/Translation/Output.lean), `preserves` and
`computable`, and
[Certificates](lean/ReasonProblem/Translation/Certificates.lean),
`select_report` and `reads`.

### 5.2 Translating back

The target has a different convention for pairing. It uses $y^2+x$ when $x<y$
and $x^2+x+y$ otherwise. The direct language can compute both expressions. To
recover the entries of a target pair $n$, search through pairs with each entry
at most $n$. The target pairing theorem guarantees a unique solution in that
range. We have therefore implemented both target projections, without
presupposing a new operation for extracting square roots.

The other constructors of primitive recursive functions are zero, successor,
composition, pairing and numerical recursion. They translate by the
corresponding direct instructions. In particular, in a recursion use the two
recovered entries for the parameter and the iteration count. Give the step
program the parameter, the current index and the previous result in the target
pairing convention. This proves the translation for every primitive recursive
numerical function.

For any ordinary partial recursive program the target theory supplies a bounded
evaluator, primitive recursive in the code, input and bound. It returns either
no result yet or the answer. The possible answers as the bound varies are
exactly the members of the graph of the program. Translate that evaluator with
the chosen program code fixed. Use 0 for no result and $Sy$ for an answer $y$.
The result is the required certificate check. This completes the proof of
Theorem 3.

[Pairing](lean/ReasonProblem/Translation/Pairing.lean) and
[Primitive](lean/ReasonProblem/Translation/Primitive.lean) establish the direct
programs. [Certificates](lean/ReasonProblem/Translation/Certificates.lean)
proves `writes`, `exact_graph` and `total_graph`.
[Strict](lean/ReasonProblem/Translation/Strict.lean) uses §4.1 to exhibit a
computable total function which no direct program computes.

## 6. Which computations can the Observer carry out?

We can now close the comparison with the literal controller of
[Computing with Three Individuals](reading_and_writing_collections.md). Fix its
conventions for writing a program and an input, representing a result and
recognizing the end of a run. Three distinct current individuals suffice for the
paired writings and Similarity questions. Only a finite terminating run counts
as producing an answer.

**Theorem 4.** There is a single table such that, for any numerical relation
$R$, the following conditions are equivalent.

1. Some program for that table gives exactly $R$ on every triple of distinct
   current individuals in every system satisfying the space laws. Every finished
   run ends in a representation of a specified answer.
2. At most one $y$ answers each $x$, and a finite certificate check presents
   $R$.

_Proof._ Take the fixed table for the ordinary universal evaluator from
[Computation on a Line](computation_on_a_line.md). Each of its numerical program
indices denotes an ordinary partial recursive program. For every input the
[literal simulation](lean/ReasonProblem/Storage/LineComparison.lean) preserves
and reflects completed runs and accounts for all final states. Consequently, on
a particular verified system of three individuals any proposed realization
yields exactly the graph of that index. Theorem 3 supplies a certificate check
for it.

Conversely use the search of §5.1 on the given check. Its graph is exactly $R$
by single-valuedness. Choose the index of the resulting program in the fixed
table. The same simulation on an arbitrary triple gives every required
terminating run and excludes all other completed answers. $\square$

[Controller](lean/ReasonProblem/Translation/Controller.lean) proves `run_iff`
and `Implementation.exact`. The consequence `all_programs` implements every
direct unary numerical program with one fixed table. The
[audit](../math/lean/ProblemAudit.lean) checks the dependencies on the actual
reading test, the fixed table and the three-individual example. It excludes the
old implementation using a board of stored individuals.

### 6.1 Can the table read our programs directly?

Theorem 4 still allows us to choose an ordinary program index separately for
each new problem. Suppose we have checked an arithmetic proof, obtained
instructions from it and want to use those very instructions. Who writes the
ordinary program?

**Theorem 5.** We can fix the table **and** the ordinary index once. Supply only
finite writings in the notation of §1.1. The same device then does both of the
following.

1. Given any direct program and any datum of its input kind, it finishes. Every
   final state gives the numerical spelling of the result of that run.
2. Given a certificate check and its argument, it finishes exactly when at least
   one answer has a certificate. Every final state gives such an answer. If all
   answers agree, this gives precisely the original relation.

_Proof._ We first construct a single certificate check for the two jobs. For the
first job use the [finite derivation tables](../math/what_arithmetic_can_ask.md)
for execution. On input $K([p],[x])$ try a candidate $K(y,d)$. Does the table
after $d$ rounds contain the record $([p],[x],y)$? If so, report $y$. The table
construction of §3.1 and the membership test are direct programs. Every actual
run gives such a record at some finite round. On a given program and argument
any two records agree on the result. This includes higher kinds, where a
returned instruction is represented together with the data it retains.

For the second job write the certificate check $C$ itself as a program. On
$K([C],x)$ try $K(k,v)$. Use $v$ in the first test for the execution of $C$ on
the pair $x,k$. If the first test is pending, or that execution returns 0,
return 0. Otherwise pass on the report of $C$. A successful candidate thus
supplies a certificate for an answer. Conversely if $k$ certifies an answer, the
run of $C$ has a record, giving a suitable $v$.

One leading answer selects the job. We need a single-valued relation even on
untrusted input for Theorem 4. Discard the result at each trial for which some
**earlier** trial succeeded. That bounded check is itself a direct program. Two
different trials can no longer both report. Any success gives a finite initial
segment containing the first success. The rule preserves the domain. For a
relation with several answers it chooses by the order of these combined trials,
which can differ from the order of the original certificates.

[Interpreter](lean/ReasonProblem/Foundations/Interpreter.lean),
[Selection](lean/ReasonProblem/Foundations/Selection.lean) and
[Dispatch](lean/ReasonProblem/Foundations/Dispatch.lean) give the programs and
proofs, including `with_run`, `domain`, `computed`, `specified` and `succeeds`.
This part belongs to the strictly checked arithmetic.

Apply Theorem 4 **once**, to this single check. The table and index are now
constant. In the six input columns only part of the third column varies. Its
fixed beginning is followed by the
[marks of the argument](lean/ReasonProblem/Foundations/Marks.lean). Start with
an empty sequence of digits for B. For each attachment of A, change initial ones
to zeros and the following zero to one, supplying that last digit if needed.
Replace each digit by its fixed block of marks and append the terminator.
Induction on the spelling verifies the carry. The
[format comparison](lean/ReasonProblem/Translation/Format.lean) proves that
these are exactly the input marks of the chosen table.

At termination pop the third column to the empty reply, retaining each mark
read. This procedure works even when its current ends have moved. Remove the
fixed parts and rebuild the numeral by doubling and adding the indicated digit,
starting at the high end. The
[readout](lean/ReasonProblem/Foundations/Unwind.lean) and the
[device theorem](lean/ReasonProblem/Translation/Single.lean) give `single`,
`runs`, `finds` and `exactly`. They account for every final state. $\square$

### 6.2 Can we start from a proof?

Take a claim that for every numeral $x$ some numeral $y$ meets a written
condition. Supply the proposed proof as a participant formed with both A and B.
Use the [direct proof checker](../math/arithmetic_proofs.md) or, for the
[specified positive conditions](../math/what_classical_proofs_give.md), the
checker for classical proofs.

**Corollary.** Acceptance is equivalent to successful extraction of a program by
that reader with the following guarantee. On every numeral input the device of
Theorem 5 has a terminating run. Every final state yields a legal numeral
meeting the condition.

_Proof._ The proof reader returns a program exactly on acceptance. Its execution
theorem shows that the answer to each numeral input satisfies the condition. A
[numeral supplied without its description](reading_and_writing_collections.md#23-can-we-recognize-a-numeral-without-its-description)
can be read first. Theorem 5 applied to the extracted program gives its answer
and excludes any other result at termination. Numeral formation turns the result
into a legal Collection expression. In reverse, successful extraction requires
acceptance by the same check. $\square$

[Delivery](lean/ReasonProblem/Translation/Delivery.lean) proves `from_direct`
and `from_classical`. The theorem `from_any_universe` supplies the three roles
by Creation, preserving all previous answers. It exhibits both accepted
inscriptions for the halving problem and the guarantee on every input. The two
readings and extractions are finite transformations of syntax. The theorem about
the fixed device starts with the **extracted instructions**. It does not assert
that its pages parse proofs. The proof of existence of the finite table uses the
conventional comparison in Theorem 4. It gives no practical bound on its size.

### 6.3 What does this comparison leave open?

The two kinds of programs can have different costs. The table in §3 is
especially expensive. It establishes an enumeration, with no claim of
efficiency. Theorem 4 fixes the input and output conventions, so a different
source of data or a different permitted operation needs its own comparison. In
particular this gives no upper bound on the power of every conceivable use of
Similarity in every possible arrangement.

The direct instructions, the numerical spellings and the criterion for a
successful report are definitions using the earlier results. The derivations in
§§1–4 use finite syntax and structural reasoning. There is no rule that the
Observer can complete infinitely many failed checks. In §§5–6 the ordinary
numbers, computability theorems and controller comparison enter the verification
of the equivalences. They introduce no instruction into the language. See the
[Lean guide](lean/README.md#finite-evidence-and-computation).

### 6.4 Relation to earlier work

Repetition at finite types is familiar from Gödel's System T. See Escardó, Oliva
and Powell,
[System T and the Product of Selection Functions](https://martinescardo.github.io/papers/csl2011.pdf).
Our results use the exact program and execution rules in §1. For universal
evaluation and diagonal arguments see Turing,
[On Computable Numbers](https://www.cs.columbia.edu/~tal/3261/Turing_Paper_1936.pdf).
Theorem 3 uses the principle of
[Kleene's normal form theorem](https://plato.stanford.edu/archives/spr2025/entries/recursive-functions/index.html).
For the target formalization see Mario Carneiro,
[Formalizing Computability Theory via Partial Recursive Functions](https://arxiv.org/abs/1810.08380).
The work here is to exhibit the translations for these specific Collection
descriptions, check the entire typed enumeration and identify the exact relation
with the actual three-individual table.
