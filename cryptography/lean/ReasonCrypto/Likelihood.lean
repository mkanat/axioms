import Mathlib.Data.Fintype.BigOperators
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.BigOperators.Field

/-! Finite qualitative likelihood and perfect secrecy.
The comparison rules concern events in a choice procedure. They are
additional hypotheses, independent of the Similarity relation in Space. -/
namespace ReasonCrypto

open Finset
variable {K : Type*} [DecidableEq K]

/-- Read le A B as "A is at most as likely as B". -/
structure Ranking (K : Type*) [DecidableEq K] where
  le : Finset K → Finset K → Prop
  total : ∀ a b, le a b ∨ le b a
  trans : ∀ {a b c}, le a b → le b c → le a c
  possible : ∀ a, ¬ le {a} ∅
  cancel : ∀ {s t u}, Disjoint s u → Disjoint t u →
    (le (s ∪ u) (t ∪ u) ↔ le s t)

namespace Ranking
variable (r : Ranking K)

/-- The procedure has enough symmetries to take any elementary case to
any other while preserving all comparisons of individual cases. -/
def SymmetricCases : Prop :=
  ∀ x y : K, ∃ g : Equiv.Perm K, g x = y ∧
    ∀ i j : K, r.le {g i} {g j} ↔ r.le {i} {j}

/-- Any permutation preserves the distance table of an equidistant stage. -/
theorem equalDistances {d : K → K → ℝ} {u : ℝ}
    (same : ∀ i j, d i j = if i = j then 0 else u) (g : Equiv.Perm K) (i j : K) :
    d (g i) (g j) = d i j := by
  simp only [same, g.injective.eq_iff]

/-- If comparisons depend only on the distance table and respect
renaming, an equidistant stage supplies all required symmetries. -/
theorem fromDistances {d : K → K → ℝ} {u : ℝ}
    (same : ∀ i j, d i j = if i = j then 0 else u)
    (respect : ∀ g : Equiv.Perm K, (∀ i j, d (g i) (g j) = d i j) →
      ∀ i j : K, r.le {g i} {g j} ↔ r.le {i} {j}) : r.SymmetricCases := by
  intro x y
  exact ⟨Equiv.swap x y, Equiv.swap_apply_left x y,
    respect _ (equalDistances same _)⟩

/-- A deterministic selection that respects those same symmetries
cannot distinguish one particular point in a nontrivial stage. -/
theorem noFixedChoice [Nontrivial K] {d : K → K → ℝ} {u : ℝ}
    (same : ∀ i j, d i j = if i = j then 0 else u) (x : K)
    (fixed : ∀ g : Equiv.Perm K, (∀ i j, d (g i) (g j) = d i j) → g x = x) :
    False := by
  obtain ⟨y,ne⟩ := exists_ne x
  exact ne ((Equiv.swap_apply_left x y).symm.trans
    (fixed (Equiv.swap x y) (equalDistances same _)))

