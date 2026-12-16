import Knowing.TileTest

/-! # A pairwise verifier for a vector of sums -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

abbrev Place (L J : ℕ) := Fin L × Fin J
abbrev Label (W Y : Type) (B : ℕ) := W × (Fin B → Y)

variable {I Y W : Type} [AddCommMonoid Y] {L J B : ℕ}
  (pos : I ↪ Fin J × Fin B) (step : Fin L → W → I → Y)

/-- A role is one coefficient block and one batch of positions. Its label
stores the block and the incoming sums in the batch. -/
def grid : Verifier I Y (Place L J) (Label W Y B) where
  between := fun u z v w =>
    (u.1 = v.1 → z.1 = w.1) ∧
    (u.1.val + 1 = v.1.val → ∀ i, (pos i).1 = u.2 → (pos i).1 = v.2 →
      w.2 (pos i).2 = z.2 (pos i).2 + step u.1 z.1 i)
  output := fun u z i a => (pos i).1 = u.2 →
    (u.1.val = 0 → z.2 (pos i).2 = 0) ∧
    (u.1.val + 1 = L → z.2 (pos i).2 + step u.1 z.1 i = a)

def running (w : Fin L → W) (n : ℕ) (i : I) : Y :=
  ∑ l : Fin L, if l.val < n then step l (w l) i else 0

theorem ran (w : Fin L → W) (i : I) :
    running step w L i = ∑ l, step l (w l) i := by simp [running]

theorem run_add (w : Fin L → W) (l : Fin L) (i : I) :
    running step w (l.val+1) i = running step w l.val i + step l (w l) i := by
  have split (u : Fin L) : (if u.val < l.val+1 then step u (w u) i else 0) =
      (if u.val < l.val then step u (w u) i else 0) +
      (if l = u then step u (w u) i else 0) := by
    by_cases eq : l = u
    · simp [eq]
    have ne : l.val ≠ u.val := fun he => eq (Fin.ext he)
    simp [eq,show u.val < l.val+1 ↔ u.val < l.val by omega]
  simp only [running,split,sum_add_distrib]
  simp

def labelAt (w : Fin L → W) (p : Place L J) : Label W Y B :=
  (w p.1,fun b => Function.extend pos (running step w p.1.val) (fun _ => 0) (p.2,b))

theorem label_hit (w : Fin L → W) (p : Place L J) (i : I) (row : (pos i).1 = p.2) :
    (labelAt pos step w p).2 (pos i).2 = running step w p.1.val i := by
  simp only [labelAt,← row,Prod.mk.eta]
  exact pos.injective.extend_apply _ _ i

theorem grid_complete (w : Fin L → W) (a : I → Y)
    (sumEq : ∀ i, ∑ l, step l (w l) i = a i) : (grid pos step).accept a := by
  refine ⟨labelAt pos step w,fun u v _ => ⟨fun e => congrArg w e,?_⟩,?_⟩
  · intro next i hu hv
    rw [label_hit _ _ _ v i hv,label_hit _ _ _ u i hu,← next,run_add]
    rfl
  intro u i same
  rw [label_hit _ _ _ u i same]
  refine ⟨fun zero => by simp [zero,running],fun last => ?_⟩
  change running step w _ i + step u.1 (w u.1) i = a i
  rw [← run_add,last,ran,sumEq]


theorem grid_iff (lpos : 0 < L) (jpos : 0 < J) (a : I → Y) :
    (grid pos step).accept a ↔ ∃ w : Fin L → W, ∀ i, ∑ l, step l (w l) i = a i := by
  refine ⟨?_,fun ⟨w,ok⟩ => grid_complete pos step w a ok⟩
  rintro ⟨z,between,out⟩
  let j : Fin J := ⟨0,jpos⟩
  let w (l : Fin L) := (z (l,j)).1
  have consistent (l : Fin L) (k : Fin J) : (z (l,k)).1 = w l := by
    by_cases eq : k = j
    · subst k; rfl
    exact (between (l,k) (l,j) (by simp [eq])).1 rfl
  refine ⟨w,fun i => ?_⟩
  let u (l : Fin L) : Place L J := (l,(pos i).1)
  have same (l : Fin L) : (z (u l)).1 = w l := consistent _ _
  have inductionStep (n : ℕ) (lt : n < L) :
      (z (u ⟨n,lt⟩)).2 (pos i).2 = running step w n i := by
    induction n with
    | zero =>
      rw [show running step w 0 i = 0 by simp [running]]
      exact (out (u ⟨0,lt⟩) i rfl).1 rfl
    | succ n ih =>
      let r : Fin L := ⟨n,Nat.lt_of_succ_lt lt⟩
      let s : Fin L := ⟨n+1,lt⟩
      have ne : u r ≠ u s := fun e =>
        Nat.ne_of_lt (Nat.lt_succ_self n) (congrArg (fun t => t.1.val) e)
      have take := (between _ _ ne).2 rfl i rfl rfl
      change (z (u s)).2 (pos i).2 = running step w (r.val+1) i
      rw [take,same,run_add,ih]
  let r : Fin L := ⟨L-1,by omega⟩
  have last : r.val + 1 = L := by dsimp [r]; omega
  have claim := (out (u r) i rfl).2 last
  rw [same,show (z (u r)).2 (pos i).2 = running step w r.val i from inductionStep _ r.isLt] at claim
  change running step w r.val i + step r (w r) i = _ at claim
  rwa [← run_add,last,ran] at claim

end Knowing.Packing
