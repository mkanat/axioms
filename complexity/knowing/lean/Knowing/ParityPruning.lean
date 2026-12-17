import Knowing.ParityBands

/-! # Thinning a band by deleting a least touched address -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Fast Blocks Batch Hash

abbrev Pool (m : ℕ) := Bits m × Finset Word

variable {m : ℕ} (v : Board m) (p : Pool m)

def degree (v : Board m) (r : Bits m) (a : Word) :=
  (r.filter fun i => a ∈ v i).card

def discard (a : Word) : Pool m :=
  (p.1.filter fun i => a ∉ v i, p.2.erase a)

def prune : Pool m :=
  if ne : p.2.Nonempty then discard v p (argmin _ ne (degree v p.1)) else p

def repeatPrune : ℕ → Pool m
  | 0 => p
  | n+1 => prune v (repeatPrune n)

def thin (t : ℕ) := repeatPrune v p (p.2.card-2*t)

def Keeps (v : Board m) (p r : Pool m) : Prop :=
  r.1 ⊆ p.1 ∧ r.2 ⊆ p.2 ∧ ∀ i ∈ r.1, v i ∩ p.2 ⊆ r.2

theorem keeps (n : ℕ) : Keeps v p (repeatPrune v p n) ∧
    (repeatPrune v p n).2.card = p.2.card - n := by
  induction n with
  | zero => exact ⟨⟨Subset.rfl,Subset.rfl,fun i _ => inter_subset_right⟩,by simp [repeatPrune]⟩
  | succ n ih =>
    obtain ⟨⟨rows,cols,inc⟩,card⟩ := ih
    rw [repeatPrune,prune]
    split
    next ne =>
      let s := repeatPrune v p n
      let a := argmin _ ne (degree v s.1)
      have mem : a ∈ s.2 := (mem_filter.mp (picked _ (has_minima ne _))).1
      refine ⟨⟨(filter_subset ..).trans rows,(erase_subset ..).trans cols,?_⟩,?_⟩
      · intro i hi c hc
        obtain ⟨hi,no⟩ := mem_filter.mp hi
        exact mem_erase.mpr ⟨fun e => no (e ▸ (mem_inter.mp hc).1),inc i hi hc⟩
      change (s.2.erase a).card = _
      rw [card_erase_of_mem mem,show s.2.card = _ from card]
      omega
    next no =>
      rw [not_nonempty_iff_eq_empty.mp no,card_empty] at card
      exact ⟨⟨rows,cols,inc⟩,by rw [not_nonempty_iff_eq_empty.mp no,card_empty]; omega⟩

theorem least_degree (ne : p.2.Nonempty) {h : ℕ}
    (sparse : ∀ i ∈ p.1, (v i ∩ p.2).card ≤ h) :
    degree v p.1 (argmin _ ne (degree v p.1)) * p.2.card ≤ h * p.1.card := by
  let a := argmin _ ne (degree v p.1)
  calc
    _ = ∑ _c ∈ p.2, degree v p.1 a := by simp [mul_comm,a]
    _ ≤ ∑ c ∈ p.2, degree v p.1 c := sum_le_sum (least _ ne _)
    _ = ∑ c ∈ p.2, ∑ i ∈ p.1, if c ∈ v i then 1 else 0 := by simp [degree]
    _ = ∑ i ∈ p.1, (v i ∩ p.2).card := by
      rw [sum_comm]
      simp [inter_comm]
    _ ≤ ∑ _i ∈ p.1, h := sum_le_sum sparse
    _ = _ := by simp [mul_comm]

theorem survivors (ne : p.2.Nonempty) {h : ℕ}
    (sparse : ∀ i ∈ p.1, (v i ∩ p.2).card ≤ h) :
    (p.2.card - h) * p.1.card ≤ p.2.card * (prune v p).1.card := by
  let a := argmin _ ne (degree v p.1)
  have both : degree v p.1 a + (prune v p).1.card = p.1.card := by
    rw [prune,dite_eq_left ne]
    exact card_filter_add_card_filter_not _
  have le : degree v p.1 a * p.2.card ≤ h * p.1.card := least_degree v p ne sparse
  rw [Nat.sub_mul,Nat.sub_le_iff_le_add]
  nlinarith [congrArg (p.2.card * ·) both]

