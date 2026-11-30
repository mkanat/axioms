# Proofs from Axioms

Proofs that start only from these axioms:

1. There is at least one observer with no space, energy, mass, or time.
2. The observer can create things.
3. The observer can know that two creations are different.
4. The observer can know _how_ different two creations are.
5. The observer can change how different two creations are.
6. The observer can set automatic rules for themselves to create things or
   change their differences when other things change their differences.

All useful mathematics can be derived from these axioms.

This is mostly just for fun. It's somewhat interesting.

There are Lean formalisms for these axioms in `lean/`, that we use to prove
stuff.

Most of the text in this repo was written by AI, and I apologize for its
writing. I have found most of it actually relatively understandable, but not
well-written.

- [space/](space/) contains a proof that you have derive what we experience as
  space from just the first four axioms above.
- [time/](time/) contains a proof that you can build what we experience as time
  on top of [space/](space/) and the next two axioms.
- [cryptography/](cryptography/) contains various proofs that you can build
  cryptography on top of just [space/](space) and [time/](time/). (In fact, you
  don't even really need time, for most of it.)
