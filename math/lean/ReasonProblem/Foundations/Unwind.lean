import ReasonProblem.Foundations.Marks
import ReasonProblem.Storage.Controller

/-! A halted controller need not leave the endpoints at their
starting positions. Use the same permitted test after every pop. -/
namespace ReasonProblem.Inscription.Stack
open ReasonSpace Paper Current Simulate
variable {I : Type} [Fintype I] (s : Laws I) {a b c : I} {d : Stack I} {w : List Bool}

def Unwind (a b c : I) (d : Stack I) : List Bool → Prop
  | [] => Says s a b c d none
  | i :: z => Says s a b c d (some i) ∧ Unwind a b c (d.pop (some i)) z

theorem unwind_iff (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (h : Holds a b d w) (z : List Bool) : Unwind s a b c d z ↔ z = w := by
  induction w generalizing d z with
  | nil =>
    have e : Says s a b c d none := top s ab ac bc h
    cases z with
    | nil => exact ⟨fun _ => rfl,fun _ => e⟩
    | cons i z =>
      exact ⟨fun g => (Option.some_ne_none i (unique_reply s g.1 e)).elim,fun h => nomatch h⟩
  | cons i w ih =>
    have e : Says s a b c d (some i) := top s ab ac bc h
    cases z with
    | nil =>
      exact ⟨fun g => (Option.some_ne_none i (unique_reply s e g)).elim,fun h => nomatch h⟩
    | cons j z =>
      rw [Unwind]
      constructor
      · intro g
        have eq : j = i := Option.some.inj (unique_reply s g.1 e)
        subst j
        exact congrArg _ ((ih (pop_correct ab h) z).mp g.2)
      intro ht
      cases ht
      exact ⟨e,(ih (pop_correct ab h) _).mpr rfl⟩

def Reads (a b c : I) (d : Stack I) (n : Count) :=
  ∃ z, Unwind s a b c d z ∧ Marks.read z = n

theorem reads_iff (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) {x : Count}
    (h : Holds a b d (Marks.print x)) (n : Count) : Reads s a b c d n ↔ n = x := by
  constructor
  · rintro ⟨z,r,rfl⟩
    rw [(unwind_iff s ab ac bc h _).mp r,Marks.read_print]
  rintro rfl
  exact ⟨_,(unwind_iff s ab ac bc h _).mpr rfl,Marks.read_print _⟩

end ReasonProblem.Inscription.Stack
