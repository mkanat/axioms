import ReasonProblem.Diagrams.BasicSetTerms

/-! From any witness to Infinity take just the transitive elements. They
already give a carrier with an injective successor missing the initial value.
No internal arithmetic is required. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

variable {U : Universe} [Fragment U]

def Inductive (a : Obj U) := empty ∈ᵛ a ∧ ∀ x, x ∈ᵛ a → successor x ∈ᵛ a

theorem inductiveSet : ∃ a : Obj U, Inductive a := by
  obtain ⟨a,⟨e,m,n⟩,h⟩ := Fragment.infinity (U := U)
  have t : e ≈ᵛ empty := ext fun y =>
    ⟨fun k => (n y k).elim,fun k => (nothing k).elim⟩
  refine ⟨a,m.left t,fun x g => ?_⟩
  obtain ⟨s,k,l⟩ := h x g
  exact k.left (ext fun y => (Iff.intro (l y).1 (l y).2).trans successorAt.symm)

structure Carrier (U : Universe) [Fragment U] where
  pool : Obj U
  initial : empty ∈ᵛ pool
  step : ∀ {x}, x ∈ᵛ pool → successor x ∈ᵛ pool
  inj : ∀ {x y}, x ∈ᵛ pool → y ∈ᵛ pool → successor x ≈ᵛ successor y → x ≈ᵛ y

theorem carrier : Nonempty (Carrier U) := by
  obtain ⟨a,h,k⟩ := inductiveSet (U := U)
  let b := cut a Transitive transitiveFormula.form
  refine ⟨b,cutAt.mpr ⟨h,transitiveEmpty⟩,?_,?_⟩
  · intro x p
    obtain ⟨g,t⟩ := cutAt.mp p
    exact cutAt.mpr ⟨k x g,t.step⟩
  intro x y p q
  exact (cutAt.mp p).2.injective (cutAt.mp q).2

namespace Carrier
variable (K : Carrier U)
def labels := power K.pool
def bounds := power K.labels

def shiftProperty (x y : Obj U) := ∃ z, z ∈ᵛ x ∧ y ≈ᵛ successor z

theorem shiftFormula : Relation (U := U) shiftProperty := by
  intro C x y u v
  unfold shiftProperty
  apply Says.existsOne
  exact ((Term.here _).mem u.old).and (v.old.eq (Term.here _).successor)

theorem available (x : Obj U) : FormulaFor (shiftProperty x) :=
  shiftFormula (.param _) (.here _)

def low (x : Obj U) := cut K.pool (shiftProperty x) (available x)
def high (x : Obj U) := combine (single empty) (K.low x)

variable {K} {x y z : Obj U}
theorem lowAt : z ∈ᵛ K.low x ↔ z ∈ᵛ K.pool ∧ shiftProperty x z := cutAt

theorem highAt : z ∈ᵛ K.high x ↔ z ≈ᵛ empty ∨ z ∈ᵛ K.low x :=
  combineAt.trans (or_congr singleAt Iff.rfl)

theorem lowHere (K : Carrier U) (x : Obj U) : K.low x ∈ᵛ K.labels :=
  powerAt.mpr fun _ k => (lowAt.mp k).1

theorem highHere (K : Carrier U) (x : Obj U) : K.high x ∈ᵛ K.labels :=
  powerAt.mpr fun _ k => (highAt.mp k).elim (fun e => K.initial.left e.symm)
    (fun g => (lowAt.mp g).1)

theorem lowEq (K : Carrier U) (h : x ≈ᵛ y) : K.low x ≈ᵛ K.low y :=
  ext fun _ => lowAt.trans ((and_congr Iff.rfl (exists_congr fun _ =>
    and_congr (memEq (.refl _) h) Iff.rfl)).trans lowAt.symm)

theorem highEq (K : Carrier U) (h : x ≈ᵛ y) : K.high x ≈ᵛ K.high y :=
  ext fun _ => highAt.trans ((or_congr Iff.rfl
    (memEq (.refl _) (K.lowEq h))).trans highAt.symm)

theorem nonempty (K : Carrier U) (x : Obj U) : empty ∈ᵛ K.high x :=
  highAt.mpr (.inl (.refl _))

theorem noZero (K : Carrier U) (x : Obj U) : ¬empty ∈ᵛ K.low x := by
  intro h
  obtain ⟨a,_,t⟩ := (lowAt.mp h).2
  exact successorApart a t

theorem disjoint (K : Carrier U) (x y : Obj U) : ¬K.low x ≈ᵛ K.high y :=
  fun e => K.noZero x ((K.nonempty y).right e.symm)

theorem onLow (zIn : z ∈ᵛ K.pool) (h : x ∈ᵛ K.labels) : successor z ∈ᵛ K.low x ↔ z ∈ᵛ x := by
  constructor
  · intro u
    obtain ⟨a,g,t⟩ := (lowAt.mp u).2
    exact g.left (K.inj zIn (powerAt.mp h _ g) t).symm
  exact fun g => lowAt.mpr ⟨K.step (powerAt.mp h _ g),z,g,.refl _⟩

theorem onHigh (zIn : z ∈ᵛ K.pool) (h : x ∈ᵛ K.labels) :
    successor z ∈ᵛ K.high x ↔ z ∈ᵛ x :=
  highAt.trans (Iff.trans ⟨fun u => u.resolve_left (fun e => successorApart z e.symm),
    Or.inr⟩ (onLow zIn h))

theorem lowInj (h : x ∈ᵛ K.labels) (k : y ∈ᵛ K.labels)
    (e : K.low x ≈ᵛ K.low y) : x ≈ᵛ y := by
  apply ext
  intro z
  exact ⟨fun u => (onLow (powerAt.mp h _ u) k).mp
    (((onLow (powerAt.mp h _ u) h).mpr u).right e),
    fun v => (onLow (powerAt.mp k _ v) h).mp
    (((onLow (powerAt.mp k _ v) k).mpr v).right e.symm)⟩

theorem highInj (h : x ∈ᵛ K.labels) (k : y ∈ᵛ K.labels)
    (e : K.high x ≈ᵛ K.high y) : x ≈ᵛ y := by
  apply ext
  intro z
  exact ⟨fun u => (onHigh (powerAt.mp h _ u) k).mp
    (((onHigh (powerAt.mp h _ u) h).mpr u).right e),
    fun v => (onHigh (powerAt.mp k _ v) h).mp
    (((onHigh (powerAt.mp k _ v) k).mpr v).right e.symm)⟩

variable {C : Context U} {a : C.X → Obj U}

theorem lowTerm (K : Carrier U) (u : Term C a) : Term C (fun w => K.low (a w)) :=
  Term.cut (p := fun w => shiftProperty (a w)) (.param _) (shiftFormula u.old (.here _))

theorem highTerm (K : Carrier U) (u : Term C a) : Term C (fun w => K.high (a w)) :=
  (Term.param _).combine (K.lowTerm u)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
