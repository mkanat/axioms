import ReasonProblem.Recognition.Lists
import ReasonProblem.FiniteRecord.Shares
import ReasonSpace.Foundations.Regrouping

/-! Recover actual finite Collection instructions from the calculated
contributions. The numbering and default label are fixed once. -/
namespace ReasonProblem.Recognition.Description
open ReasonSpace ReasonSpace.Paper FiniteRecord
noncomputable section
open Classical
variable {n : ℕ} {J Y : Type} [Fintype J]

abbrev Steps (n : ℕ) := List (Option (Fin n))

def act (d : Y) (put : Fin n → Y) (group : Y → Y → Y) (l : List Y) (m : Option (Fin n)) :
    List Y := Option.casesOn m
      (group (l.getD 0 d) (l.getD 1 d) :: l.tail.tail)
      (fun i => put i :: l)

def read (d : Y) (put : Fin n → Y) (group : Y → Y → Y) (w : Steps n) :=
  (w.foldl (act d put group) []).getD 0 d

/-- Reuse the first description if the two denote the same participant. -/
def combine (a b : Term J) := if weights a = weights b then a else Term.joint a b

theorem legal {a b : Term J} (h : Legal a) (k : Legal b) : Legal (combine a b) := by
  unfold combine
  split
  · exact h
  next e => exact Legal.group h k (mt (Regroup.iff_weights a b).mp e)

theorem value (a b : Term J) : weights (combine a b) = pair (weights a) (weights b) := by
  unfold combine
  split
  · next e => rw [e,pair_self]
  rfl

variable (e : J ≃ Fin n) (a : J)
def add := act (Term.point a) (fun i => Term.point (e.symm i)) combine
def term := read (Term.point a) (fun i => Term.point (e.symm i)) combine

theorem written (w : Steps n) : Legal (term e a w) := by
  have one (l : List (Term J)) (i : ℕ) (h : ∀ t ∈ l, Legal t) :
      Legal (l.getD i (.point a)) := by
    by_cases b : i < l.length
    · simpa [List.getD,List.getElem?_eq_getElem b] using h l[i] (List.getElem_mem b)
    simpa [List.getD,List.getElem?_eq_none (not_lt.mp b)] using (Legal.single a)
  have all (l : List (Term J)) (h : ∀ t ∈ l, Legal t) :
      ∀ t ∈ w.foldl (add e a) l, Legal t := by
    induction w generalizing l with
    | nil => exact h
    | cons m w ih =>
      apply ih
      cases m with
      | none =>
        intro t u
        rcases List.mem_cons.mp u with eq|k
        · exact eq ▸ legal (one l 0 h) (one l 1 h)
        exact h _ (List.mem_of_mem_tail (List.mem_of_mem_tail k))
      | some i =>
        intro t u
        rcases List.mem_cons.mp u with eq|k
        · exact eq ▸ Legal.single (e.symm i)
        exact h _ k
  exact one _ 0 (all [] (by simp))

def write : Term J → Steps n
  | .point i => [some (e i)]
  | .joint u v => write v ++ write u ++ [none]

theorem written_back (t : Term J) (h : Legal t) :
    ∀ l, (write e t).foldl (add e a) l = t :: l := by
  induction h with
  | single i => simp [write,add,act]
  | @group u v _ _ d ih jh =>
    intro l
    have k := mt (Regroup.iff_weights u v).mpr d
    rw [write,List.foldl_append,List.foldl_append,jh,ih]
    simp [add,act,combine,k]

theorem complete {x : W J} (h : Valid x) :
    ∃ w, weights (term e a w) = x := by
  obtain ⟨t,l,rfl⟩ := (valid_iff_legal _).mp h
  refine ⟨write e t,?_⟩
  change weights (((write e t).foldl (add e a) []).getD 0 (.point a)) = _
  rw [written_back e a t l,List.getD_cons_zero]

end
end ReasonProblem.Recognition.Description
