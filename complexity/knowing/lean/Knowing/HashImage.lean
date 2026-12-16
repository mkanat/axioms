import Knowing.GreedyHash
import Mathlib.Algebra.BigOperators.Group.Finset.Sigma
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith

/-!
# Two image bounds from the collision count

A single large list fills the range. With a family of smaller lists,
some label hits a strict majority. All multiplicities are within lists.
-/

noncomputable section
namespace Knowing.Hash
open Finset
open scoped Classical

variable {I L G : Type}

def clash (f : L → G) (s : Finset L) :=
  (s.offDiag.filter (fun p => f p.1 = f p.2)).card

def load (f : L → G) (s : Finset L) (v : G) := (s.filter (fun i => f i = v)).card

theorem scatter (f : L → G) (s : Finset L) :
    ∑ v ∈ s.image f, load f s v ^ 2 = s.card + clash f s := by
  let t := s.offDiag.filter (fun p => f p.1 = f p.2)
  have hk : ∀ p ∈ t, f p.1 ∈ s.image f :=
    fun _ h => mem_image_of_mem _ (mem_offDiag.mp (mem_filter.mp h).1).1
  have ht : clash f s = ∑ v ∈ s.image f, (t.filter (fun p => f p.1 = v)).card :=
    card_eq_sum_card_fiberwise hk
  conv_rhs => lhs; rw [card_eq_sum_card_image f]
  rw [ht,← sum_add_distrib]
  refine sum_congr rfl fun v _ => ?_
  have eq : t.filter (fun p => f p.1 = v) = (s.filter (fun i => f i = v)).offDiag := by
    ext ⟨a,b⟩
    simp only [t,mem_filter,mem_offDiag]
    grind
  rw [eq,offDiag_card]
  unfold load
  generalize (s.filter (fun i => f i = v)).card = n
  rw [sq,Nat.add_sub_of_le (Nat.le_mul_self _)]

theorem cauchy (f : L → G) (s : Finset L) :
    s.card^2 ≤ (s.image f).card * (s.card + clash f s) := by
  have h := sum_mul_sq_le_sq_mul_sq (s.image f) (fun _ => 1) (load f s)
  have e : ∑ v ∈ s.image f, load f s v = s.card := (card_eq_sum_card_image f s).symm
  simpa only [one_mul,one_pow,sum_const,Nat.nsmul_eq_mul,mul_one,e,scatter] using h

theorem holes (f : L → G) (s : Finset L) :
    2*s.card ≤ 2*(s.image f).card + clash f s := by
  have step (v : G) : 3*load f s v ≤ 2+load f s v ^ 2 := by
    generalize load f s v = n
    by_cases h : n ≤ 1
    · rcases (show n = 0 ∨ n = 1 by omega) with e|e <;> simp [e]
    nlinarith
  have h := sum_le_sum (s:=s.image f) (fun v _ => step v)
  have e : ∑ v ∈ s.image f, load f s v = s.card := (card_eq_sum_card_image f s).symm
  rw [← mul_sum,e,sum_add_distrib,sum_const,Nat.nsmul_eq_mul,scatter] at h
  omega

variable [AddCommGroup G] [Fintype G] [Fintype I] [Fast.Code G] [Fast.Code I]

def requests (A : L → Finset (Finset I)) (Q : Finset L) :=
  Q.sigma fun i => (A i).offDiag

def code (A : L → Finset (Finset I)) (Q : Finset L) : I → G :=
  greedy (fun j => j.2.1) (fun j => j.2.2) (Fast.ordered univ) (requests A Q)

theorem energy (A : L → Finset (Finset I)) (Q : Finset L)
    {k : ℕ} (sz : ∀ i ∈ Q, (A i).card = k) :
    Fintype.card G * (∑ i ∈ Q, clash (value (code (G:=G) A Q)) (A i)) ≤
      Q.card * (k*k-k) := by
  have eq : (requests A Q).card = Q.card * (k*k-k) := by
    unfold requests
    rw [card_sigma]
    exact (sum_congr rfl (fun i hi => by rw [offDiag_card,sz i hi])).trans (by
      rw [sum_const,Nat.nsmul_eq_mul])
  have b := bound (G:=G) (fun j => j.2.1) (fun j => j.2.2) (Fast.ordered univ) (requests A Q) (by
    intro j hj
    have ne := (mem_offDiag.mp (mem_sigma.mp hj).2).2.2
    by_contra! h
    exact ne (Finset.ext (fun i => h i (by simp))))
  rw [eq] at b
  unfold collisions requests at b
  rw [filter_sigma,card_sigma] at b
  exact b

