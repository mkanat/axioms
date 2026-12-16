import ReasonProblem.Derivation.Closure
import ReasonProblem.Interpreter.Certificates

/-! Record the input and output kinds beside the untyped program.
The entries are numerical descriptions produced by pairing. -/
namespace ReasonProblem.Derivation.Typing
open Current Arithmetic Quantity Selection Arity Script Simulate
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def code : Kind → Count
  | .unit => key Tag.take zero
  | .num => key Tag.base zero
  | .both a b => triple Tag.step (code a) (code b)
  | .choice a b => triple Tag.skip (code a) (code b)
  | .give a b => triple Tag.thenDo (code a) (code b)

theorem triple_eq {a b c x y z : Count} (h : triple a b c = triple x y z) :
    a = x ∧ b = y ∧ c = z :=
  let e := key_unique _ _ _ _ h
  ⟨e.1,key_unique _ _ _ _ e.2⟩

theorem distinct {s t : Kind} (h : code s = code t) : s = t := by
  induction s generalizing t <;> cases t <;> try rfl
  all_goals
    rw [code,code] at h
    first
    | rename_i a b i j c d
      exact congrArg₂ _ (i (triple_eq h).2.1) (j (triple_eq h).2.2)
    | have e := (key_unique _ _ _ _ h).1
      repeat apply Arithmetic.cancel at e
      first | exact (no_zero _ e).elim | exact (no_zero _ e.symm).elim

def valid (x : Count) := ∃ s t, ∃ p : Code s t, x = triple (code s) (code t) (write p)
def label {s t : Kind} (p : Code s t) := triple (code s) (code t) (write p)

theorem genuine {s t : Kind} (p : Code s t) : valid (label p) := ⟨s,t,p,rfl⟩

theorem recover {s t : Kind} {p : Count} (h : valid (triple (code s) (code t) p)) :
    ∃ q : Code s t, p = write q := by
  obtain ⟨a,b,q,e⟩ := h
  obtain ⟨x,y,z⟩ := triple_eq e
  obtain rfl := distinct x
  obtain rfl := distinct y
  exact ⟨q,z⟩

def idAt (x : Count) := triple x x (key Tag.take zero)
theorem kind_at {x : Count} (h : valid (idAt x)) : ∃ s, x = code s := by
  obtain ⟨a,_,_,e⟩ := h
  exact ⟨a,(triple_eq e).1⟩

end ReasonProblem.Derivation.Typing
