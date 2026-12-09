module
public import ScaleneSpace.Comparison

/-! A witness for the Observer's ruler choices. A strip is a finite record of
copies of the chosen unit (or of the current subdivision). Compare two records
by removing matching steps. No length, coordinate field, or arithmetic oracle
is supplied to the comparison theory. An empty strip is internal bookkeeping. -/

@[expose] public section
namespace ScaleneSpace.Strip

abbrev Record := List Unit

def read : Record → Record → Ordering
  | [], [] => .eq
  | [], _ :: _ => .lt
  | _ :: _, [] => .gt
  | _ :: a, _ :: b => read a b

def gap : Record → Record → Record
  | [], b => b
  | a, [] => a
  | _ :: a, _ :: b => gap a b

theorem diag (a : Record) : read a a = .eq := by induction a with
  | nil => rfl
  | cons _ _ ih => exact ih
theorem flip (a b : Record) : read b a = (read a b).swap := by
  induction a generalizing b <;> cases b <;> first | rfl | apply_assumption

theorem equal {a b : Record} : read a b = .eq ↔ a = b := by
  constructor
  · induction a generalizing b with
    | nil => cases b <;> intro h <;> first | rfl | separate_outcomes
    | cons u a ih =>
      cases b with
      | nil => intro h; separate_outcomes
      | cons v b => cases u; cases v; exact fun h => congrArg (List.cons ()) (ih h)
  · rintro rfl; exact diag a

theorem ne_of_lt {a b : Record} (h : read a b = .lt) : a ≠ b := by
  rintro rfl
  rw [diag] at h
  separate_outcomes

theorem strictTrans {a b c : Record} (ab : read a b = .lt) (bc : read b c = .lt) :
    read a c = .lt := by
  induction a generalizing b c with
  | nil => cases b <;> cases c <;> first | rfl | separate_outcomes
  | cons _ a ih => cases b <;> cases c <;> first | exact ih ab bc | separate_outcomes

def table : Table Record where
  read := read
  diag := diag
  flip := flip
  strictTrans := strictTrans
  tieTrans h k := equal.mpr ((equal.mp h).trans (equal.mp k))

theorem gap_comm (a b : Record) : gap a b = gap b a := by
  induction a generalizing b <;> cases b <;> first | rfl | apply_assumption

theorem gap_self (a : Record) : gap a a = [] := by induction a <;> first | rfl | assumption

theorem append_step (a b : Record) (u : Unit) : a ++ (u :: b) = u :: (a ++ b) := by
  induction a with
  | nil => rfl
  | cons v _ ih => cases u; cases v; exact congrArg (List.cons ()) ih

theorem append_end (a : Record) : a ++ [] = a := by
  induction a with
  | nil => rfl
  | cons u a ih => exact congrArg (List.cons u) ih

theorem assoc (a b c : Record) : (a ++ b) ++ c = a ++ (b ++ c) := by
  induction a with
  | nil => rfl
  | cons u a ih => exact congrArg (List.cons u) ih

theorem append_comm (a b : Record) : a ++ b = b ++ a := by
  induction a with
  | nil => exact (append_end b).symm
  | cons u a ih => exact (congrArg (List.cons u) ih).trans (append_step b a u).symm

theorem left_comm (a b c : Record) : a ++ (b ++ c) = b ++ (a ++ c) := by
  rw [← assoc, append_comm a b, assoc]

theorem read_shift (s a b : Record) : read (s ++ a) (s ++ b) = read a b := by
  induction s <;> first | rfl | assumption

theorem gap_shift (s a b : Record) : gap (s ++ a) (s ++ b) = gap a b := by
  induction s <;> first | rfl | assumption

theorem read_append (a b : Record) : read a (a ++ b) = read [] b := by
  simpa only [append_end] using read_shift a [] b

theorem below_next (a : Record) : read a (() :: a) = .lt := by
  have h := append_step a [] ()
  rw [append_end] at h
  rw [← h, read_append]; rfl

theorem gap_append (a b : Record) : gap a (a ++ b) = b := by
  simpa only [append_end, gap] using gap_shift a [] b

theorem fill {a b : Record} (le : read a b ≠ .gt) : a ++ gap a b = b := by
  induction a generalizing b with
  | nil => cases b <;> rfl
  | cons u a ih =>
    cases b with
    | nil => exact (le rfl).elim
    | cons v b => cases u; cases v; exact congrArg (List.cons ()) (ih le)

theorem positive {a b : Record} (h : read a b = .lt) : read [] (gap a b) = .lt := by
  induction a generalizing b with
  | nil => cases b <;> first | rfl | separate_outcomes
  | cons _ a ih => cases b <;> first | exact ih h | separate_outcomes

