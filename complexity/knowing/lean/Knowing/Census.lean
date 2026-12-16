import Knowing.Prune
import Knowing.Book

/-!
# A batch of questions with arbitrary numbers of witnesses

Asking for a specified number of distinct yes indices makes the
correct indicator vector unique at the true count. No uniqueness
condition is placed on the witnesses to individual questions.
-/

noncomputable section
namespace Knowing.Batch
open Finset
open scoped Classical

variable {I D : Type} [Fintype I] [Fintype D]

/-- Can one exhibit k distinct yes indices with odd parity on q? -/
def question (A : Finset I) (k : ℕ) (q : I → Bool) : Bool :=
  decide (∃ B : Finset I, B ⊆ A ∧ B.card = k ∧ parity B q = true)

omit [Fintype I] in
theorem exact_count (A : Finset I) : question A A.card = parity A := by
  funext q
  apply Bool.eq_iff_iff.mpr
  rw [question,decide_eq_true_eq]
  constructor
  · rintro ⟨B,sub,size,h⟩
    have eq := eq_of_subset_of_card_le sub size.ge
    exact eq ▸ h
  exact fun h => ⟨A,Subset.rfl,rfl,h⟩

def lists (U : ℕ → Map I D) :=
  (range (Fintype.card I + 1)).biUnion fun k => candidates (U k)

def quota (I D : Type) [Fintype I] [Fintype D] :=
  (Fintype.card I + 1)*(Fintype.card D ^ 2 + 1)

theorem census (U : ℕ → Map I D) (A : Finset I)
    (ok : ∀ k ≤ Fintype.card I, Fits (U k) (question A k)) :
    (lists U).card ≤ quota I D ∧ A ∈ lists U := by
  constructor
  · apply (card_biUnion_le ..).trans
    simpa [quota] using
      sum_le_sum (s:=range (Fintype.card I + 1))
        (fun k _ => (shortlist (U k)).1)
  have h := ok A.card (card_le_univ _)
  rw [exact_count] at h
  exact mem_biUnion.mpr ⟨_,mem_range.mpr (Nat.lt_succ_of_le (card_le_univ A)),
    (shortlist _).2 _ h⟩

/-- Give larger sets priority over smaller ones and break ties by
their positions in the printed list. -/
def code (C : Finset (Finset I)) (B : C) :=
  B.val.card * C.card + (Fintype.equivFin C B).val

omit [Fintype I] in
theorem order (C : Finset (Finset I)) (A B : C) (lt : A.val.card < B.val.card) :
    code C A < code C B := by
  have small : (Fintype.equivFin C A).val < C.card := by
    simpa using (Fintype.equivFin C A).isLt
  have h := Nat.mul_le_mul_right C.card (Nat.succ_le_of_lt lt)
  rw [Nat.succ_mul] at h
  unfold code
  omega

omit [Fintype I] in
theorem unique (C : Finset (Finset I)) : Function.Injective (code C) := by
  intro A B e
  rcases lt_trichotomy A.val.card B.val.card with lt|eq|gt
  · exact ((order _ _ _ lt).ne e).elim
  · apply (Fintype.equivFin C).injective
    apply Fin.ext
    unfold code at e
    rw [eq] at e
    exact Nat.add_left_cancel e
  exact ((order _ _ _ gt).ne e.symm).elim

/-- Each comparison has a positive certificate: a list entry and one
witness for every yes answer it claims. The list is already available. -/
def compareAt (C : Finset (Finset I)) (A : Finset I) (t : ℕ) : Bool :=
  decide (∃ B : C, B.val ⊆ A ∧ t ≤ code C B)

omit [Fintype I] in
theorem comparison {C : Finset (Finset I)} (A : C) (t : ℕ) :
    compareAt C A.val t = true ↔ t ≤ code C A := by
  rw [compareAt,decide_eq_true_eq]
  constructor
  · rintro ⟨B,sub,h⟩
    rcases lt_or_ge B.val.card A.val.card with lt|le
    · exact h.trans (order C B A lt).le
    have e : B = A := Subtype.ext (eq_of_subset_of_card_le sub le)
    exact e ▸ h
  exact fun h => ⟨A,Subset.rfl,h⟩

/-- One call at each successor. -/
def locate (ask : ℕ → Bool) : ℕ → ℕ → ℕ
  | 0, lo => lo
  | k+1, lo => locate ask k (if ask (lo+2^k) then lo+2^k else lo)

theorem search (ask : ℕ → Bool) (v k lo : ℕ) (h : ∀ t, ask t = true ↔ t ≤ v)
    (a : lo ≤ v) (b : v < lo + 2^k) : locate ask k lo = v := by
  induction k generalizing lo with
  | zero => rw [locate]; simp only [pow_zero] at b; omega
  | succ k ih =>
    simp only [locate,h]
    rw [pow_succ] at b
    split <;> apply ih <;> omega

def calls (I D : Type) [Fintype I] [Fintype D] :=
  Nat.clog 2 ((Fintype.card I+1)*quota I D)

def decode (C : Finset (Finset I)) (n : ℕ) : Finset I :=
  univ.biUnion fun B : C => if code C B = n then B.val else ∅

omit [Fintype I] in
theorem decode_code {C : Finset (Finset I)} (B : C) : decode C (code C B) = B.val := by
  ext i
  rw [decode,mem_biUnion]
  constructor
  · rintro ⟨D,_,mem⟩
    split at mem
    · rename_i e
      rwa [unique C e] at mem
    exact False.elim (notMem_empty _ mem)
  exact fun h => ⟨B,mem_univ _,by simpa⟩

/-- Decode every bit of the batch with at most calls I D adaptive
existential queries. The threshold weights are not given. -/
theorem recover (U : ℕ → Map I D) (A : Finset I)
    (ok : ∀ k ≤ Fintype.card I, Fits (U k) (question A k)) :
    decode (lists U) (locate (compareAt (lists U) A) (calls I D) 0) = A := by
  obtain ⟨le,mem⟩ := census U A ok
  let B : lists U := ⟨A,mem⟩
  have small : (Fintype.equivFin (lists U) B).val < (lists U).card := by
    simpa using (Fintype.equivFin (lists U) B).isLt
  have lt : code (lists U) B < 0 + 2^calls I D := by
    rw [zero_add]
    calc
      _ < (B.val.card + 1)*(lists U).card := by
        rw [Nat.succ_mul]
        exact Nat.add_lt_add_left small _
      _ ≤ (Fintype.card I + 1)*quota I D :=
        Nat.mul_le_mul (Nat.succ_le_succ (card_le_univ _)) le
      _ ≤ _ := Nat.le_pow_clog (by decide) _
  have e := search _ _ _ _ (comparison B) (Nat.zero_le _) lt
  exact (congrArg (decode (lists U)) e).trans (decode_code B)

def answers (s : I → List Bool) : Finset I := univ.filter (fun i => Book.counter (s i))

theorem membership (s : I → List Bool) (i : I) :
    i ∈ answers s ↔ ∃ f : Computability.ThreeSATInstance, Book.write f = s i ∧
      possible f.clauses (fun _ => none) (some false) := by
  simp [answers,Book.counter_spec]

end Knowing.Batch
