import ReasonProblem.Signed.Parts

/-! Reduce a nonempty family to nonnegative names by measuring excess
above a specified member. The reference member is a parameter. -/
namespace ReasonProblem.Measure.Balance
open Current MeasureNotation BalanceNotation
universe u
variable {I : Sort u} {F : I → Balance} {x y : Balance} {a : Name}

def AboveAll (F : I → Balance) (x : Balance) := ∀ i, F i ≤ₛ x
def LeastOf (F : I → Balance) (x : Balance) :=
  AboveAll F x ∧ ∀ y, AboveAll F y → x ≤ₛ y

def excess (F : I → Balance) (i j : I) := (F j -ₛ F i).part

theorem LeastOf.unique (h : LeastOf F x) (k : LeastOf F y) : x ≃ₛ y :=
  ⟨h.2 _ k.1,k.2 _ h.1⟩

theorem shift (F : I → Balance) (i : I) (u : Name) :
    Upper (excess F i) u ↔ AboveAll F (F i +ₛ embed u) :=
  ⟨fun h j => move_again ((part_le _ _).mp (h j)),
    fun h j => (part_le _ _).mpr (move_left (h j))⟩

theorem drop (i : I) (h : AboveAll F x) : Upper (excess F i) (x -ₛ F i).part :=
  fun j => ((h j).add (refl _)).part

theorem LeastOf.reduce (i : I) (h : LeastOf F x) :
    Least (excess F i) (x -ₛ F i).part :=
  ⟨drop _ h.1,fun _ k => (part_le _ _).mpr (move_left (h.2 _ ((shift F i _).mp k)))⟩

theorem lift_back (i : I) (h : Least (excess F i) a) : LeastOf F (F i +ₛ embed a) := by
  refine ⟨(shift F i _).mp h.1,?_⟩
  intro y e
  have k : embed a ≤ₛ y -ₛ F i :=
    ((embed_le _ _).mpr (h.2 _ (drop i e))).chain
      (to_positive ((difference_nonnegative _ _).mpr (e i))).2
  exact (flip_add _ _).1.chain (move_back k)

theorem signed_iff (F : I → Balance) (i : I) :
    (∃ x, LeastOf F x) ↔ (∃ x, AboveAll F x) ∧ Nonempty (Locator (Bounds (excess F i))) := by
  constructor
  · rintro ⟨x,h⟩
    exact ⟨⟨x,h.1⟩,⟨(h.reduce i).locator⟩⟩
  rintro ⟨⟨_,b⟩,q⟩
  obtain ⟨_,h⟩ := (bounded_iff (drop i b)).mpr q
  exact ⟨_,lift_back _ h⟩

theorem empty_no_least (f : Empty → Balance) : ¬∃ x, LeastOf f x := by
  rintro ⟨x,h⟩
  have e : x ≤ₛ x -ₛ unit := h.2 _ (fun i => i.elim)
  exact unit_pos.not_le ((Le.remove (u := x) ((flip_add _ _).1.chain
    ((move_back e).chain ((add_nil x).2.chain (flip_add _ _).1)))))

end ReasonProblem.Measure.Balance
