import ReasonProblem.Diagrams.TruthClauses

/-! A model for well-formed formulas. Individuals in this model are terms, with
equality given by the theory. Predicate names are single letters. No quotient
and no choice of representatives are needed. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof

variable {N V : Type}

def Eqv (x y : Word) := Accept (.eq x y)
def Has (i : Sign) (x : Word) := Accept (.bit i x)
abbrev alphabet : Alphabet Word := ⟨.lit tip,.pair⟩

def Means : {N V : Type} → Sentence N V → (N → Word) → (V → Sign) → Prop
  | _,_,.eq x y,ρ,_ => Eqv (replace ρ x) (replace ρ y)
  | _,_,.bit i t,ρ,δ => Has (δ i) (replace ρ t)
  | _,_,.absurd,_,_ => False
  | _,_,.and p q,ρ,δ => Means p ρ δ ∧ Means q ρ δ
  | _,_,.imp p q,ρ,δ => Means p ρ δ → Means q ρ δ
  | _,_,.allN p,ρ,δ => ∀ x, Means p (place ρ x) δ
  | _,_,.allP p,ρ,δ => ∀ i, Means p ρ (place δ i)

theorem pluggedN (p : Sentence (Option N) V) (ρ : N → Word) (δ : V → Sign) (x : Word) :
    putN (subF (under ρ) δ p) x = subF (place ρ x) δ p := by
  apply (subF_twice _ _ _ _ _).trans
  apply subF_eq _ (fun _ => rfl)
  rintro (_|i)
  · exact rfl
  exact up_put _ _

theorem pluggedP (p : Sentence N (Option V)) (ρ : N → Word) (δ : V → Sign) (i : Sign) :
    putP (subF ρ (inc δ) p) i = subF ρ (place δ i) p := by
  apply (subF_twice ρ (inc δ) atom (place id i) p).trans
  apply subF_eq (fun _ => replace_atom _)
  rintro (_|j) <;> rfl

variable (em : Space.ClassicalCases)
include em

theorem truth (p : Sentence N V) (ρ : N → Word) (δ : V → Sign) :
    Accept (subF ρ δ p) ↔ Means p ρ δ := by
  induction p with
  | eq | bit => exact Iff.rfl
  | absurd => exact ⟨fun h => Accept.clean h,False.elim⟩
  | and _ _ l r => exact Accept.conjunction.trans (and_congr (l _ _) (r _ _))
  | imp _ _ l r => exact (Accept.implication em).trans (imp_congr (l _ _) (r _ _))
  | allN p h =>
    apply (Accept.allSigns em).trans
    apply forall_congr'
    intro x
    rw [pluggedN]
    exact h _ _
  | allP p h =>
    apply (Accept.allPredicates em).trans
    apply forall_congr'
    intro i
    rw [pluggedP]
    exact h _ _

theorem sound {p : Sentence Empty Empty}
    (h : ProofOf (p.write Empty.elim Empty.elim)) :
    Means p Empty.elim Empty.elim := by
  apply (truth em _ _ _).mp
  apply Accept.theoremOf
  intro n v
  have e : subF (W := Sign) Empty.elim Empty.elim p =
      subF (fun i => atom (Empty.elim i : Sign)) Empty.elim p :=
    subF_eq (fun i => i.elim) (fun _ => rfl) p
  rw [e,writeRename (a := Empty.elim) (v := Empty.elim)
    (fun i => i.elim) (fun i => i.elim)]
  exact h

end Henkin

end ReasonProblem.Diagrams.Reflection