def single (s : Finset (Finset I)) : I → G := code (fun _ : Unit => s) {()}

private theorem fill_count {k b p t : ℕ} (pos : 0 < b) (size : b^2 ≤ k)
    (budget : b*t ≤ k*k-k) (cs : k^2 ≤ p*(k+t)) : b ≤ p := by
  by_contra! h
  have hk : 0 < k := lt_of_lt_of_le (by positivity) size
  have eq : b*t + k ≤ k*k := by
    have := Nat.le_mul_self k
    omega
  have base : b*(k^2 + (k+t)) ≤ b*(b*(k+t)) :=
    Nat.mul_le_mul_left b (by nlinarith [Nat.mul_le_mul_right (k+t) (show p+1 ≤ b from h)])
  nlinarith [Nat.mul_le_mul_left b eq,Nat.mul_le_mul_right k size]

theorem full (s : Finset (Finset I)) (big : Fintype.card G ^ 2 ≤ s.card) :
    s.image (value (single (G:=G) s)) = univ := by
  have h : Fintype.card G * clash (value (single (G:=G) s)) s ≤ s.card*s.card-s.card := by
    simpa only [single,sum_singleton,card_singleton,one_mul] using
      energy (G:=G) (fun _ : Unit => s) {()} (fun _ _ => rfl)
  exact eq_univ_of_card _ (Nat.le_antisymm (card_le_univ _)
    (fill_count Fintype.card_pos big h (cauchy _ _)))


def hits (A : L → Finset (Finset I)) (Q : Finset L) (c : I → G) (z : G) :=
  Q.filter (fun i => z ∈ (A i).image (value c))

omit [Fintype I] [Fast.Code I] [Fast.Code G] in
theorem total (A : L → Finset (Finset I)) (Q : Finset L) (c : I → G) :
    ∑ z, (hits A Q c z).card = ∑ i ∈ Q, ((A i).image (value c)).card := by
  calc
    _ = ∑ z, ∑ i ∈ Q, if z ∈ (A i).image (value c) then 1 else 0 := by
      refine sum_congr rfl fun z _ => ?_
      rw [← sum_filter,← card_eq_sum_ones]; rfl
    _ = _ := by
      rw [sum_comm]
      refine sum_congr rfl fun i _ => ?_
      rw [← sum_filter,← card_eq_sum_ones,filter_mem_eq_inter,univ_inter]

theorem majority (A : L → Finset (Finset I)) (Q : Finset L)
    (nonempty : Q.Nonempty) (sz : ∀ i ∈ Q, (A i).card = Fintype.card G) :
    let c := code (G:=G) A Q
    (∃ i ∈ Q, Fintype.card G < 2*((A i).image (value c)).card) ∧
    (∃ z, Q.card < 2*(hits A Q c z).card) := by
  let c := code (G:=G) A Q
  let b := Fintype.card G
  have pos : 0 < b := Fintype.card_pos
  have cost : (∑ i ∈ Q, clash (value c) (A i)) + Q.card ≤ b * Q.card := by
    apply Nat.le_of_mul_le_mul_left _ pos
    rw [mul_add]
    have h := energy (G:=G) A Q sz
    have e : Q.card * (b*b-b) + b * Q.card = b * (b * Q.card) := by
      rw [mul_comm b Q.card,← mul_add,Nat.sub_add_cancel (Nat.le_mul_self _)]
      ring
    exact (Nat.add_le_add_right h _).trans_eq e
  have lower : b*Q.card < 2*∑ i ∈ Q, ((A i).image (value c)).card := by
    have term (i : L) (hi : i ∈ Q) :
        2*b ≤ 2*((A i).image (value c)).card + clash (value c) (A i) := by
      simpa only [sz i hi] using holes (value c) (A i)
    have h := sum_le_sum (s:=Q) term
    rw [sum_const,Nat.nsmul_eq_mul,sum_add_distrib,← mul_sum] at h
    have e : Q.card * (2*b) = 2*(b*Q.card) := by ring
    rw [e] at h
    have := card_pos.mpr nonempty
    omega
  constructor
  · by_contra! h
    have u := sum_le_sum (s:=Q) h
    rw [sum_const,Nat.nsmul_eq_mul,← mul_sum,mul_comm Q.card] at u
    exact (Nat.not_le.mpr lower) u
  by_contra! h
  have u := sum_le_sum (s:=univ) (fun i _ => h i)
  rw [sum_const,Nat.nsmul_eq_mul,card_univ,← mul_sum,total] at u
  exact (Nat.not_le.mpr lower) u

end Knowing.Hash
