import Knowing.ReadTrees

/-! # Eliminating one probe shared by several comparisons -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {I A : Type} {M : I → Finset A} {S T : Finset I} {a : A}
  {f : I → Prop} {p n m : ℕ} {ps : List ℕ}

def fixedBit (M : I → Finset A) (a : A) (S : Finset I) :=
  ∀ x ∈ S, ∀ y ∈ S, a ∈ M x ↔ a ∈ M y

def agrees (M : I → Finset A) (U : Finset A) (S : Finset I) :=
  ∀ a ∈ U, fixedBit M a S

def constantOn (f : I → Prop) (S : Finset I) :=
  ∀ x ∈ S, ∀ y ∈ S, f x ↔ f y

/-- At a round the next questions may depend on the *whole* preceding transcript.
We only require correctness on the specified catalog of tables. -/
def reads (M : I → Finset A) (f : I → Prop) : List ℕ → Finset I → Prop
  | [], S => constantOn f S
  | p::ps, S => ∃ U : Finset A, U.card ≤ p ∧
      ∀ T ⊆ S, agrees M U T → reads M f ps T

/-- If two answers differ, one of the marks on the two tables suffices
to make progress, whichever way we fix its value. -/
def rank (M : I → Finset A) (f : I → Prop) : ℕ → Finset I → Prop
  | 0, S => constantOn f S
  | n+1, S => ∀ x ∈ S, ∀ y ∈ S, ¬ (f x ↔ f y) →
      ∃ a ∈ M x ∪ M y, ∀ T ⊆ S, fixedBit M a T → rank M f n T

def score : List ℕ → ℕ
  | [] => 0
  | p::ps => p * (score ps + 1) + score ps

theorem score_prod (ps : List ℕ) :
    score ps + 1 = (ps.map (· + 1)).prod := by
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    rw [score,List.map_cons,List.prod_cons,← ih,add_mul,one_mul,add_assoc]

theorem fixedBit.mono (h : fixedBit M a S) (sub : T ⊆ S) : fixedBit M a T :=
  fun x hx y hy => h x (sub hx) y (sub hy)

theorem reads.mono (h : reads M f ps S) (sub : T ⊆ S) : reads M f ps T := by
  cases ps with
  | nil => exact fun x hx y hy => h x (sub hx) y (sub hy)
  | cons p ps =>
    obtain ⟨U,small,rest⟩ := h
    exact ⟨U,small,fun V incl => rest V (incl.trans sub)⟩

theorem rank.raise (h : rank M f n S) (le : n ≤ m) : rank M f m S := by
  induction n generalizing m S with
  | zero =>
    cases m with
    | zero => exact h
    | succ m => exact fun x hx y hy d => False.elim (d (h x hx y hy))
  | succ n ih =>
    cases m with
    | zero => omega
    | succ m =>
      intro x hx y hy d
      obtain ⟨b,hb,rest⟩ := h x hx y hy d
      exact ⟨b,hb,fun V sub bit => ih (rest V sub bit) (by omega)⟩

def misses (M : I → Finset A) (U : Finset A) (S : Finset I) :=
  ∀ x ∈ S, ∀ a ∈ U, a ∉ M x

theorem misses.same {U : Finset A} (h : misses M U S) : agrees M U S :=
  fun a ha x hx y hy => iff_of_false (h x hx a ha) (h y hy a ha)


/-- Charge the residual problem on an entirely unmarked first round separately.
Fixing any probe in that round can increase this residual cost up to m. -/
theorem merge {U : Finset A} {r : ℕ} (small : U.card ≤ p)
    (later : ∀ T ⊆ S, agrees M U T → rank M f m T)
    (blank : ∀ T ⊆ S, misses M U T → rank M f r T) :
    rank M f (p * (m+1) + r) S := by
  induction p generalizing S U r with
  | zero =>
    have empty : U = ∅ := card_eq_zero.mp (by omega)
    rw [zero_mul,zero_add]
    exact blank S (Subset.refl _) (by simp [misses,empty])
  | succ p previous =>
    induction r generalizing S with
    | _ =>
      rw [Nat.add_zero,Nat.succ_mul,← Nat.add_assoc]
      intro x hx y hy different
      by_cases hit : ∃ a ∈ M x ∪ M y, a ∈ U
      · obtain ⟨a,ha,inU⟩ := hit
        refine ⟨a,ha,fun T sub bit => ?_⟩
        have bound : (U.erase a).card ≤ p := by rw [card_erase_of_mem inU]; omega
        have tail (V) (hV : V ⊆ T) (same : agrees M (U.erase a) V) : rank M f m V := by
          apply later V (hV.trans sub)
          intro b hb
          by_cases e : b = a
          · rw [e]; exact bit.mono hV
          exact same b (mem_erase.mpr ⟨e,hb⟩)
        exact (previous bound tail (fun V hv nop => tail V hv nop.same)).raise
          (by omega)
      let W := S.filter fun z => ∀ a ∈ U, a ∉ M z
      have no : misses M U W := fun z hz => (mem_filter.mp hz).2
      have left : x ∈ W := mem_filter.mpr ⟨hx,fun a ha h =>
        hit ⟨a,mem_union_left _ h,ha⟩⟩
      have right : y ∈ W := mem_filter.mpr ⟨hy,fun a ha h =>
        hit ⟨a,mem_union_right _ h,ha⟩⟩
      have cost := blank W (filter_subset _ _) no
      first
        | exact False.elim (different (cost x left y right))
        | obtain ⟨a,ha,fix⟩ := cost x left y right different
          refine ⟨a,ha,fun T sub bit => ?_⟩
          rename_i ih
          rw [← Nat.succ_mul]
          apply ih (fun V incl => later _ (incl.trans sub))
          intro V hV nop
          exact fix V (fun z hz => mem_filter.mpr ⟨sub (hV hz),nop z hz⟩) (bit.mono hV)

theorem reads.rank_bound (h : reads M f ps S) : rank M f (score ps) S := by
  induction ps generalizing S with
  | nil => exact h
  | cons p ps ih =>
    obtain ⟨U,small,tail⟩ := h
    exact merge small (fun T sub same => ih (tail T sub same))
      (fun T sub nop => ih (tail T sub nop.same))

end Knowing.Comparison
