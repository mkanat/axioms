import Knowing.WholeGate

/-! # A single monotone graph oracle can be replaced at small error -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset

variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {n t Z q D : ℕ} {P : I → Finset X} {f : Edge n → Test X}

/-- The elementary inequalities needed at each oracle. The same parameters
are used for every gate, regardless of its depth. -/
structure Budget (P : I → Finset X) (q D n t Z : ℕ) where
  a : Noise D
  K : ℕ
  d : ℕ
  r : ℕ
  B : ℕ
  h : ℕ
  flat : Flat P q D
  scale : K*a.R ≤ q
  pos : 0 < K
  le : t ≤ d
  twice : 2*d ≤ D
  cap : n^2 < 2^h
  start : 0 < B
  tuples : 0 < r
  few : ∀ i, ((P i).card + d).choose d ≤ B^r
  room : h*B*d ≤ D
  levels : rate a.p (h+1) ≤ 1/4
  first : Z * ((n+2*r).choose (2*r) * (3^h * (2*bins I))) ≤ K^d
  last : Z * (2*bins I) ≤ K^t
  false_hit : (Z:ℝ)*(((Fintype.card X + t).choose t : ℝ)*(slack n h a.eps+a.eps)) ≤ 1

def approx (Z t : ℕ) (P : I → Finset X) (g u : Test X) :=
  narrow t u ∧
  (∃ A : Finset I, Z * A.card ≤ 2 * Fintype.card I ∧ ∀ i, i ∉ A → g (P i) → u (P i)) ∧
  (Z:ℝ) * bernProb univ (1/4) (fun Y => u Y ∧ ¬g Y) ≤ 1

theorem scale_loss {A : Finset I} {L U : ℕ} (pos : 0 < U)
    (step : U * A.card ≤ L * loss I)
    (room : Z * (L * (2*bins I)) ≤ U) : Z*A.card ≤ Fintype.card I := by
  apply Nat.le_of_mul_le_mul_left _ pos
  rw [mul_left_comm]
  apply (Nat.mul_le_mul_left Z step).trans
  rw [loss,← mul_assoc L,← mul_assoc Z]
  exact Nat.mul_le_mul_right _ room

theorem replace_gate (c : Budget P q D n t Z) (F : Choice n) (good : ∀ i, narrow t (f i)) :
    ∃ u, approx Z t P (gate F f) u := by
  let g := gate F f
  have mon : Monotone g := fun _ _ sub => gate_mono (fun i => (good i).1 sub)
  have eps := c.a.tiny
  have se : 0 ≤ slack n c.h c.a.eps := by unfold slack; positivity
  have sp := spurious c.a.pos.le c.a.one c.levels mon (add_nonneg se eps.le) t
  refine ⟨_,small_trigger c.a.p (c.h+1) (slack n c.h c.a.eps+c.a.eps) t g,?_,
    (mul_le_mul_of_nonneg_left sp (by positivity)).trans c.false_hit⟩
  obtain ⟨A,ca,ua⟩ := all_local c.a c.flat c.scale c.pos good c.le c.twice c.r c.cap
  obtain ⟨B,cb,ub⟩ := shorten c.a c.flat c.scale c.pos mon se t c.h
  refine ⟨A ∪ B,?_,?_⟩
  · have x : Z*A.card ≤ Fintype.card I :=
      scale_loss (pow_pos c.pos _) (L:=(n+2*c.r).choose (2*c.r)*3^c.h)
        (by rwa [mul_assoc]) (by rw [mul_assoc _ _ (2*bins I)]; exact c.first)
    have y : Z*B.card ≤ Fintype.card I :=
      scale_loss (pow_pos c.pos _) (L:=1) (by rwa [one_mul]) (by rw [one_mul]; exact c.last)
    apply (Nat.mul_le_mul_left Z (card_union_le A B)).trans
    rw [mul_add,two_mul]
    exact Nat.add_le_add x y
  intro i clean yes
  simp only [mem_union,not_or] at clean
  exact ub i clean.2 ((ua i clean.1).combine good c.cap c.start c.tuples (c.few i) c.room yes)

end Knowing.Packing.Smaller
