import Knowing.AdviceAgreement

/-! # What changes in an adaptive decision tree after moving marked entries -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

/-- A finite binary decision tree. The sample determining the tree can include
both an input and a random tape. -/
inductive Visit (K : Type) where
  | give (b : Bool)
  | ask (k : K) (next : Bool → Visit K)

namespace Visit
variable {K : Type}

def run (o : K → Bool) : Visit K → Bool
  | .give b => b
  | .ask k next => (next (o k)).run o

def within : Visit K → ℕ → Prop
  | .give _, _ => True
  | .ask _ _, 0 => False
  | .ask _ next, d+1 => ∀ b, (next b).within d

def path (o : K → Bool) : Visit K → Finset K
  | .give _ => ∅
  | .ask k next => insert k ((next (o k)).path o)

theorem cost (o : K → Bool) {t : Visit K} {d : ℕ} (ok : t.within d) :
    (t.path o).card ≤ d := by
  induction t generalizing d with
  | give b => simp [path]
  | ask k next ih =>
    cases d with
    | zero => exact False.elim ok
    | succ d =>
      rw [path]
      exact (card_insert_le ..).trans (Nat.succ_le_succ (ih (o k) (ok _)))

theorem constant {o a : K → Bool} (t : Visit K) (same : ∀ k ∈ t.path o, o k = a k) :
    t.run o = t.run a := by
  induction t with
  | give b => rfl
  | ask k next ih =>
    rw [run,run,← same k (by simp [path])]
    exact ih _ (fun j hj => same _ (mem_insert_of_mem hj))

theorem paid {o a : K → Bool} {S : Finset K} (t : Visit K)
    (changed : ∀ k, o k ≠ a k → k ∈ S) (answer : Bool) :
    (if t.run a = answer then 1 else (0:ℕ)) ≤
    (if t.run o = answer then 1 else 0) + ((t.path o) ∩ S).card := by
  by_cases eq : t.run o = t.run a
  · rw [eq]
    omega
  have some : ((t.path o) ∩ S).Nonempty := by
    by_contra empty
    apply eq
    apply t.constant
    intro k hk
    exact Classical.byContradiction fun ne => empty ⟨k,mem_inter.mpr ⟨hk,changed k ne⟩⟩
  have := card_pos.mpr some
  split <;> omega

variable {I W X : Type} [Fintype W] [Fintype X] [Fintype I]

/-- Count distinct probes to each candidate summed over samples and advice.
Summing over candidates charges at most one item to each probe. -/
def mass (f : I → X → Visit K) (o : K → Bool) (mark : W → K) (w : W) :=
  ∑ i, ∑ x, if mark w ∈ (f i x).path o then 1 else (0:ℕ)

theorem budget (f : I → X → Visit K) (o : K → Bool) {mark : W → K}
    (inj : Function.Injective mark) (q : I → ℕ) (ok : ∀ i x, (f i x).within (q i)) :
    ∑ w, mass f o mark w ≤ Fintype.card X * ∑ i, q i := by
  have charge (i : I) (x : X) :
      (univ.filter (fun w => mark w ∈ (f i x).path o)).card ≤ q i := by
    rw [← card_image_of_injective _ inj]
    refine (card_le_card ?_).trans (cost o (ok i x))
    intro k hk
    obtain ⟨w,h,rfl⟩ := mem_image.mp hk
    exact (mem_filter.mp h).2
  unfold mass
  rw [sum_comm,mul_sum]
  apply sum_le_sum
  intro i _
  rw [sum_comm]
  simpa only [← sum_filter,sum_const,smul_eq_mul,mul_one,card_univ] using
    (show (∑ x, ∑ w, if mark w ∈ (f i x).path o then 1 else (0:ℕ)) ≤
        ∑ _x : X, q i from sum_le_sum fun x _ => by
          simpa [← sum_filter] using charge i x)

end Visit

end Knowing.MarkedOracle
