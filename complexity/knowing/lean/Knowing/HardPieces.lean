import Knowing.RestrictedProof
import Knowing.BoundedBoard

/-! # Losing games prevent narrow and short proofs after restriction -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

open PrefixProof (ByTwo threshold)
open WidthGame

variable {V I S X : Type} {a w : ℕ}

def Costly (F : Finset (Line V)) (w : ℕ) :=
  ∀ pool, ByTwo F pool ∅ →
    (∃ C ∈ pool, w ≤ C.card) ∧ 1 ≤ pool.card * (3/4:ℝ)^w

theorem game_cost [Fintype X] [DecidableEq X] {k : ℕ} {root : X} {game : Game S}
    {start : S} {g : X → Finset X} {G : Finset (Line V)} {read : V → Bool ⊕ WidthGame.Signal S X k}
    (deg : ∀ x, (g x).card ≤ 9) (stay : ∀ x, x ∈ g x) (expand : Grows g)
    (budget : 10*(2*(9^34*w)+w) ≤ Fintype.card X) (wide : 1 ≤ w)
    (project : ∀ c ∈ G, Fits read game (neighbors g root) root start c)
    (lose : ¬ Forced game start) : Costly G w :=
  fun _ => bounded_cost deg stay expand budget wide project lose

variable [DecidableEq V] {F pool : Finset (Line V)}

/-- A partial assignment leaves disjoint hard components. The owner
of any assigned variable is immaterial. -/
structure Pieces (F : Finset (Line V)) (I : Type) (w : ℕ) where
  σ : V → Option Bool
  owner : V → I
  blocks : I → Finset (Line V)
  inputs : ∀ D ∈ F, ¬sat σ D → ∃ i, part σ owner i D ∈ blocks i
  hard : ∀ i, Costly (blocks i) w

def Large (F : Finset (Line V)) (a : ℕ) :=
  ∀ pool, Resolution F pool ∅ → (∃ C ∈ pool, a < C.card) ∧ 2^a < pool.card

def Small (F : Finset (Line V)) (a : ℕ) :=
  ∃ used pool, used ⊆ F ∧ Resolution used pool ∅ ∧
    (∀ C ∈ used ∪ pool, C.card ≤ a) ∧ used.card + pool.card ≤ 2^a

theorem Resolution.mono {F' : Finset (Line V)} {C : Line V}
    (pi : Resolution F pool C) (sub : F ⊆ F') : Resolution F' pool C := by
  induction pi with
  | input h => exact .input (sub h)
  | step x _ _ h u v => exact .step x u v h

def Unsat (F : Finset (Line V)) :=
  ¬∃ v, ∀ C ∈ F, PrefixProof.TrueAt v C

theorem Resolution.sound (pi : Resolution F pool ∅) : Unsat F := by
  rintro ⟨v,satisfies⟩
  have follows {C} (p : Resolution F pool C) : PrefixProof.TrueAt v C := by
    induction p with
    | input h => exact satisfies _ h
    | @step A B x _ _ _ left right =>
      obtain ⟨l,hl,eq⟩ := left
      obtain ⟨j,hj,e⟩ := right
      by_cases a : l = (x,true)
      · by_cases b : j = (x,false)
        · subst l; subst j
          have both : true = false := eq.symm.trans e
          contradiction
        · exact ⟨j,mem_union_right _ (mem_erase.mpr ⟨b,hj⟩),e⟩
      · exact ⟨l,mem_union_left _ (mem_erase.mpr ⟨a,hl⟩),eq⟩
  simpa [PrefixProof.TrueAt] using follows pi

theorem Small.unsat (s : Small F a) : Unsat F := by
  obtain ⟨_,_,sub,h,_⟩ := s
  exact (h.mono sub).sound

theorem Pieces.large (e : Pieces F I w) (gap : 3*a < w) : Large F a := by
  intro pool pi
  obtain ⟨i,P,h,cost,sub⟩ := one_component e.inputs pi
  obtain ⟨⟨D,hD,wide⟩,many⟩ := e.hard i P h
  obtain ⟨C,hC,orig⟩ := sub D hD
  refine ⟨⟨C,hC,lt_of_lt_of_le (show a < w by omega) (wide.trans (card_le_card orig))⟩,?_⟩
  by_contra! short
  exact (threshold gap (cost.trans short)).not_ge many

theorem separated {b : ℕ} (order : a ≤ b) (p : Small F a) (q : Large F b) : False := by
  obtain ⟨U,P,sub,h,_,small⟩ := p
  exact (q P (h.mono sub)).2.not_ge ((Nat.le_add_left _ _).trans (small.trans
    (Nat.pow_le_pow_right (by decide) order)))

end Knowing.ProofCode
