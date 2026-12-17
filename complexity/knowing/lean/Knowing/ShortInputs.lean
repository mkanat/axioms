import Knowing.MajorityMaps

/-! # A code with few wires at every input -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Hash Batch SparseParity

variable {n u g d B : ℕ}

def maps (f : Fin (2*(16*d)) → Draw n B) (p : Fin (2*(16*d)) × Fin B) (i : Fin n) :=
  decide (p.2 = f p.1 i)

theorem maps_few (f : Fin (2*(16*d)) → Draw n B) (x : Fin n) :
    Advice.count (fun i => maps f i x = true) ≤ 32*d := by
  rw [Advice.count_prod]
  simp [maps,Advice.count]
  omega

theorem plenty (f : Fin (2*(16*d)) → Draw n B) (s : Bits n) (good : ¬depleted s f) :
    16*d*s.card ≤ 2 * Advice.count (fun i => parity s (maps f i) = true) := by
  let G := univ.filter fun i => ¬ missed s (f i)
  have a : 16*d ≤ G.card := by
    rw [depleted,Advice.count_card] at good
    have total := card_filter_add_card_filter_not (s:=univ) (fun i => missed s (f i))
    rw [card_univ,Fintype.card_fin] at total
    unfold G
    omega
  rw [Advice.count_prod,mul_sum]
  have one (i) (hi : i ∈ G) :
      s.card ≤ 2 * Advice.count (fun j => parity s (maps f (i,j)) = true) := by
    rw [Advice.count_card]
    exact le_of_not_gt (mem_filter.mp hi).2
  refine (Nat.mul_le_mul_right _ a).trans ?_
  rw [← smul_eq_mul,← sum_const]
  exact (sum_le_sum one).trans (sum_le_sum_of_subset (subset_univ _))

theorem sparse_layer (pg : 2 ≤ g) (pu : 0 < u)
    (hn : 2 ≤ n) (fit : n ≤ g^d) :
    ∃ f : Fin (2*(16*d)) → Draw n (16*(256*g)*(g*u)),
      Detects (maps f) g u (32*d) (16384*g^2) := by
  let B := 16*(256*g)*(g*u)
  have pb : 0 < B := by unfold B; positivity
  let : Nonempty (Fin B) := ⟨⟨0,pb⟩⟩
  let I := Fin (2*(16*d)) → Draw n B
  let P := fun (s : Bits n) (f : I) => s.card ≤ g*u ∧ depleted s f
  have thin (s : Bits n) (ne : s.Nonempty) :
      (n^s.card)^4 * Advice.count (P s) ≤ Fintype.card I := by
    by_cases ok : s.card ≤ g*u
    · exact (Nat.mul_le_mul_left _ (Advice.count_mono (Q:=depleted s) fun _ h => h.2)).trans
        (depleted_count s ne pb pg (Nat.mul_le_mul_left _ ok) fit)
    simp [P,ok,Advice.count]
  obtain ⟨f,h,_⟩ := select_detector P (fun _ _ => False) hn thin (by simp [Advice.count])
  refine ⟨f,maps_few f,fun s lo hi => ?_⟩
  have yes := plenty f s fun h0 => h s (card_pos.mp (pu.trans_le lo)) ⟨hi,h0⟩
  rw [Fintype.card_prod,Fintype.card_fin,Fintype.card_fin]
  calc
    _ = 8192*g^2 * (16*d*u) := by ring
    _ ≤ 8192*g^2 * (2 * Advice.count (fun i => parity s (maps f i) = true)) :=
      Nat.mul_le_mul_left _ ((Nat.mul_le_mul_left _ lo).trans yes)
    _ = _ := by ring

theorem input_code (pg : 2 ≤ g) (pd : 0 < d) (hn : 2 ≤ n) (fit : n ≤ g^d) :
    Balanced n ((d+1)*(32*d)) ((d+1)*(16384*g^2)*2) := by
  have each (j : Fin (d+1)) := sparse_layer pg (by positivity : 0 < g^j.val) hn fit
  choose f good using each
  let A := fun j : Fin (d+1) => Fin (2*(16*d)) × Fin (16*(256*g)*(g*g^j.val))
  apply assemble (A:=A) (C:=2*(16*d)*(16*(256*g)*g)) pg fit (by positivity)
    (by positivity) (fun j => maps (f j)) _ good
  intro j
  simp only [A,Fintype.card_prod,Fintype.card_fin]
  ring

end Knowing.Encoder
