import Knowing.GoodPath
import Mathlib.Data.Fintype.Sum

/-! # Two tests of satisfiability encoded in two Hamming layers

There is a fixed middle input. Every separator for good paths gives
the correct answer there if exactly one of the witness predicates
has a solution. When both succeed the circuit is infeasible.
-/

noncomputable section
namespace Knowing.OneLess
open Finset Inversions
open scoped Classical

variable {I : Type} [Fintype I] {f D : Signal (Cube I)} {x y : Cube I}

theorem Cut.interval (h : Cut f D) (le : x ⊆ y)
    (ok : ∀ t, x ⊆ t → t ⊆ y → good f t) (a : D x) : D y := by
  induction y using Finset.strongInductionOn with
  | _ y ih =>
    rcases eq_or_ssubset_of_subset le with rfl | sub
    · exact a
    obtain ⟨j,m,k⟩ := ssubset_iff_exists_subset_erase.mp sub
    have sy := erase_ssubset m
    exact h.step sy.1 (card_erase_add_one m).symm (ok _ k sy.1) (ok y le Subset.rfl)
      (ih _ sy k (fun t e u => ok t e (u.trans sy.1)))

def barrier (d : ℕ) : Signal (Cube I) := fun x => x.card < d

theorem wall {d : ℕ} (small : d ≤ Fintype.card I)
    (gap : ∀ x, x.card = d → ¬good f x) : Cut f (barrier d) := by
  constructor
  · intro g
    unfold barrier
    have := mt (gap ∅) (not_not.mpr g)
    simp only [card_empty] at this ⊢
    omega
  · intro _
    simpa [barrier] using small
  · intro x y _ w _ a h
    unfold barrier at *
    have := mt (gap y) (not_not.mpr a)
    omega

def paint (G : Signal (Cube I)) : Signal (Cube I) := fun x => (G x ↔ x.card % 2 = 0)

omit [Fintype I] in
theorem paint_good (G : Signal (Cube I)) (t : Cube I) : good (paint G) t ↔ G t := by
  by_cases a : G t <;> by_cases e : t.card % 2 = 0 <;>
    simp [good,paint,bit,a,e] <;> omega

abbrev Place (n m : ℕ) := (Fin n × Bool) ⊕ (Fin n × Bool) ⊕ Fin m
abbrev Point (n m : ℕ) := Cube (Place n m)
abbrev Witness (n : ℕ) := Bool → (Fin n → Bool) → Prop

variable {n m b : ℕ}

def wins (W : Witness n) (j : Bool) := ∃ v, W j v

def middle (n m : ℕ) : Point n m := univ.image Sum.inl

def low (m : ℕ) (v : Fin n → Bool) : Point n m := univ.image fun i => Sum.inl (i,v i)
def high (m : ℕ) (v : Fin n → Bool) : Point n m :=
  (univ.image fun i => Sum.inr (Sum.inl (i,v i)))ᶜ

theorem places (n m : ℕ) : Fintype.card (Place n m) = 4*n+m := by
  simp [Place]
  omega

theorem mid_card (n m : ℕ) : (middle n m).card = 2*n := by
  rw [middle,card_image_of_injective _ Sum.inl_injective]
  simp
  omega

theorem low_card (m : ℕ) (v : Fin n → Bool) : (low m v).card = n := by
  rw [low,card_image_of_injective]
  · simp
  intro i j e
  exact congrArg Prod.fst (Sum.inl.inj e)

theorem high_card (m : ℕ) (v : Fin n → Bool) : (high m v).card = 3*n+m := by
  rw [high,card_compl,card_image_of_injective]
  · simp
    omega
  intro i j e
  exact congrArg Prod.fst (Sum.inl.inj (Sum.inr.inj e))

theorem low_sub (m : ℕ) (v : Fin n → Bool) : low m v ⊆ middle n m := by
  intro a h
  obtain ⟨i,_,rfl⟩ := mem_image.mp h
  exact mem_image.mpr ⟨_,mem_univ _,rfl⟩

theorem high_sub (m : ℕ) (v : Fin n → Bool) : middle n m ⊆ high m v := by
  intro a h
  obtain ⟨i,_,rfl⟩ := mem_image.mp h
  simp [high]

def gatesOpen (m : ℕ) (W : Witness n) (t : Point n m) :=
  (t.card = n → ∃ v, W false v ∧ t = low m v) ∧
  (t.card = 3*n+m → ∃ v, W true v ∧ t = high m v)

def task (m : ℕ) (W : Witness n) := paint (gatesOpen m W)

variable {W : Witness n} {E : Signal (Point n m)}