theorem oneCase [Fintype K] (h : r.SymmetricCases) (x y : K) :
    r.le {x} {y} := by
  obtain ⟨g,rfl,hg⟩ := h x y
  rcases r.total {x} {g x} with hxy | hyx
  · exact hxy
  have chain (n : ℕ) : r.le {(g ^ (n+1)) x} {g x} := by
    induction n with
    | zero => simpa using (r.total {g x} {g x}).elim id id
    | succ n ih =>
      rw [pow_succ']
      exact r.trans ((hg _ _).mpr ih) ((hg _ _).mpr hyx)
  obtain ⟨n,hn⟩ := Nat.exists_eq_succ_of_ne_zero (orderOf_pos g).ne'
  have hn' : orderOf g = n + 1 := hn
  have last := chain n
  rw [← hn', pow_orderOf_eq_one] at last
  exact last

private theorem step (s t : Finset K) (a : K) (hs : a ∉ s) (ht : a ∉ t) :
    r.le (insert a s) (insert a t) ↔ r.le s t := by
  simpa [union_comm _ ({a} : Finset K)] using
    r.cancel (disjoint_singleton_right.mpr hs) (disjoint_singleton_right.mpr ht)

private theorem replaceOne [Fintype K] (h : r.SymmetricCases)
    {s : Finset K} {x y : K} (hx : x ∉ s) (hy : y ∉ s) :
    r.le (insert x s) (insert y s) := by
  simpa using (r.cancel (disjoint_singleton_left.mpr hx)
    (disjoint_singleton_left.mpr hy)).mpr (r.oneCase h x y)

private theorem least (t : Finset K) : r.le ∅ t := by
  induction t using Finset.induction_on with
  | empty => exact (r.total ∅ ∅).elim id id
  | insert b t hb ih =>
    have h0 := (r.total ∅ {b}).resolve_right (r.possible b)
    have add := (r.cancel (disjoint_empty_left t) (disjoint_singleton_left.mpr hb)).mpr h0
    exact r.trans ih (by simpa using add)

/-- Comparisons of events are forced by counts. No numerical weights
are assumed in the premises. -/
theorem bySize [Fintype K] (h : r.SymmetricCases) (s t : Finset K) :
    r.le s t ↔ s.card ≤ t.card := by
  induction s using Finset.induction_on generalizing t with
  | empty => simpa using r.least t
  | insert a s ha ih =>
    by_cases ht : t = ∅
    · subst t
      have add := (r.cancel (disjoint_empty_left ({a} : Finset K))
        (disjoint_singleton_right.mpr ha)).mpr (r.least s)
      have le : r.le {a} (insert a s) := by simpa [union_comm] using add
      exact iff_of_false (fun bad => r.possible a (r.trans le bad)) (by simp)
    obtain ⟨b,hb,absent⟩ : ∃ b ∈ t, a ∉ t.erase b := by
      by_cases at' : a ∈ t
      · exact ⟨a,at',notMem_erase _ _⟩
      obtain ⟨b,hb⟩ := nonempty_iff_ne_empty.mpr ht
      exact ⟨b,hb,fun e => at' (mem_of_mem_erase e)⟩
    have forward := r.replaceOne h (notMem_erase b t) absent
    have backward := r.replaceOne h absent (notMem_erase b t)
    rw [insert_erase hb] at forward backward
    rw [show r.le (insert a s) t ↔ r.le (insert a s) (insert a (t.erase b)) from
        ⟨fun le => r.trans le forward,fun le => r.trans le backward⟩,
        r.step _ _ _ ha absent, ih, card_insert_of_notMem ha, card_erase_of_mem hb]
    have := card_pos.mpr (nonempty_iff_ne_empty.mpr ht)
    omega

/-- Existence of a normalized additive representation, constructed from
the ranking theorem rather than assumed. -/
theorem uniform [Fintype K] [Nonempty K] (h : r.SymmetricCases) :
    (∑ _ : K, (1 : ℝ) / Fintype.card K) = 1 ∧
    ∀ s t, r.le s t ↔ (∑ _ ∈ s, (1 : ℝ) / Fintype.card K) ≤
                        ∑ _ ∈ t, (1 : ℝ) / Fintype.card K := by
  have pos : (0 : ℝ) < Fintype.card K := Nat.cast_pos.mpr Fintype.card_pos
  constructor
  · rw [← sum_div]
    simp [pos.ne']
  intro s t
  rw [← sum_div, ← sum_div, div_le_div_iff_of_pos_right pos, r.bySize h]
  simp

/-- Any normalized sum of weights that gives these comparisons must
assign the same specific mass to each event. -/
theorem uniqueMass [Fintype K] [Nonempty K] (h : r.SymmetricCases)
    (w : K → ℝ) (norm : ∑ k, w k = 1)
    (rep : ∀ s t, r.le s t ↔ (∑ k ∈ s, w k) ≤ ∑ k ∈ t, w k)
    (s : Finset K) : ∑ k ∈ s, w k = (s.card : ℝ) / Fintype.card K := by
  obtain ⟨a⟩ := ‹Nonempty K›
  have tie (x y : K) : w x ≤ w y := by
    simpa using (rep _ _).mp (r.oneCase h x y)
  have same (k : K) : w k = w a := le_antisymm (tie k a) (tie a k)
  have total : (Fintype.card K : ℝ) * w a = 1 := by
    simpa [same] using norm
  have pos : (Fintype.card K : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_pos.ne'
  calc
    _ = (s.card : ℝ) * w a := by simp [same]
    _ = _ := by
      rw [eq_div_iff pos, mul_assoc, mul_comm (w a), total, mul_one]

end Ranking

section Secrecy
variable {M C : Type*} [Fintype M]

/-- Marginal probability of an observation with the given likelihoods. -/
noncomputable def evidence (prior chance : M → ℝ) :=
  ∑ m, prior m * chance m

/-- The posterior equals the prior for every message, including those
of prior weight zero. Apply only to a reachable record. -/
def Unchanged (prior chance : M → ℝ) : Prop :=
  ∀ m, prior m * chance m / evidence prior chance = prior m

theorem constantChance {prior chance : M → ℝ} (norm : ∑ m, prior m = 1)
    (same : ∀ a b, chance a = chance b) (observed : evidence prior chance ≠ 0) :
    Unchanged prior chance := by
  intro m
  have e : evidence prior chance = chance m := by
    unfold evidence
    simp_rw [fun x => same x m]
    rw [← sum_mul, norm, one_mul]
  rw [div_eq_iff observed,e]

theorem necessary {prior chance : M → ℝ} (support : ∀ m, prior m ≠ 0)
    (observed : evidence prior chance ≠ 0) (secret : Unchanged prior chance) (a b : M) :
    chance a = chance b := by
  have eq (m : M) := mul_left_cancel₀ (support m) ((div_eq_iff observed).mp (secret m))
  exact (eq a).trans (eq b).symm

variable [Fintype K] [DecidableEq C]

def choices (enc : K → M → C) (c : C) (m : M) :=
  univ.filter (fun k => enc k m = c)

noncomputable def chanceOf (enc : K → M → C) (w : K → ℝ) (c : C) (m : M) :=
  ∑ k ∈ choices enc c m, w k

/-- A common choice procedure for all messages, with equal counts
for the particular record, suffices for every normalized prior. -/
theorem balanced [Nonempty K] (r : Ranking K) (h : r.SymmetricCases)
    (w : K → ℝ) (norm : ∑ k, w k = 1)
    (rep : ∀ s t, r.le s t ↔ (∑ k ∈ s, w k) ≤ ∑ k ∈ t, w k)
    (enc : K → M → C) (c : C)
    (counts : ∀ a b, (choices enc c a).card = (choices enc c b).card)
    (prior : M → ℝ) (hn : ∑ m, prior m = 1)
    (obs : evidence prior (chanceOf enc w c) ≠ 0) :
    Unchanged prior (chanceOf enc w c) := by
  apply constantChance hn _ obs
  intro a b
  unfold chanceOf
  rw [r.uniqueMass h w norm rep, r.uniqueMass h w norm rep, counts a b]

end Secrecy
end ReasonCrypto