theorem ratio {r s u t h : ℕ} (hu : 0 < u) (enough : 4*t*u.descFactorial h ≤ r*t^h)
    (loss : (u-h)*r ≤ u*s) : 4*t*(u-1).descFactorial h ≤ s*t^h := by
  have identity : u * (u-1).descFactorial h = (u-h) * u.descFactorial h := by
    rw [← Nat.descFactorial_succ]
    cases u with
    | zero => omega
    | succ u => exact (Nat.succ_descFactorial_succ u h).symm
  apply Nat.le_of_mul_le_mul_left _ hu
  calc
    _ = (u-h)*(4*t*u.descFactorial h) := by rw [← mul_assoc,mul_comm u,mul_assoc,identity]; ring
    _ ≤ (u-h)*(r*t^h) := Nat.mul_le_mul_left _ enough
    _ ≤ _ := by rw [← mul_assoc,← mul_assoc]; exact Nat.mul_le_mul_right _ loss


theorem saves {h t : ℕ} (sparse : ∀ i ∈ p.1, (v i ∩ p.2).card ≤ h)
    (start : 4*t*p.2.card.descFactorial h ≤ p.1.card * t^h)
    (n : ℕ) (le : n ≤ p.2.card) :
    4*t*(repeatPrune v p n).2.card.descFactorial h ≤ (repeatPrune v p n).1.card * t^h := by
  induction n with
  | zero => exact start
  | succ n ih =>
    let r := repeatPrune v p n
    obtain ⟨⟨rows,cols,_⟩,card⟩ := keeps v p n
    have pos : 0 < r.2.card := by change 0 < (repeatPrune v p n).2.card; omega
    have bound := survivors v r (card_pos.mp pos) (h:=h) fun i hi =>
      (card_le_card (inter_subset_inter (Subset.rfl) cols)).trans (sparse i (rows hi))
    have eq : (repeatPrune v p (n+1)).2.card = r.2.card - 1 := by
      rw [(keeps v p _).2,show r.2.card = _ from card]
      omega
    rw [eq]
    exact ratio pos (ih (by omega)) bound

theorem thin_bound {h t B S : ℕ} (pos : 0 < t) (size : h ≤ t) (ts : t ≤ S)
    (pow : B^h ≤ S) (few : p.2.card ≤ t * B) (many : 4*S^2 ≤ p.1.card)
    (sparse : ∀ i ∈ p.1, (v i ∩ p.2).card ≤ h) :
    Keeps v p (thin v p t) ∧ (thin v p t).2.card ≤ 2*t ∧ 4*t ≤ (thin v p t).1.card := by
  unfold thin
  obtain ⟨kept,card⟩ := keeps v p (p.2.card-2*t)
  refine ⟨kept,by omega,?_⟩
  by_cases le : p.2.card ≤ 2*t
  · rw [Nat.sub_eq_zero_of_le le,repeatPrune]
    exact le_trans (Nat.mul_le_mul_left 4 (ts.trans (by nlinarith : S ≤ S^2))) many
  have start : 4*t*p.2.card.descFactorial h ≤ p.1.card*t^h := by
    calc
      _ ≤ 4*S*(t*B)^h := Nat.mul_le_mul (Nat.mul_le_mul_left 4 ts)
        ((Nat.descFactorial_le_pow ..).trans (Nat.pow_le_pow_left few _))
      _ = 4*S*B^h*t^h := by rw [mul_pow]; ring
      _ ≤ 4*S*S*t^h := Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ pow)
      _ ≤ _ := Nat.mul_le_mul_right _ (by rw [sq,← mul_assoc] at many; exact many)
  apply Nat.le_of_mul_le_mul_right _ (pow_pos pos h)
  refine le_trans (Nat.mul_le_mul_left _ ?_)
    (saves v p sparse start (p.2.card-2*t) (Nat.sub_le ..))
  exact le_trans (Nat.pow_le_pow_left (by omega) _) (Nat.pow_sub_le_descFactorial ..)

end Knowing.SparseParity
