import Knowing.PrivateBits

/-! # A width obstruction allowing arbitrary sound two-clause inferences and reuse -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X V : Type} {L t h : ℕ}

/-- U records the input rows used in the proof. An ordinary resolution
inference satisfies the second alternative. We allow any such inference. -/
def derivation (S : X → Finset V) (b : X → Bool) (U : Finset X)
    (line : Fin L → Clause V) :=
  ∀ i, (∃ x ∈ U, ∀ z, solves S b {x} z → (line i).holds z) ∨
    ∃ j < i, ∃ l < i, ∀ z, (line j).holds z → (line l).holds z → (line i).holds z

def refutes (S : X → Finset V) (b : X → Bool) (L : ℕ) :=
  ∃ U : Finset X, U.card ≤ L ∧ ∃ line : Fin L → Clause V,
    derivation S b U line ∧ ∃ i, (line i).vars = ∅

def survives (S : X → Finset V) (U : Finset X) (W : Finset V) (t h : ℕ) :=
  ∀ E ⊆ U, E.card ≤ t+t → E.card*h ≤ (boundary S E \ W).card

def killed (C : Clause V) (W : Finset V) (a : V → Bool) :=
  ∃ v ∈ C.vars, v ∈ W ∧ a v ≠ C.pattern v

variable {S : X → Finset V} {b : X → Bool} {U : Finset X} {W : Finset V}
    {a : V → Bool} {line : Fin L → Clause V}

theorem small (live : survives S U W t h) (enough : 1 ≤ t)
    (wide : ∀ i, t*h ≤ (line i).vars.card → killed (line i) W a)
    (proof : derivation S b U line) (i : Fin L) :
    ∃ E ⊆ U, E.card ≤ t ∧ forces S b W a E (line i) := by
  induction i using WellFoundedLT.induction with
  | ind i ih =>
    by_cases full : t*h ≤ (line i).vars.card
    · obtain ⟨v,m,f,e⟩ := wide i full
      exact ⟨∅,empty_subset _,by simp,fun z ext _ =>
        ⟨v,m,fun p => e ((ext v f).symm.trans p)⟩⟩
    obtain start|step := proof i
    · obtain ⟨x,m,ok⟩ := start
      exact ⟨{x},by intro y e; rwa [mem_singleton.mp e],by simpa using enough,fun z _ => ok z⟩
    obtain ⟨j,jl,l,ll,valid⟩ := step
    obtain ⟨A,sa,ca,pa⟩ := ih j jl
    obtain ⟨B,sb,cb,pb⟩ := ih l ll
    have sub := union_subset sa sb
    have upper : (A ∪ B).card ≤ t+t := (card_union_le ..).trans (Nat.add_le_add ca cb)
    have ded : forces S b W a (A ∪ B) (line i) := by
      intro z fix sat
      exact valid z (pa z fix fun x m => sat x (mem_union_left _ m))
        (pb z fix fun x m => sat x (mem_union_right _ m))
    obtain ⟨E,se,ok,bound⟩ := minimal ded
    have u := se.trans sub
    have le := live E u ((card_le_card se).trans upper)
    have strict := lt_of_le_of_lt (le.trans (card_le_card bound)) (Nat.lt_of_not_ge full)
    exact ⟨E,u,(Nat.lt_of_mul_lt_mul_right strict).le,ok⟩

theorem obstruction (live : survives S U W t h) (pos : 0 < h) (enough : 1 ≤ t)
    (wide : ∀ i, t*h ≤ (line i).vars.card → killed (line i) W a)
    (proof : derivation S b U line) (i : Fin L) : (line i).vars ≠ ∅ := by
  intro empty
  obtain ⟨D,sd,cd,ok⟩ := small live enough wide proof i
  obtain ⟨E,se,imp,bound⟩ := minimal ok
  have le := live E (se.trans sd)
    ((card_le_card se).trans (cd.trans (Nat.le_add_right ..)))
  have no := le.trans (card_le_card bound)
  rw [empty,card_empty,Nat.le_zero,mul_eq_zero] at no
  have e := card_eq_zero.mp (no.resolve_right pos.ne')
  have models : solves S b E a := by simp [solves,e]
  obtain ⟨v,m,_⟩ := imp a (fun _ _ => rfl) models
  simp [empty] at m

end Knowing.RowSearch
