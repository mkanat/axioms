import ReasonProblem.LineTests

/-! Characterize all functions of the number of failures computable by a
bounded adaptive comparison on the fixed triple. -/
namespace ReasonProblem.FirstSuccess
open ReasonSpace.Paper Completions StabilitySearch LineTests Filter Numerals
noncomputable section
open Classical

variable {Y : Type}

/-- A bounded strategy may choose *any* legal question at each node.
The three children handle a strict first preference, tie and second preference. -/
inductive Tree (Y : Type) where
  | out (y : Y)
  | node (q : Question I) (left tie right : Tree Y)

def Tree.run (s : Input) : Tree Y → Y
  | .out y => y
  | .node q l m r => if (reads s q).1 then
      if (reads s q).2 then m.run s else l.run s
    else r.run s

def Settles (f : ℕ → Y) := ∃ y, ∀ᶠ n in atTop, f n = y

theorem stable_tree (t : Tree Y) : Settles (fun n => t.run (exampleAt n)) := by
  induction t with
  | out y => exact ⟨y,Eventually.of_forall fun _ => rfl⟩
  | node q l m r hl hm hr =>
    obtain ⟨v,hv⟩ := settles q
    obtain ⟨a,ha⟩ := hl
    obtain ⟨b,hb⟩ := hm
    obtain ⟨c,hc⟩ := hr
    refine ⟨if v.1 then if v.2 then b else a else c, ?_⟩
    filter_upwards [hv,ha,hb,hc] with n hn la mb rc
    simp only [Tree.run,hn,la,mb,rc]

/-- Check at most k more trials, with a fixed fallback. -/
def check (f : ℕ → Y) (y : Y) (i : ℕ) : ℕ → Tree Y
  | 0 => .out y
  | k+1 => let more := check f y (i+1) k
           .node (ask i) (.out (f i)) more more

theorem check_ok (s : Input) (f : ℕ → Y) (y : Y) (i k : ℕ) (hi : i ≤ index s)
    (tail : ∀ j ≥ i+k, f j = y) : (check f y i k).run s = f (index s) := by
  induction k generalizing i with
  | zero => exact (tail _ hi).symm
  | succ k ih =>
    have eq : success s i ↔ (reads s (ask i)).1 ∧ ¬(reads s (ask i)).2 := Iff.rfl
    rcases hi.eq_or_lt with h|h
    · obtain ⟨a,b⟩ := eq.mp (h.symm ▸ found s)
      simp only [check,Tree.run,a,b,ite_false,ite_true]
      rw [h]
    have no := mt eq.mpr (earlier s i h)
    have rest := ih (i+1) h (fun j hj => tail j (by omega))
    simp only [check,Tree.run,rest]
    split_ifs <;> tauto

theorem bounded_iff (f : ℕ → Y) :
    (∃ t : Tree Y, ∀ s : Input, t.run s = f (index s)) ↔
    ∃ k y, ∀ n ≥ k, f n = y := by
  constructor
  · rintro ⟨t,ok⟩
    obtain ⟨y,h⟩ := stable_tree t
    obtain ⟨k,hk⟩ := eventually_atTop.mp h
    refine ⟨k,y,fun n hn => ?_⟩
    simpa only [ok,exact_index] using hk n hn
  · rintro ⟨k,y,h⟩
    exact ⟨check f y 0 k, fun s => check_ok s f y _ _ (Nat.zero_le _) (by simpa using h)⟩

/-- Only the current participant and the control state occur in this
repeat-until rule. The trial index is confined to its correctness proof. -/
def ready (u : W I) := u ≠ B ∧ Ask A X (pair u B)

inductive Run (s : Input) : W I → Bool → Bool → Prop where
  | stop {u b} : ready u → s.val.favors A X (pair u B) → Run s u b b
  | more {u b y} : ready u → ¬s.val.favors A X (pair u B) →
      Run s (pair u B) (!b) y → Run s u b y

theorem next_step (i : ℕ) : pair (candidate i) B = candidate (i+1) :=
  (mix_succ _ _ _).symm

theorem ready_at (i : ℕ) : ready (candidate i) := by
  refine ⟨?_, by rw [next_step]; exact permitted (by omega)⟩
  have pos := (contribution (by decide : (1:I) ≠ 0) (trial_ok 1 0 i).1).1
  intro e
  rw [← candidate_eq,e] at pos
  simp [B] at pos

theorem step_hit (s : Input) (i : ℕ) :
    s.val.favors A X (pair (candidate i) B) ↔ success s i := by
  rw [next_step]; rfl

def odd (n : ℕ) := decide (n%2 = 1)

theorem run_iff (s : Input) (b y : Bool) (i n : ℕ) (h : index s = i+n) :
    Run s (candidate i) b y ↔ y = (if odd n then !b else b) := by
  induction n generalizing i b with
  | zero =>
    have ok : success s i := by simpa [h] using found s
    constructor
    · intro r
      cases r with
      | stop => rfl
      | more _ no _ => exact (no ((step_hit s i).mpr ok)).elim
    · intro e
      change y = b at e
      exact e.symm ▸ Run.stop (ready_at i) ((step_hit s i).mpr ok)
  | succ n ih =>
    have no := earlier s i (by omega)
    have e : Run s (candidate i) b y ↔ Run s (candidate (i+1)) (!b) y := by
      constructor
      · intro r
        cases r with
        | stop _ ok => exact (no ((step_hit s i).mp ok)).elim
        | more _ _ r => rwa [next_step] at r
      · intro r
        exact Run.more (ready_at i) (mt (step_hit s i).mp no) (by rwa [next_step])
    rw [e,ih _ _ (by omega)]
    simp only [odd,decide_eq_true_eq,Bool.not_not]
    split_ifs <;> first | rfl | omega

theorem parity (s : Input) (y : Bool) : Run s A false y ↔ y = odd (index s) := by
  have zero : candidate 0 = A := mix_zero _ _
  rw [← zero]
  rw [run_iff s false y 0 (index s) (by simp)]
  cases odd (index s) <;> rfl

theorem unbounded : ¬∃ t : Tree Bool, ∀ s : Input, t.run s = odd (index s) := by
  rw [bounded_iff]
  rintro ⟨k,y,h⟩
  have e := (h (2*k) (by omega)).trans (h (2*k+1) (by omega)).symm
  simp [odd,Nat.add_mod] at e

end
end ReasonProblem.FirstSuccess
