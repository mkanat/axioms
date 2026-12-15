import ReasonComputation.Stack

/-! A page is twelve literal words. No actions, jumps, numerical
parameters or functions on data occur in a page. -/
namespace ReasonComputation

inductive Slot where
  | first | second | third | fourth | fifth | sixth
  deriving DecidableEq

instance : Fintype Slot := ⟨{.first,.second,.third,.fourth,.fifth,.sixth}, by
  intro i; cases i <;> simp⟩

abbrev Word := List Letter
abbrev Row := Slot → Word
abbrev Page := Row × Row
abbrev Book := List Page

/-- Cross off one place on each side until the first word runs out.
In use the first word has already matched. -/
def rest {α : Type} : List α → List α → List α
  | [], ys => ys
  | _ :: xs, ys => rest xs ys.tail

@[simp] theorem rest_append {α : Type} (a b : List α) : rest a (a ++ b) = b := by
  induction a with
  | nil => rfl
  | cons _ _ ih => exact ih

def Fits (p : Page) (x : Row) : Prop := ∀ k, p.1 k <+: x k

instance (p : Page) (x : Row) : Decidable (Fits p x) := by
  unfold Fits
  infer_instance

def copy (p : Page) (x : Row) : Row := fun k => p.2 k ++ rest (p.1 k) (x k)

/-- The order here is written in the book. -/
def next : Book → Row → Option Row
  | [], _ => none
  | p :: ps, x => if Fits p x then some (copy p x) else next ps x

theorem match_page {p : Page} {x : Row} (h : Fits p x) (k : Slot) :
    x k = p.1 k ++ rest (p.1 k) (x k) := by
  obtain ⟨r,eq⟩ := h k
  rw [← eq,rest_append]

theorem next_none (b : Book) (x : Row) :
    next b x = none ↔ ∀ p ∈ b, ¬ Fits p x := by
  induction b with
  | nil => simp [next]
  | cons p b ih =>
    by_cases h : Fits p x <;> simp [next,h,ih]

theorem next_some {b : Book} {x y : Row} (h : next b x = some y) :
    ∃ p ∈ b, Fits p x ∧ y = copy p x := by
  induction b with
  | nil => cases h
  | cons p b ih =>
    by_cases m : Fits p x
    · simp [next,m] at h
      exact ⟨p,List.mem_cons_self ..,m,h.symm⟩
    · rw [next,ite_eq_right m] at h
      obtain ⟨a,u,v⟩ := ih h
      exact ⟨a,List.mem_cons_of_mem _ u,v⟩

/-- A run is a finite chain of the same relation. -/
def Result (b : Book) (x y : Row) :=
  Relation.ReflTransGen (fun u v => next b u = some v) x y ∧ next b y = none

end ReasonComputation
