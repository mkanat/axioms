import ReasonProblem.Diagrams.DeepUnion
import ReasonProblem.Diagrams.QuestionReplies

/-! Identify exactly the domain and the members of the interpreted infinite
set. The order grammar accepts all and only nonempty finite repetitions of the
successor sign. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

open Quantity CollectionOrderSyntax
def startSign := fork tip tip
def stepSign := fork startSign
def spelled := Attach.iterate startSign stepSign

def Precedes (x y : Sign) := Written order (fork x y)
def Numerical (x : Sign) := x = startSign ∨ Precedes startSign x
def Here (x : Sign) := Numerical x ∨ x = tip
def Contains (y x : Sign) := Precedes x y ∨ (y = tip ∧ Numerical x)

variable {x y : Sign} {n m : Count}

theorem stepInjective (e : stepSign x = stepSign y) : x = y := (Raw.parts e).2
theorem stepApart (x : Sign) : startSign ≠ stepSign x :=
  fun e => Raw.apart _ _ (Raw.parts e).1

theorem spelledInjective : ∀ i j, spelled i = spelled j → i = j := by
  apply Attach.every
  · intro j e
    rcases Arithmetic.split j with rfl|⟨k,rfl⟩
    · exact rfl
    exact (stepApart _ e).elim
  intro i h j e
  rcases Arithmetic.split j with rfl|⟨k,rfl⟩
  · exact (stepApart _ e.symm).elim
  exact congrArg next (h k (stepInjective e))

def Chain : Sign → Prop
  | tip => False
  | fork x y => ∃ k, stepSign (Attach.iterate x stepSign k) = y

theorem chainClosed : Closed signs order Chain := by
  refine ⟨fun x => ⟨zero,rfl⟩,?_⟩
  rintro x y ⟨k,e⟩
  exact ⟨next k,congrArg stepSign e⟩

theorem allSteps (x : Sign) (k : Count) :
    Precedes x (stepSign (Attach.iterate x stepSign k)) :=
  Attach.every (fun i => Precedes x (stepSign (Attach.iterate x stepSign i)))
    ((written_closed order).1 x)
    (fun i h => (written_closed order).2 x (stepSign (Attach.iterate x stepSign i)) h) k

theorem steps : Precedes x y ↔ ∃ k, stepSign (Attach.iterate x stepSign k) = y :=
  ⟨fun h => (actual _).mp h Chain trivial chainClosed,fun ⟨k,e⟩ => e ▸ allSteps x k⟩

theorem exactly : Numerical x ↔ ∃ n, spelled n = x := by
  constructor
  · rintro (e|h)
    · exact ⟨zero,e.symm⟩
    obtain ⟨k,t⟩ := steps.mp h
    exact ⟨next k,t⟩
  rintro ⟨k,rfl⟩
  rcases Arithmetic.split k with rfl|⟨i,rfl⟩
  · exact .inl rfl
  exact .inr (allSteps startSign i)

theorem noStepTop (x : Sign) : ¬Precedes x tip := by
  intro h
  obtain ⟨k,t⟩ := steps.mp h
  exact Raw.apart _ _ t.symm

theorem members : Contains tip x ↔ ∃ n, spelled n = x :=
  Iff.trans ⟨fun h => h.elim (fun t => (noStepTop _ t).elim) And.right,
    fun h => Or.inr ⟨rfl,h⟩⟩ exactly

theorem addSigns (n : Count) : ∀ k,
    stepSign (Attach.iterate (spelled n) stepSign k) = spelled (plus (next n) k) := by
  apply Attach.every
  · rw [Arithmetic.end_plus]
    exact rfl
  intro i h
  rw [Arithmetic.move]
  exact congrArg stepSign h

theorem beforeNumbers : Precedes (spelled n) (spelled m) ↔ n <ₙ m := by
  apply steps.trans
  exact ⟨fun ⟨k,e⟩ => ⟨k,spelledInjective _ _ ((addSigns n k).symm.trans e)⟩,
    fun ⟨k,e⟩ => ⟨k,(addSigns n k).trans (congrArg spelled e)⟩⟩

theorem numeralNotTop (k : Count) : spelled k ≠ tip := by
  rcases Arithmetic.split k with rfl|⟨i,rfl⟩
  · exact (Raw.apart _ _).symm
  exact (Raw.apart _ _).symm

theorem betweenNumbers : Contains (spelled m) (spelled n) ↔ n <ₙ m :=
  Iff.trans ⟨fun h => h.elim id (fun e => (numeralNotTop m e.1).elim),Or.inl⟩ beforeNumbers

theorem domainExactly (x : Sign) :
    Here x ↔ (∃ n, spelled n = x) ∨ x = tip := or_congr exactly Iff.rfl

open Space
variable {s : Sign} {a b c : Label s}

/-- A witness relating a member of the object language omega to a
permissible question. Only the alternative that varies is stored. -/
def Corresponds (a b : Label s) (x y : Sign) :=
  ∃ n, spelled n = x ∧ Space.Same s (moving a b n) y

theorem correspondence (d : Different a.val b.val c.val) (x : Sign) :
    Contains tip x ↔ ∃ y, Built s y ∧ Ask s (point c.val) (point a.val) y ∧ Corresponds a b x y := by
  refine ⟨fun h => ?_,fun ⟨_,_,_,n,e,_⟩ => members.mpr ⟨n,e⟩⟩
  obtain ⟨n,rfl⟩ := members.mp h
  exact ⟨moving a b n,armBuilt d.1 _,armQuestion d _,n,rfl,.self (encodes _)⟩

theorem correspondenceExact {u v t : Sign} (ab : a.val ≠ b.val)
    (h : Corresponds a b x u) (k : Corresponds a b t v) :
    Space.Same s u v ↔ x = t := by
  obtain ⟨n,rfl,f⟩ := h
  obtain ⟨m,rfl,g⟩ := k
  constructor
  · intro w
    have z := (armIdentity ab _ _).mp (f.chain (w.chain g.rev))
    exact congrArg spelled (Arithmetic.cancel z)
  intro e
  cases spelledInjective n m e
  exact f.rev.chain g

end FiniteProof

end ReasonProblem.Diagrams.Reflection
