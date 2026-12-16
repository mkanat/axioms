import Knowing.SeedCompiler

/-! # Fitting all the query groups and reply words under one polynomial -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

open Probes

structure Fits (a : ℕ → Addresses) (q : ℕ → ℕ) (b r t w m d : ℕ) : Prop where
  enough : ∀ l ≤ b, q l ≤ d * w
  many : Fintype.card (Slot w) * (joint a b).card < m
  budget : 3 * volume (Fin m) (Slot w) d ≤ 2^t
  labels : width (Fin m) (Masks w) d * t < 2^r
  pos : 0 < t

variable {n m d c : ℕ}

theorem slot_size (w) : Fintype.card (Slot w) = w * 2^w := by
  unfold Slot
  rw [Fintype.card_prod,Hash.labels,Fintype.card_fin]

theorem slot_cap (n) : Fintype.card (Slot (logWidth n)) ≤ (n+2)^3 := by
  rw [slot_size,show 3=1+2 by decide,pow_add,pow_one]
  exact Nat.mul_le_mul (clog_le _) (log_double _)

theorem big_pool (cap : 2*m ≤ (n+2)^c) (large : c*d ≤ n+2) :
    3 * volume (Fin m) (Slot (logWidth n)) d ≤ 2^need n := by
  let s := Fintype.card (Slot (logWidth n))
  have small : 2*m ≤ 2^((n+2)*c) := cap.trans (by
    rw [pow_mul]
    exact Nat.pow_le_pow_left (Nat.lt_pow_self (by decide : 1 < 2)).le _)
  have top : ((n+2)*c*s)*d ≤ (n+2)^5 := by
    calc
      _ = (n+2)*(c*d)*s := by ring
      _ ≤ (n+2)*(n+2)*(n+2)^3 := Nat.mul_le_mul (Nat.mul_le_mul_left _ large) (slot_cap _)
      _ = _ := by ring
  have final : 2+((n+2)*c*s)*d ≤ need n := by
    have more : 2 ≤ (n+2)^5 :=
      (show 2 ≤ n+2 by omega).trans (Nat.le_self_pow (by decide) _)
    unfold need
    rw [pow_succ]
    have upper := Nat.mul_le_mul_left ((n+2)^5) (show 2 ≤ n+2 by omega)
    omega
  unfold volume shrinkage
  rw [Fintype.card_fin]
  apply (Nat.mul_le_mul (show 3 ≤ 2^2 by decide)
    (Nat.pow_le_pow_left (Nat.pow_le_pow_left small s) d)).trans
  rw [← pow_mul,← pow_mul,← pow_add,← mul_assoc ((n+2)*c)]
  exact Nat.pow_le_pow_right (by decide) final

variable {V : Type} {e : V → Word} {b : V → ℕ} {q : ℕ → ℕ} {a : ℕ → Addresses}

theorem question_count (cap : Sized e b) (few : ∀ n, q n ≤ c * logWidth n) :
    ∃ d, ∀ i, ∀ l ≤ b i, q l ≤ d * logWidth (e i).length := by
  obtain ⟨p,hp⟩ := cap.add (constSized 2)
  obtain ⟨k,_,le⟩ := poly_exponent p
  refine ⟨c*k,fun i l hl => (few l).trans ?_⟩
  rw [mul_assoc]
  exact Nat.mul_le_mul_left _ (log_poly ((Nat.add_le_add_right hl 2).trans
    ((hp i).trans (le _))))

theorem joint_bound (cap : Sized e b) (light : Sized unary (fun n => (a n).card)) :
    Sized e (fun i => (joint a (b i)).card) := by
  obtain ⟨p,hp⟩ := light
  obtain ⟨f,fast,le⟩ := cap.majorant
  have poly : Sized unary (fun n => p.eval n) := ⟨p,fun _ => by simp [length_unary]⟩
  obtain ⟨g,cost,top⟩ := poly.majorant
  apply ((cap.add (constSized 1)).mul (cost.pull f fast.write).bound).le
  intro i
  exact joint_size fun j hj => (hp j).trans ((p.monotone_eval_nat
    (by simpa only [length_unary] using hj.trans (le i))).trans (top _))

theorem log_cost {n : V → ℕ} (time : E e n) :
    E e (fun i => logWidth (n i)) ∧ Sized e (fun i => 2^logWidth (n i)) :=
  ⟨(time.add (fixed 2)).clog,(time.add (fixed 2)).round.bound⟩


/-- Choose the label length last. The bound b may already include the
length of the compilation at *any* proposed label length. -/
theorem fit {b : widthArg V → ℕ} (cap : Sized (widthInput e) b)
    (few : ∀ n, q n ≤ c * logWidth n) (light : Sized unary (fun n => (a n).card)) :
    ∃ d, ∃ r w m : V → ℕ, E e r ∧ E e w ∧ E e m ∧
      Sized e (fun i => 2^r i) ∧ Sized e (fun i => 2^w i) ∧
      ∀ i, Fits a q (b ⟨i,r i⟩) (r i) (lengthFor e ⟨i,r i⟩) (w i) (m i) d := by
  let base := widthInput e
  let W := fun x => logWidth (scale e x)
  obtain ⟨d,ask⟩ := question_count cap few
  obtain ⟨clock,count⟩ := log_cost (input base).length
  have rooms : Sized base (fun x => Fintype.card (Slot (W x))) :=
    (clock.bound.mul count).le (fun _ => (slot_size _).le)
  obtain ⟨m,cost,le⟩ := ((rooms.mul (joint_bound cap light)).add (constSized 1)).majorant
  obtain ⟨p,hp⟩ := ((fixed 2).mul cost).bound
  obtain ⟨C,_,poly⟩ := poly_exponent p
  let leaves := fun x => width (Fin (m x)) (Masks (W x)) d * lengthFor e x
  have total : Sized base leaves := by
    apply (((cost.bound.mul count).pow d).mul (need_cost (input base).length).bound).le
    intro x
    unfold leaves width
    rw [Fintype.card_prod,Fintype.card_fin,Hash.labels]
  obtain ⟨step,rnd⟩ := log_cost (show E unary (fun i => i) from input unary)
  obtain ⟨n,fast,tall⟩ := (total.add (constSized (2^(C*d)))).fit step rnd
  let r := fun i => logWidth (n i)
  let j := fun i => (⟨i,r i⟩ : widthArg V)
  have rc : E e r := step.pull _ fast.write
  have repr : E e (fun i => base (j i)) := ((input e).pair rc).write
  refine ⟨d,r,_,_,rc,clock.pull j repr,cost.pull j repr,
    ((step.pow_two rnd).pull n fast.write).bound,((clock.pow_two count).pull j repr).bound,?_⟩
  intro i
  have enough : leaves (j i)+2^(C*d) < 2^r i :=
    (tall i).trans_lt ((show n i < n i + 2 by omega).trans_le (Nat.le_pow_clog (by decide) _))
  have large : C*d < r i := (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mp
    ((Nat.le_add_left _ _).trans_lt enough)
  have bigger : r i ≤ scale e (j i) := by
    change r i ≤ (put (e i,r i)).length
    rw [pair_length,length_nat]
    omega
  exact ⟨ask (j i),le (j i),big_pool ((hp (j i)).trans (poly _))
    ((large.le.trans bigger).trans (Nat.le_add_right _ _)),
    (Nat.le_add_right _ _).trans_lt enough,by unfold lengthFor need; positivity⟩

end Knowing.RoundProof
