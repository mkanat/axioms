import Knowing.TupleScale

/-! # Bounding the number of small vertex sets and the number of possible covers -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck

variable {x j a m b u c w n k : ℕ}

theorem Window.choose (g : Window x j a) (uc : u ≤ c) (size : n ≤ x^c) (below : x^u ≤ k) :
    (n+k).choose k ≤ (x^(c-u+1))^k := by
  have cap : n ≤ x^(c-u)*k := by
    apply size.trans
    apply le_trans _ (Nat.mul_le_mul_left _ below)
    rw [← pow_add,Nat.sub_add_cancel uc]
  have more := Nat.le_mul_of_pos_left k (pow_pos g.pos (c-u))
  apply volume_estimate ((pow_pos g.pos u).trans_le below) (Nat.le_add_left ..)
  rw [pow_succ',mul_assoc]
  have h := g.high
  exact le_trans (by omega) (Nat.mul_le_mul_right _ (by omega : 6 ≤ x))

namespace Band
variable (h : Band m b a u c w) (g : Window x j a)
include h g

theorem few (i : Vector (x^a)) :
    ((hrGraph 2 (x^a) i).card + x^u).choose (x^u) ≤
      (x^(8*m-2))^(batch (x^u) m) := by
  rw [hrGraph_card]
  have z := h.inside
  apply (g.choose (by omega : u ≤ a+1) g.rows le_rfl).trans
  rw [show a+1-u+1 = 8*m+2 by omega,← pow_mul,← pow_mul]
  exact Nat.pow_le_pow_right g.pos (h.cover_exp _)

theorem many (size : n ≤ x^c) :
    (n+2*batch (x^u) m).choose (2*batch (x^u) m) ≤
      x^((c-u+1)*(2*batch (x^u) m)) := by
  have le := h.orders
  rw [pow_mul x (c-u+1)]
  exact g.choose (by omega : u ≤ c) size ((Nat.le_add_right _ _).trans (Nat.le_mul_of_pos_left _ (by decide : 0 < 2)))

theorem sample_cost (size : n ≤ x^c) :
    reserve (x^w) * ((n+2*batch (x^u) m).choose (2*batch (x^u) m) *
      (3^depth j a * (2*bins (Vector (x^a))))) ≤ (x^(a-w-3))^(x^u) := by
  have ord := h.orders
  obtain ⟨mle,le,_,_⟩ := h.fit g
  have high := (g.far.trans (g.power (by omega : 1 ≤ w))).trans le
  have ex := h.sample_exp mle
  rw [← mul_assoc _ (3^depth j a),mul_comm _ (2*bins _),← mul_assoc]
  apply (Nat.mul_le_mul (g.small_cost ord.1)
    (Nat.mul_le_mul (h.many g size) g.branching)).trans
  rw [← pow_add,← pow_add,← pow_mul x (a-w-3)]
  exact Nat.pow_le_pow_right g.pos (by omega)

theorem slots (size : n ≤ x^c) : n^2 ≤ x^(3*a) := by
  apply (Nat.pow_le_pow_left size _).trans
  rw [← pow_mul,mul_comm c]
  exact Nat.pow_le_pow_right g.pos h.orders.2.2.2.2.2

theorem budget (size : n ≤ x^c) : Nonempty (TableBudget (x^a) n (x^w) (reserve (x^w))) := by
  obtain ⟨wp,wle,_,ule,_,_⟩ := h.orders
  have p := g.pos
  have d := pow_pos p u
  have s := h.slots g size
  refine ⟨⟨g.mainNoise w,x^(a-w-3),x^u,batch (x^u) m,x^(8*m-2),depth j a,
    table_flat g.big,g.scale (by omega),by positivity,(h.fit g).2.1,
    Nat.mul_le_mul_left 2 (h.fit g).2.2.1,g.enough_levels s,by positivity,
    d.trans_le (Nat.le_add_right _ _),h.few g,h.room g,g.levels w,
    h.sample_cost g size,g.finish_cost wp (by omega),?_⟩⟩
  exact g.false_cost (pow_pos g.pos _) s

end Band

end Knowing.Packing.Smaller
