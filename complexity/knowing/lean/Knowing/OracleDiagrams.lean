import Knowing.ClosedPatterns

/-! # Classifying all eventual implications on arbitrary linearly ordered times -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Cells

variable {α β : Type} [LinearOrder α]

def unbounded (D : α → Prop) := ∀ k, ∃ n ≥ k, D n

theorem one_cell [Nonempty α] [Fintype β] [Nonempty β] (f : α → β) {D : β → Prop}
    (h : unbounded (fun n => D (f n))) :
    ∃ u, D u ∧ unbounded (fun n => f n = u) := by
  by_contra! no
  have endAt (u : β) : ∃ k, ∀ n ≥ k, D u → f n ≠ u := by
    by_cases d : D u
    · have b := no u d
      unfold unbounded at b
      push Not at b
      obtain ⟨k,hk⟩ := b
      exact ⟨k,fun n le _ => hk n le⟩
    exact ⟨Classical.choice inferInstance,fun _ _ d' => (d d').elim⟩
  choose b hb using endAt
  obtain ⟨i,_,maxi⟩ := exists_max_image univ b univ_nonempty
  obtain ⟨n,hn,d⟩ := h (b i)
  exact hb (f n) n ((maxi _ (mem_univ _)).trans hn) d rfl

variable [Nonempty α] (r : α → Point)

def cells (w : Word) := unbounded (fun n => cut w.1 (r n) = w.2)

theorem compatible : Tree (cells r) where
  root := ⟨fun _ => false,fun k => ⟨k,le_rfl,Subsingleton.elim _ _⟩⟩
  parent m s le x large k := by
    obtain ⟨n,hn,e⟩ := large k
    exact ⟨n,hn,shorter le e⟩
  child k x h := by
    let D (u : Block (k+1)) := cut k (extend u) = cut k x
    have occ : unbounded (fun n => D (cut (k+1) (r n))) := by
      intro a
      obtain ⟨n,hn,e⟩ := h a
      exact ⟨n,hn,(cut_extend (Nat.le_succ k) (r n)).trans e⟩
    obtain ⟨u,ok,t⟩ := one_cell (fun n => cut (k+1) (r n)) (D:=D) occ
    refine ⟨extend u,Eq.symm ok,?_⟩
    rw [cut_self]
    exact t

theorem truth_table {m : ℕ} (D : Block m → Prop) :
    unbounded (fun n => D (cut m (r n))) ↔
      ∃ x, limit (cells r) x ∧ D (cut m x) := by
  constructor
  · intro h
    obtain ⟨u,d,occ⟩ := one_cell (fun n => cut m (r n)) (D:=D) h
    obtain ⟨x,hx,e⟩ := (represented (compatible r) u).mp occ
    exact ⟨x,hx,e.symm ▸ d⟩
  rintro ⟨x,hx,d⟩ k
  obtain ⟨n,hn,e⟩ := hx m k
  exact ⟨n,hn,(congrArg D e).mpr d⟩

theorem implication {m : ℕ} (U V : Block m → Prop) :
    (∃ k, ∀ n ≥ k, U (cut m (r n)) → V (cut m (r n))) ↔
      ∀ x, limit (cells r) x → U (cut m x) → V (cut m x) := by
  have eq := not_congr (truth_table r (fun u => U u ∧ ¬V u))
  unfold unbounded at eq
  push Not at eq
  exact eq

end Cells

end Knowing.MarkedOracle
