import Knowing.CoreQuestions
import Knowing.SupportCover

/-! # Group testing the marked subsets, and membership of a projected output -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

variable {I V X Z A : Type}

inductive Queries (I : Type) where
  | leaf (S : Finset I)
  | ask (A : Finset I) (yes no : Queries I)

def Queries.within (t : ℕ) : ℕ → Queries I → Prop
  | _, .leaf S => S.card ≤ t
  | 0, .ask _ _ _ => False
  | q+1, .ask _ l r => l.within t q ∧ r.within t q

def Queries.answer (P : I → Prop) : Queries I → Finset I
  | .leaf S => S
  | .ask A l r => if ∃ i ∈ A, P i then l.answer P else r.answer P

theorem halve [DecidableEq I] {S : Finset I} {q t : ℕ} (fit : S.card ≤ 2^q*t) :
    ∃ T : Queries I, T.within t q ∧ ∀ P : I → Prop,
      (∃ i ∈ S, P i) → ∃ i ∈ T.answer P, P i := by
  induction q generalizing S with
  | zero => exact ⟨.leaf S,by simpa [Queries.within] using fit,fun _ h => h⟩
  | succ q ih =>
    let k := 2^q*t
    have b : S.card ≤ k + k := by simpa [k,pow_succ',two_mul,add_mul] using fit
    by_cases small : S.card ≤ k
    · obtain ⟨T,c,v⟩ := ih small
      refine ⟨.ask S T T,⟨c,c⟩,fun P ok => ?_⟩
      simpa [Queries.answer] using v P ok
    obtain ⟨U,sub,eq⟩ := exists_subset_card_eq (le_of_not_ge small)
    have f : (S \ U).card ≤ k := by rw [card_sdiff_of_subset sub,eq]; omega
    obtain ⟨l,p,left⟩ := ih eq.le
    obtain ⟨r,a,right⟩ := ih f
    refine ⟨.ask U l r,⟨p,a⟩,?_⟩
    intro P ok
    rw [Queries.answer]
    split
    · exact left P (by assumption)
    rename_i miss
    obtain ⟨i,h,y⟩ := ok
    exact right P ⟨i,mem_sdiff.mpr ⟨h,fun u => miss ⟨i,u,y⟩⟩,y⟩

/-- One SAT query with private copies of the variables suffices to test
whether any of the chosen subsets fails to have a satisfying assignment. -/
theorem group_query (F : I → Line V) (S : A → Finset I) (B : Finset A) :
    (∃ x ∈ B, Contradiction F (S x)) ↔
      ¬∃ v : A → V → Bool, ∀ x ∈ B, ∀ i ∈ S x, PrefixProof.TrueAt (v x) (F i) := by
  constructor
  · rintro ⟨x,h,c⟩ ⟨v,ok⟩
    exact c _ (ok _ h)
  contrapose!
  intro h
  have per (x : A) : ∃ v : V → Bool, x ∈ B → ∀ i ∈ S x, PrefixProof.TrueAt v (F i) := by
    by_cases hx : x ∈ B
    · have bad := h _ hx
      unfold Contradiction at bad
      push Not at bad
      obtain ⟨v,k⟩ := bad
      exact ⟨v,fun _ => k⟩
    exact ⟨fun _ => false, fun e => (hx e).elim⟩
  choose v ok using per
  exact ⟨v,ok⟩

/-- The counterexample for a candidate is an accepting input with
a different label. Under a unique output exactly one marked set fails. -/
theorem only_one (v : Z → Bool) (f : Z → X) (label : X → A) (y : X)
    (one : ∀ x, (∃ w, v w = true ∧ f w = x) ↔ x = y)
    (F : I → Line V) (S : A → Finset I)
    (valid : ∀ i, Contradiction F (S i) ↔
      Wins (fun j w => v w = true ∧ label (f w) ≠ j) i) :
    ∀ i, Contradiction F (S i) ↔ i = label y := by
  intro i
  rw [valid]
  constructor
  · obtain ⟨w,h,e⟩ := (one y).mpr rfl
    exact fun c => Classical.byContradiction fun ne => c ⟨w,h,by rwa [e,ne_comm]⟩
  rintro rfl ⟨w,h,k⟩
  exact k (congrArg label ((one (f w)).mp ⟨w,h,rfl⟩))

end Knowing.ProofCut
