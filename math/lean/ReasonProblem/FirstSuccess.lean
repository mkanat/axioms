import ReasonProblem.Completions

/-! Read a number by repeating one legal construction on three individuals.
The index counts failed trials, including ties. -/
namespace ReasonProblem.FirstSuccess
open ReasonSpace.Paper StabilitySearch Completions Evidence
noncomputable section

abbrev Input := {s : World // premise s}

def ask (n : ℕ) : Question I := ⟨A, X, candidate (n+1), permitted (by omega)⟩
def success (s : Input) (n : ℕ) := wins (n+1) s.val

theorem stops (s : Input) : ∃ n, success s n := by
  obtain ⟨k,h,w⟩ := terminates s.val s.property
  cases k with
  | zero => omega
  | succ n => exact ⟨n,w⟩

open Classical in
def index (s : Input) := Nat.find (stops s)

theorem found (s : Input) : success s (index s) := by
  classical
  exact Nat.find_spec (stops s)

theorem earlier (s : Input) (i : ℕ) (h : i < index s) : ¬success s i := by
  classical
  exact Nat.find_min (stops s) h

theorem first (s : Input) {n : ℕ} (w : success s n) (prev : ∀ i < n, ¬success s i) :
    index s = n := by
  exact le_antisymm (le_of_not_gt (fun h => earlier s n h w))
    (le_of_not_gt (fun h => prev _ h (found s)))

/-- A family of lawful input systems for a lower bound, never coordinates
supplied to the Observer. -/
def param (n : ℕ) : Parameter :=
  ⟨1 - 3 / 4 * share n, by
    have pos : 0 < share n := by unfold share; positivity
    have small : share n ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
    constructor <;> linarith⟩

def exampleAt (n : ℕ) : Input := ⟨world (param n),starts _⟩

theorem test (n i : ℕ) :
    success (exampleAt n) i ↔ share (i+1) < 3 / 4 * share n := by
  change (world (param n)).favors A X (candidate (i+1)) ↔ _
  rw [(represents (param n)).favors (permitted (by omega)), location]
  simp only [A,X,mark_atom,draw,Real.dist_eq]
  change |(0:ℝ) - -(param n).val| < |0 - (1 - share (i+1))| ↔ _
  have small : share (i+1) ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
  rw [zero_sub,neg_neg,abs_of_pos (param n).property.1,zero_sub,abs_neg,
    abs_of_nonneg (by linarith : 0 ≤ 1 - share (i+1))]
  simp only [param]
  constructor <;> intro h <;> linarith

theorem exact_index (n : ℕ) : index (exampleAt n) = n := by
  have pos : 0 < share n := by unfold share; positivity
  apply first
  · rw [test]
    unfold share at *
    rw [pow_succ]
    linarith
  intro i lt
  have h : share n ≤ share (i+1) :=
    pow_le_pow_of_le_one (by norm_num) (by norm_num) lt
  rw [test]
  linarith

/-- Finitely much information suffices at each individual input. -/
def reads (s : Input) := answer s.val

theorem hit_same {s t : Input} {i : ℕ} (h : reads s (ask i) = reads t (ask i)) :
    success s i ↔ success t i := by
  have u := congrArg Prod.fst h
  have v := congrArg Prod.snd h
  change s.val.r A X (candidate (i+1)) = t.val.r A X (candidate (i+1)) at u
  change s.val.r A (candidate (i+1)) X = t.val.r A (candidate (i+1)) X at v
  simp only [success,wins,Laws.favors,u,v]

def trials (k : ℕ) := (List.range k).map ask
theorem same_prefix {s t : Input} {k : ℕ} (h : Agree reads (trials k) s t)
    (lt : index s < k) : index t = index s := by
  have eq (i : ℕ) (hi : i < k) : success s i ↔ success t i :=
    hit_same (h _ (List.mem_map.mpr ⟨_,List.mem_range.mpr hi,rfl⟩))
  exact first t ((eq _ lt).mp (found s)) fun i hi w =>
    earlier s i hi ((eq _ (hi.trans lt)).mpr w)

theorem local_result (P : ℕ → Prop) : Observable reads (fun s => P (index s)) := by
  intro s hs
  exact ⟨trials (index s+1), fun t h => (congrArg P (same_prefix h (by omega))).symm.mp hs⟩

end
end ReasonProblem.FirstSuccess
