import Knowing.ProbeRank

/-! # Simulation of a batch program with some table entries fixed -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {A I : Type} {M : I → Finset A} {f : I → Prop} {S : Finset I} {ps : List ℕ}
  {n m : ℕ} {U T K Y : Finset A}

inductive Program (A : Type) where
  | stop (b : Bool)
  | ask (U : Finset A) (tail : Finset A → Program A)

namespace Program

def fits : Program A → List ℕ → Prop
  | stop _, [] => True
  | ask U tail, p::ps => U.card ≤ p ∧ ∀ V, (tail V).fits ps
  | _, _ => False

def out : Program A → Finset A → Bool
  | stop b, _ => b
  | ask U tail, T => (tail (U ∩ T)).out T

def path : Program A → Finset A → Finset A
  | stop _, _ => ∅
  | ask U tail, T => U ∪ (tail (U ∩ T)).path T

theorem fits.length {P : Program A} (ok : P.fits ps) (T : Finset A) :
    (P.path T).card ≤ ps.sum := by
  induction P generalizing ps with
  | stop => simp [path]
  | ask U next ih =>
    cases ps with
    | nil => contradiction
    | cons p ps =>
      rw [path,List.sum_cons]
      exact (card_union_le ..).trans (Nat.add_le_add ok.1 (ih _ (ok.2 _)))

/-- A simulation on Y, a subset of T, suffices unless some address asked in
the simulation belongs to T and is still unfixed. -/
theorem missed (P : Program A) (sub : Y ⊆ T) (known : K ∩ T ⊆ Y)
    (diff : P.out T ≠ P.out Y) : ∃ a ∈ T, a ∈ P.path Y \ K := by
  induction P with
  | stop b => exact False.elim (diff rfl)
  | ask U next ih =>
    rw [path]
    by_cases eq : U ∩ T = U ∩ Y
    · rw [out,out,eq] at diff
      obtain ⟨a,ha,mem⟩ := ih _ diff
      exact ⟨a,ha,mem_sdiff.mpr ⟨mem_union_right _ (mem_sdiff.mp mem).1,(mem_sdiff.mp mem).2⟩⟩
    have missing : ¬ U ∩ T ⊆ Y := by
      intro h
      exact eq (Subset.antisymm (subset_inter inter_subset_left h)
        (inter_subset_inter (Subset.refl U) sub))
    obtain ⟨a,ha,no⟩ := not_subset.mp missing
    obtain ⟨hU,hT⟩ := mem_inter.mp ha
    exact ⟨a,hT,mem_sdiff.mpr ⟨mem_union_left _ hU,
      fun hk => no (known (mem_inter.mpr ⟨hk,hT⟩))⟩⟩

def put (a : A) (b : Bool) (Y : Finset A) := if b then insert a Y else Y

/-- Number of addresses that can successively be fixed on the current
simulated transcript, regardless of the values to which we fix them. -/
def steps (P : Program A) : ℕ → Finset A → Finset A → Prop
  | 0, K, Y => P.path Y ⊆ K
  | n+1, K, Y => ∀ a ∈ P.path Y \ K, ∀ b : Bool, steps P n (insert a K) (put a b Y)

theorem steps.raise {P : Program A} (h : P.steps n K Y) (le : n ≤ m) :
    P.steps m K Y := by
  induction n generalizing m K Y with
  | zero =>
    cases m with
    | zero => exact h
    | succ m => exact fun a ha => False.elim ((mem_sdiff.mp ha).2 (h (mem_sdiff.mp ha).1))
  | succ n ih =>
    cases m with
    | zero => omega
    | succ m => exact fun a ha b => ih (h a ha b) (by omega)

end Program

theorem compile (h : reads M f ps S) :
    ∃ P : Program A, P.fits ps ∧ ∀ i ∈ S, (P.out (M i) = true ↔ f i) := by
  induction ps generalizing S with
  | nil =>
    refine ⟨.stop (decide (∃ i ∈ S, f i)),trivial,fun i hi => ?_⟩
    rw [Program.out,decide_eq_true_eq]
    exact ⟨fun ⟨j,hj,yes⟩ => (h j hj i hi).mp yes,fun yes => ⟨i,hi,yes⟩⟩
  | cons p ps ih =>
    obtain ⟨U,size,rest⟩ := h
    let F (V : Finset A) := S.filter fun i => U ∩ M i = V
    have same (V : Finset A) : agrees M U (F V) := by
      intro a ha x hx y hy
      have e := (mem_filter.mp hx).2.trans (mem_filter.mp hy).2.symm
      simpa [ha] using (show a ∈ U ∩ M x ↔ a ∈ U ∩ M y by rw [e])
    choose tail ok eq using fun V => ih (rest (F V) (filter_subset ..) (same V))
    exact ⟨.ask U tail,⟨size,ok⟩,fun i hi => eq _ i (mem_filter.mpr ⟨hi,rfl⟩)⟩

end Knowing.Comparison