theorem left (pos : 0 < n) (cut : Cut (task m W) E) (a : wins W false) :
    E (middle n m) := by
  obtain ⟨v,hv⟩ := a
  have ok (t : Point n m) (t0 : t ⊆ middle n m)
      (e : t ⊆ low m v ∨ low m v ⊆ t) : good (task m W) t := by
    have le := card_le_card t0
    rw [mid_card] at le
    refine (paint_good _ _).mpr ⟨fun h => ⟨v,hv,?_⟩,fun h => by omega⟩
    rcases e with e|e
    · exact eq_of_subset_of_card_le e (by rw [low_card,h])
    exact (eq_of_subset_of_card_le e (by rw [low_card,h])).symm
  apply cut.interval (low_sub m v) (fun t e k => ok t k (.inr e))
  apply cut.interval (empty_subset _) (fun t _ k => ok t (k.trans (low_sub m v)) (.inl k))
  exact cut.start (ok _ (empty_subset _) (.inl (empty_subset _)))

theorem right (pos : 0 < n) (cut : Cut (task m W) E) (a : wins W true) :
    ¬E (middle n m) := by
  obtain ⟨v,hv⟩ := a
  have ok (t : Point n m) (t0 : middle n m ⊆ t)
      (e : t ⊆ high m v ∨ high m v ⊆ t) : good (task m W) t := by
    have le := card_le_card t0
    rw [mid_card] at le
    refine (paint_good _ _).mpr ⟨fun h => by omega,fun h => ⟨v,hv,?_⟩⟩
    rcases e with e|e
    · exact eq_of_subset_of_card_le e (by rw [high_card,h])
    exact (eq_of_subset_of_card_le e (by rw [high_card,h])).symm
  intro h
  apply cut.stop (ok _ (subset_univ _) (.inr (subset_univ _)))
  apply cut.interval (subset_univ _) (fun t k _ => ok t ((high_sub m v).trans k) (.inr k))
  exact cut.interval (high_sub m v) (fun t e k => ok t e (.inl k)) h

/-- A candidate that ignores the designated layer. It has a valid cut
even if there are witnesses there, and then gives a wrong answer. -/
def candidate (d m : ℕ) (W : Witness n) :=
  paint fun t : Point n m => t.card ≠ d ∧ gatesOpen m W t

theorem printable {d : ℕ} (N : 4*n+m+1 = 2^(b+1)) (h : d ≤ 4*n+m) :
    Uses b (candidate d m W) := by
  have ok := wall (I := Place n m) (f := candidate d m W) (d := d)
    (by rw [places]; exact h) (by intro x e; simp [candidate,paint_good,e])
  exact counter_iff.mpr ⟨_,toCounter (by rw [places]; exact N) ok⟩

theorem candidates (pos : 0 < n) :
    (candidate n m W = task m W ↔ ¬wins W false) ∧
    (candidate (3*n+m) m W = task m W ↔ ¬wins W true) := by
  have e (d) : candidate d m W = task m W ↔ ∀ t, gatesOpen m W t → t.card ≠ d := by
    constructor
    · intro eq t a
      have h := (paint_good (gatesOpen m W) t).mpr a
      change good (task m W) t at h
      rw [← eq,candidate,paint_good] at h
      exact h.1
    intro h
    apply congrArg paint
    funext t
    exact propext ⟨And.right,fun a => ⟨h t a,a⟩⟩
  rw [e,e]
  constructor
  · constructor
    · rintro h ⟨v,a⟩
      have eq := low_card m v
      exact h _ ⟨fun _ => ⟨v,a,rfl⟩,fun _ => by omega⟩ eq
    intro no t h eq
    obtain ⟨v,a,_⟩ := h.1 eq
    exact no ⟨v,a⟩
  constructor
  · rintro h ⟨v,a⟩
    have eq := high_card m v
    exact h _ ⟨fun _ => by omega,fun _ => ⟨v,a,rfl⟩⟩ eq
  intro no t h eq
  obtain ⟨v,a,_⟩ := h.2 eq
  exact no ⟨v,a⟩

theorem feasible (pos : 0 < n) (N : 4*n+m+1 = 2^(b+1)) :
    Uses b (task m W) ↔ ¬(wins W false ∧ wins W true) := by
  constructor
  · rintro h ⟨a,d⟩
    obtain ⟨p,c⟩ := counter_iff.mp h
    have cut := ofCounter (by rw [places]; exact N) c
    exact right pos cut d (left pos cut a)
  intro h
  have eq := candidates (m:=m) (W:=W) pos
  rcases not_and_or.mp h with a|d
  · rw [← eq.1.mpr a]
    exact printable N (by omega)
  rw [← eq.2.mpr d]
  exact printable N (by omega)

/-- The one bit that any returned circuit has to reveal. -/
theorem read (pos : 0 < n) (N : 4*n+m+1 = 2^(b+1))
    {p} (c : Counter b (task m W) p) {j} (a : wins W j) :
    decide (p (middle n m) ≤ 2*n) = j := by
  have cut := ofCounter (by rw [places]; exact N) c
  cases j
  · have h := left pos cut a
    rw [mid_card] at h
    exact decide_eq_false h.not_ge
  have h := right pos cut a
  rw [mid_card] at h
  exact decide_eq_true (not_lt.mp h)

end Knowing.OneLess
