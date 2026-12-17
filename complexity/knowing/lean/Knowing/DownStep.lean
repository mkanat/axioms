import Knowing.CutProgram

/-! # Finding two successive opposite answers without assuming monotonicity -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {A : Type} {P : ℕ → Program A} {T Y : Finset A} {h x : ℕ} {ps : List ℕ}

/-- The argument l is the start of an interval of length 2^h.
Its left value is true and the value just past it is false. -/
def bisect (f : ℕ → Bool) : ℕ → ℕ → ℕ
  | 0,l => l
  | d+1,l => if f (l+2^d) then bisect f d (l+2^d) else bisect f d l

theorem adjacent (f : ℕ → Bool) {l : ℕ}
    (yes : f l = true) (no : f (l+2^h) = false) :
    let j := bisect f h l
    l ≤ j ∧ j < l+2^h ∧ f j = true ∧ f (j+1) = false := by
  induction h generalizing l with
  | zero => exact ⟨le_rfl,Nat.lt_succ_self _,yes,no⟩
  | succ d ih =>
    rw [pow_succ] at no
    simp only [bisect,pow_succ]
    split
    next pos =>
      have right := ih pos (by rw [show l+2^d+2^d = l+2^d*2 by omega]; exact no)
      exact ⟨(Nat.le_add_right ..).trans right.1, right.2.1.trans_le (by omega),right.2.2⟩
    next neg =>
      have left := ih yes (Bool.eq_false_iff.mpr neg)
      exact ⟨left.1,left.2.1.trans_le (by omega),left.2.2⟩

def padded (P : ℕ → Program A) (Y : Finset A) (h i : ℕ) :=
  if i = 0 then true else if i < 2^h then (P i).out Y else false

def spot (P : ℕ → Program A) (Y : Finset A) (h : ℕ) :=
  bisect (padded P Y h) h 0

theorem spot_spec (P : ℕ → Program A) (Y : Finset A) (h : ℕ) :
    let j := spot P Y h
    j < 2^h ∧ (0 < j → (P j).out Y = true) ∧
      (j+1 < 2^h → (P (j+1)).out Y = false) := by
  let j := spot P Y h
  have z := adjacent (padded P Y h) (h:=h) (l:=0)
    (by simp [padded]) (by simp [padded])
  have lt : j < 2^h := by simpa [j,spot] using z.2.1
  have yl : padded P Y h j = true := z.2.2.1
  have nr : padded P Y h (j+1) = false := z.2.2.2
  exact ⟨lt,fun (pos : 0 < j) => by simpa [padded,lt,pos.ne'] using yl,
    fun (good : j+1 < 2^h) => by simpa [padded,good] using nr⟩

def watch (P : ℕ → Program A) (Y : Finset A) (h : ℕ) :=
  let j := spot P Y h
  ((P j).path Y ∪ (if j+1 < 2^h then (P (j+1)).path Y else ∅)) \ Y

theorem watch_size (ok : ∀ j < 2^h, (P j).fits ps) (Y : Finset A) :
    (watch P Y h).card ≤ 2*ps.sum := by
  rw [two_mul]
  have lt := (spot_spec P Y h).1
  apply (card_le_card sdiff_subset).trans
  apply (card_union_le ..).trans
  refine Nat.add_le_add ((ok _ lt).length Y) ?_
  split
  · next valid => exact (ok _ valid).length Y
  simp

theorem hidden_mark (bound : x < 2^h)
    (answers : ∀ j < 2^h, ((P j).out T = true ↔ j ≤ x))
    (part : Y ⊆ T) (ne : x ≠ spot P Y h) :
    ∃ a ∈ watch P Y h, a ∈ T := by
  let j := spot P Y h
  obtain ⟨lt,yes,no⟩ := spot_spec P Y h
  rcases lt_or_gt_of_ne ne with l | r
  · have diff : (P j).out T ≠ (P j).out Y :=
      fun eq => l.not_ge ((answers _ lt).mp (eq.trans (yes (Nat.zero_le x |>.trans_lt l))))
    obtain ⟨a,ha,hh⟩ := (P j).missed (K:=Y) part inter_subset_left diff
    exact ⟨a,mem_sdiff.mpr ⟨mem_union_left _ (mem_sdiff.mp hh).1,(mem_sdiff.mp hh).2⟩,ha⟩
  have valid : j+1 < 2^h := Nat.lt_of_le_of_lt r bound
  have diff : (P (j+1)).out T ≠ (P (j+1)).out Y := by
    rw [no valid,(answers _ valid).mpr r]
    decide
  obtain ⟨a,ha,hh⟩ := (P (j+1)).missed (K:=Y) part inter_subset_left diff
  refine ⟨a,mem_sdiff.mpr ⟨mem_union_right _ ?_,(mem_sdiff.mp hh).2⟩,ha⟩
  rw [ite_eq_left valid]
  exact (mem_sdiff.mp hh).1

end Knowing.Comparison
