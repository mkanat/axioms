import Knowing.DetectorTails

/-! # A code with few reads at every output -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Hash Batch SparseParity
variable {n u m g d : ℕ}

theorem masks_budget {s : ℕ} (fit : n ≤ g^d) (small : s ≤ g*u) :
    (n^s)^4 ≤ 2^(4*(d*g^2*u)) := by
  have h : n ≤ (2^g)^d := fit.trans (Nat.pow_le_pow_left Nat.lt_two_pow_self.le _)
  refine (Nat.pow_le_pow_left (Nat.pow_le_pow_left h _) _).trans ?_
  repeat rw [← pow_mul]
  rw [← mul_assoc g d,← mul_assoc (g*d)]
  exact Nat.pow_le_pow_right (by decide)
    ((Nat.mul_le_mul_right 4 (Nat.mul_le_mul_left (g*d) small)).trans_eq (by ring : g*d*(g*u)*4 = 4*(d*g^2*u)))

theorem row_budget (pg : 2 ≤ g) (fit : n ≤ g^d) : n^3 ≤ 2^(64*(d*g^2)) := by
  have h : n ≤ (2^g)^d := fit.trans (Nat.pow_le_pow_left Nat.lt_two_pow_self.le _)
  refine (Nat.pow_le_pow_left h _).trans ?_
  repeat rw [← pow_mul]
  apply Nat.pow_le_pow_right (by decide)
  have e : 3*g ≤ 64*g^2 := by nlinarith
  exact (le_of_eq (by ring : g*(d*3)=d*(3*g))).trans
    ((Nat.mul_le_mul_left d e).trans_eq (by ring : d*(64*g^2)=64*(d*g^2)))

theorem rare_detector (pg : 2 ≤ g) (pu : 0 < u) (hn : 2 ≤ n) (fit : n ≤ g^d) :
    ∃ f : Fin (64*(d*g^2*u)) → Column n u,
      Detects (fun j => rareColumn (f j)) g u (128*(d*g^2)) 8 := by
  let W := d*g^2*u
  let I := Fin (64*W) → Column n u
  let R := fun (s : Bits n) (a : Column n u) => ¬ parity s (rareColumn a) = true
  let P := fun (s : Bits n) (f : I) =>
    (u ≤ s.card ∧ s.card ≤ g*u) ∧ 56*W ≤ Advice.count fun i => R s (f i)
  let Q := fun (x : Fin n) (f : I) => 128*(d*g^2) ≤ Advice.count fun i => rareColumn (f i) x = true
  let : Nonempty (Fin (2*u)) := ⟨⟨0,by omega⟩⟩
  have both (s : Bits n) :
      Advice.count (fun a : Column n u => parity s (rareColumn a) = true) +
        Advice.count (R s) = Fintype.card (Column n u) := by
    rw [Advice.count_card,Advice.count_card,card_filter_add_card_filter_not,card_univ]
  have few (s : Bits n) (_ : s.Nonempty) : (n^s.card)^4*Advice.count (P s) ≤ Fintype.card I := by
    by_cases ok : u ≤ s.card ∧ s.card ≤ g*u
    · have h := rare_hit pu s ok.1
      have low : 4*Advice.count (R s) ≤ 3*Fintype.card (Column n u) := by
        have := both s
        omega
      refine (Nat.mul_le_mul (masks_budget fit ok.2) ?_).trans (many_zeros _ low W)
      exact Advice.count_mono fun _ e => e.2
    simp [P,ok,Advice.count]
  have sparse (x : Fin n) : n^3 * Advice.count (Q x) ≤ Fintype.card I := by
    refine (Nat.mul_le_mul_right _ (row_budget pg fit)).trans ?_
    unfold Q I W
    rw [← mul_assoc 64 (d*g^2) u,show 128*(d*g^2) = 2*(64*(d*g^2)) by ring]
    exact too_many_hits _ pu (rare_row pu x) (64*(d*g^2))
  obtain ⟨f,hit,cap⟩ := select_detector P Q hn few sparse
  refine ⟨f,fun x => (lt_of_not_ge (cap x)).le,fun s lo hi => ?_⟩
  have lt : Advice.count (fun i => R s (f i)) < 56*W :=
    lt_of_not_ge (fun h => hit s (card_pos.mp (pu.trans_le lo)) ⟨⟨lo,hi⟩,h⟩)
  rw [Advice.count_card] at lt
  have total := card_filter_add_card_filter_not (s:=univ) (fun i => parity s (rareColumn (f i)) = true)
  rw [card_univ,Fintype.card_fin] at total
  rw [Fintype.card_fin,Advice.count_card]
  unfold R at lt
  unfold W at *
  omega

theorem output_code (pg : 2 ≤ g) (pd : 0 < d) (hn : 2 ≤ n) (fit : n ≤ g^d) :
    Balanced n ((d+1)*(128*(d*g^2))) ((d+1)*8*2) := by
  have each (j : Fin (d+1)) := rare_detector pg (by positivity : 0 < g^j.val) hn fit
  choose f good using each
  let A := fun j : Fin (d+1) => Fin (64*(d*g^2*g^j.val))
  apply assemble (A:=A) (C:=64*(d*g^2)) pg fit (by positivity)
    (by decide) (fun j i => rareColumn (f j i)) _ good
  intro j
  simp only [A,Fintype.card_fin]
  ring

end Knowing.Encoder
