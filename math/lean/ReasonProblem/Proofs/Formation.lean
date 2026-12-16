import ReasonProblem.Proofs.Rules

/-! Every well-scoped written expression and formula occurs. The
argument applies to every property closed under the rules. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Derivation

namespace Complete
variable {R : Count → Prop} (h : ∀ r, Table.book.closed r R)
abbrev E (R : Count → Prop) (n x : Count) := R (line .expression n x)
abbrev F (R : Count → Prop) (n x : Count) := R (line .formula n x)
abbrev P (R : Count → Prop) (n x : Count) := R (line .proved n x)

include h
variable {V : Type} {s : Kind} {n x y : Count}

theorem varAt (a : Scope V) (i : V) : E R a.length (var (a.slot i)) := by
  obtain ⟨r,e⟩ := a.small i
  rw [← e]
  exact (h (Table.row zero (a.slot i) r zero)).1.1

theorem termsAt (n x y : Count) : Table.terms.closed (Table.row n x y zero) R :=
  (h _).1

theorem terms (a : Scope V) (e : Expr V) : E R a.length (term a e) := by
  induction e with
  | var i => exact varAt h _ _
  | base => exact (termsAt h a.length zero zero).2.1
  | step x u => exact ((termsAt h a.length (term a x) zero).2.2 u).1
  | add x y u v => exact (((termsAt h a.length (term a x) (term a y)).2.2 u).2 v).1
  | mul x y u v => exact (((termsAt h a.length (term a x) (term a y)).2.2 u).2 v).2

theorem claimsAt (n x y : Count) : Table.claims.closed (Table.row n x y zero) R :=
  (h _).2.1

theorem connectives (a : F R n x) (b : F R n y) :
    F R n (both x y) ∧ F R n (either x y) ∧ F R n (give x y) :=
  (claimsAt h n x y).2.2.1 a b

theorem quantifiers (n x : Count) (a : F R (next n) x) :
    F R n (all x) ∧ F R n (witness x) :=
  (claimsAt h n x zero).2.2.2 a

theorem claims (a : Scope V) (p : Claim Closed V s) : F R a.length (claim a p) := by
  induction p with
  | empty => exact (claimsAt h a.length zero zero).1
  | test i => exact Empty.elim i
  | eq x y =>
    exact (claimsAt h a.length (term a x) (term a y)).2.1 (terms h a x) (terms h a y)
  | both _ _ u v => exact (connectives h (u a) (v a)).1
  | either _ _ u v => exact (connectives h (u a) (v a)).2.1
  | give _ _ u v => exact (connectives h (u a) (v a)).2.2
  | all p u => exact (quantifiers h a.length (claim a.more p) (u a.more)).1
  | witness p u => exact (quantifiers h a.length (claim a.more p) (u a.more)).2

end Complete
end ReasonProblem.Numbering