theorem nonempty_gap {a b : Record} (h : a ≠ b) : read [] (gap a b) = .lt := by
  cases k : read a b with
  | eq => exact (h (equal.mp k)).elim
  | lt => exact positive k
  | gt =>
    rw [gap_comm]
    exact positive (show read b a = .lt by rw [flip a b,k]; rfl)

theorem not_gt_of_lt {a b : Record} (h : read a b = .lt) : read a b ≠ .gt := by rw [h]; decide

theorem add_right (a b s : Record) : read (a ++ s) (b ++ s) = read a b := by
  rw [append_comm a s, append_comm b s, read_shift]

theorem le_append (a b : Record) : read a (a ++ b) ≠ .gt := by
  rw [read_append]; cases b <;> exact differentOutcomes id

theorem gap_smaller {a b : Record} (pa : read [] a = .lt) (ab : read a b = .lt) :
    read (gap a b) b = .lt := by
  have f := fill (not_gt_of_lt ab)
  conv => lhs; arg 2; rw [← f, append_comm]
  rwa [read_append]

theorem complement {a b h : Record} (ah : read a h = .lt) (bh : read b h = .lt) :
    read (gap a h) b = read (gap b h) a := by
  rw [← read_shift a (gap a h) b, ← read_shift b (gap b h) a,
    fill (not_gt_of_lt ah), fill (not_gt_of_lt bh), append_comm a b]

theorem split {a b c : Record} (ab : read a b ≠ .gt) (bc : read b c ≠ .gt) :
    gap a b ++ gap b c = gap a c := by
  have whole : a ++ (gap a b ++ gap b c) = c := by
    rw [← assoc, fill ab, fill bc]
  conv => rhs; arg 2; rw [← whole]
  exact (gap_append ..).symm

theorem nested {a b c : Record} (ab : read a b = .lt) (bc : read b c = .lt) :
    read (gap a b) (gap a c) = .lt ∧ read (gap b c) (gap a c) = .lt := by
  rw [← split (not_gt_of_lt ab) (not_gt_of_lt bc), read_append, append_comm, read_append]
  exact ⟨positive bc, positive ab⟩

theorem le_trans {a b c : Record} (ab : read a b ≠ .gt) (bc : read b c ≠ .gt) :
    read a c ≠ .gt := by
  cases h : read a b <;> cases k : read b c <;> first | exact (ab h).elim | exact (bc k).elim | skip
  · exact not_gt_of_lt (strictTrans h k)
  · rwa [← equal.mp k]
  · rwa [equal.mp h]
  · rwa [equal.mp h]

theorem add_both {a b c d : Record} (h : read a b ≠ .gt) (k : read c d ≠ .gt) :
    read (a ++ c) (b ++ d) ≠ .gt ∧
    (read (a ++ c) (b ++ d) = .eq ↔ read a b = .eq ∧ read c d = .eq) := by
  have l := add_right a b c
  have r := read_shift b c d
  refine ⟨le_trans (l.symm ▸ h) (r.symm ▸ k), ?_⟩
  constructor
  · intro e
    have eq := equal.mp e
    have rev := flip (a ++ c) (b ++ c)
    rw [l, eq, r] at rev
    cases u : read a b <;> cases v : read c d <;> rw [u,v] at rev <;> first
      | exact ⟨rfl,rfl⟩
      | exact (h u).elim
      | exact (k v).elim
      | separate_outcomes
  · rintro ⟨u,v⟩; rw [equal.mp u, equal.mp v, diag]

/-- Refine every recorded step simultaneously. No new point is created by this change of records. -/
def refine (a : Record) := a ++ a

theorem refine_append (a b : Record) : refine (a ++ b) = refine a ++ refine b := by
  simp only [refine,assoc,left_comm]

theorem read_refine (a b : Record) : read (refine a) (refine b) = read a b := by
  induction a generalizing b with
  | nil => cases b <;> rfl
  | cons u a ih =>
    cases b with
    | nil => rfl
    | cons v b => simp only [refine,List.cons_append,append_step,read]; exact ih b

theorem gap_refine (a b : Record) : gap (refine a) (refine b) = refine (gap a b) := by
  induction a generalizing b with
  | nil => cases b <;> rfl
  | cons u a ih =>
    cases b with
    | nil => rfl
    | cons v b => simp only [refine,List.cons_append,append_step,gap]; exact ih b

theorem midpoint_gaps (a b : Record) :
    gap (refine a) (a ++ b) = gap a b ∧ gap (a ++ b) (refine b) = gap a b := by
  constructor
  · exact gap_shift a a b
  · rw [append_comm a b]; exact gap_shift b a b

end ScaleneSpace.Strip
