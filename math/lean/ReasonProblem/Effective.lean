import ReasonProblem.FiniteSets
import Mathlib.Computability.Primrec.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-! Effective operations on finite set codes. -/
namespace ReasonProblem.HF
local infix:50 " ∈ₕ " => Mem
open Primrec

theorem exponential : Primrec₂ ((· ^ ·) : ℕ → ℕ → ℕ) :=
  Primrec₂.unpaired'.mp Nat.Primrec.pow

theorem membership : PrimrecRel Mem := by
  have test : PrimrecRel (fun i a : ℕ => a / 2 ^ i % 2 = 1) :=
    Primrec.eq.comp (nat_mod.comp (nat_div.comp snd
      (exponential.comp (const 2) fst)) (const 2)) (const 1)
  exact test.of_eq fun i a => by
    simp [Mem, members, Nat.mem_bitIndices, Nat.testBit_eq_decide_div_mod_eq]

theorem pairing : Primrec₂ pair := by
  have two : Primrec (fun x : ℕ => 2 ^ x) := exponential.comp (const 2) .id
  have h : Primrec₂ (fun x y : ℕ => if x = y then 2 ^ x else 2 ^ x + 2 ^ y) :=
    Primrec.ite (Primrec.eq.comp fst snd) (two.comp fst)
      (nat_add.comp (two.comp fst) (two.comp snd))
  apply h.of_eq
  intro x y
  by_cases e : x = y
  · simp [e,pair,pack]
  · simp [e,pair,pack]

variable {A : Type} [Primcodable A]

theorem bounded_sum {bound : A → ℕ} {g : A → ℕ → ℕ}
    (b : Primrec bound) (step : Primrec₂ g) :
    Primrec (fun a => ∑ i ∈ Finset.range (bound a), g a i) := by
  have run : Primrec₂ (fun (a : A) (p : ℕ × ℕ) => p.2 + g a p.1) :=
    nat_add.comp (snd.comp snd) (step.comp fst (fst.comp snd))
  apply (nat_rec' b (const 0) run).of_eq
  intro a
  induction bound a with
  | zero => simp
  | succ n ih => rw [Finset.sum_range_succ, ← ih]

/-- Form a set from any primitive recursive test and primitive recursive
strict bound, uniformly in the parameters. -/
theorem build {bound f : A → ℕ} {P : A → ℕ → Prop} (b : Primrec bound)
    (test : PrimrecRel P) (spec : ∀ a i, i ∈ₕ f a ↔ i < bound a ∧ P a i) :
    Primrec f := by
  classical
  have step : Primrec₂ (fun a i => if P a i then 2 ^ i else 0) :=
    Primrec.ite (test.comp fst snd) (exponential.comp (const 2) snd) (const 0)
  apply (bounded_sum b step).of_eq
  intro a
  rw [← Finset.sum_filter]
  have eq : (Finset.range (bound a)).filter (P a) = members (f a) := by
    ext i
    exact (Finset.mem_filter.trans (and_congr_left' Finset.mem_range)).trans (spec a i).symm
  rw [eq]
  exact repack _

theorem bounded_exists {bound : A → ℕ} {P : A → ℕ → Prop} (b : Primrec bound)
    (test : PrimrecRel P) : PrimrecPred fun a => ∃ i < bound a, P a i := by
  classical
  let f := fun a => pack ((Finset.range (bound a)).filter (P a))
  have spec (a : A) (i : ℕ) : i ∈ₕ f a ↔ i < bound a ∧ P a i := by simp [f]
  have pr := build b test spec
  apply ((Primrec.eq.comp pr (const 0)).not).of_eq
  intro a
  rw [extensionality]
  simp [spec, not_forall]

theorem effective_union : Primrec join := by
  have test : PrimrecRel (fun a x => ∃ b < a, b ∈ₕ a ∧ x ∈ₕ b) :=
    bounded_exists fst ((membership.comp snd (fst.comp fst)).and
      (membership.comp (snd.comp fst) snd))
  apply build Primrec.id test
  intro a x
  rw [union]
  exact ⟨fun ⟨b,h,m⟩ => ⟨(smaller m).trans (smaller h), b, smaller h,h,m⟩,
    fun ⟨_,b,_,h,m⟩ => ⟨b,h,m⟩⟩

theorem subset_bound {a b : ℕ} (h : ∀ x, x ∈ₕ b → x ∈ₕ a) : b ≤ a := by
  have le : pack (members b) ≤ pack (members a) :=
    Finset.sum_le_sum_of_subset (fun x hx => h x hx)
  simpa using le

theorem effective_power : Primrec power := by
  have bad : PrimrecRel (fun a b => ∃ x < b, x ∈ₕ b ∧ ¬ x ∈ₕ a) :=
    bounded_exists snd ((membership.comp snd (snd.comp fst)).and
      (membership.comp snd (fst.comp fst)).not)
  apply build (P := fun a b => ¬∃ x < b, x ∈ₕ b ∧ ¬ x ∈ₕ a) Primrec.succ (PrimrecPred.not bad)
  intro a b
  rw [powerset]
  constructor
  · exact fun h => ⟨Nat.lt_succ_of_le (subset_bound h),
      fun ⟨x,_,m,n⟩ => n (h x m)⟩
  exact fun h x m => Classical.byContradiction fun n => h.2 ⟨x,smaller m,m,n⟩

end ReasonProblem.HF
