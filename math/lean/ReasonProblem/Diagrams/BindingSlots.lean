import ReasonProblem.Diagrams.InternalFunctions

/-! An assignment is a member of an internal function space. Binding a letter
puts its new value at the blank position, and each bracket position reads the
old slot at its right part. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

def Bind (K : Carrier U) (g x i y : Obj U) :=
  (i ≈ᵛ empty ∧ y ≈ᵛ x) ∨ ∃ a b, a ∈ᵛ K.signs ∧ b ∈ᵛ K.signs ∧
    i ≈ᵛ K.bracket a b ∧ y ≈ᵛ pull g b

variable {C : Context U} {d s t u : C.X → Obj U}
  {g x y i a b Y : Obj U}

theorem bindFormula (K : Carrier U) (h : Term C d) (k : Term C s)
    (l : Term C t) (m : Term C u) :
    Says C (fun w => K.Bind (d w) (s w) (t w) (u w)) := by
  unfold Bind
  apply Says.or ((l.eq (.param _)).and (m.eq k))
  apply Says.existsOne
  apply Says.existsOne
  have a := (Term.here C).old
  have b := Term.here C.more
  exact (a.mem (.param _)).and ((b.mem (.param _)).and
    ((l.old.old.eq (K.bracketTerm a b)).and (m.old.old.eq (h.old.old.pull b))))

theorem bindRel (K : Carrier U) (g x : Obj U) : Relation (K.Bind g x) :=
  fun l m => K.bindFormula (.param _) (.param _) l m

def bind (K : Carrier U) (Y g x : Obj U) :=
  draw K.signs Y (K.Bind g x) (K.bindRel g x)

theorem bindTerm (K : Carrier U) (Y : Obj U) (h : Term C d) (k : Term C s) :
    Term C (fun w => K.bind Y (d w) (s w)) :=
  Term.draw (r := fun w => K.Bind (d w) (s w)) (h := fun _ => K.bindRel _ _)
    (.param _) (.param _) (K.bindFormula h.old.old k.old.old (Term.here C).old (.here _))

theorem bindAt : Edge (K.bind Y g x) i y ↔
    (i ∈ᵛ K.signs ∧ y ∈ᵛ Y) ∧ K.Bind g x i y := drawn

theorem head (t : x ∈ᵛ Y) (K : Carrier U) (g : Obj U) :
    pull (K.bind Y g x) empty ≈ᵛ x := by
  apply pulled (bindAt.mpr ⟨⟨K.blank,t⟩,.inl ⟨.refl _,.refl _⟩⟩)
  intro z h
  rcases (bindAt.mp h).2 with ⟨_,e⟩|⟨_,_,_,_,e,_⟩
  · exact e
  exact (K.apart _ _ e.symm).elim

theorem tail (m : g ∈ᵛ functions K.signs Y)
    (x : Obj U) (l : a ∈ᵛ K.signs) (r : b ∈ᵛ K.signs) :
    pull (K.bind Y g x) (K.bracket a b) ≈ᵛ pull g b := by
  apply pulled (bindAt.mpr
    ⟨⟨joined l r,applyIn m r⟩,.inr ⟨a,b,l,r,.refl _,.refl _⟩⟩)
  intro z h
  rcases (bindAt.mp h).2 with ⟨e,_⟩|⟨_,_,u,v,e,k⟩
  · exact (K.apart _ _ e).elim
  exact k.trans (pullEq (.refl _) (parts l r u v e).2.symm)

theorem bindIn (m : g ∈ᵛ functions K.signs Y) (t : x ∈ᵛ Y) :
    K.bind Y g x ∈ᵛ functions K.signs Y := by
  apply functional (drawIn (h := K.bindRel g x))
  intro i h
  rcases shape h with e|⟨a,b,l,r,e⟩
  · refine ⟨x,t,bindAt.mpr ⟨⟨h,t⟩,.inl ⟨e,.refl _⟩⟩,?_⟩
    intro z k
    rcases (bindAt.mp k).2 with ⟨_,u⟩|⟨_,_,_,_,u,_⟩
    · exact u
    exact (K.apart _ _ (u.symm.trans e)).elim
  refine ⟨pull g b,applyIn m r,bindAt.mpr
    ⟨⟨h,applyIn m r⟩,.inr ⟨a,b,l,r,e,.refl _⟩⟩,?_⟩
  intro z k
  rcases (bindAt.mp k).2 with ⟨u,_⟩|⟨_,_,p,q,u,v⟩
  · exact (K.apart _ _ (e.symm.trans u)).elim
  exact v.trans (pullEq (.refl _) (parts p q l r (u.symm.trans e)).2)

theorem bindEq (K : Carrier U) (Y : Obj U) (d : a ≈ᵛ b) (h : x ≈ᵛ y) :
    K.bind Y a x ≈ᵛ K.bind Y b y := by
  have f : Relation (fun g z => K.bind Y a x ≈ᵛ K.bind Y g z) :=
    fun l r => (Term.param _).eq (K.bindTerm Y l r)
  exact (Relation.respects (p := fun g z => K.bind Y a x ≈ᵛ K.bind Y g z) f d h).mp
    (Equal.refl _)

def names (K : Carrier U) := functions K.signs K.signs
def rows (K : Carrier U) := functions K.signs (power K.signs)
def addN (K : Carrier U) (g x : Obj U) := K.bind K.signs g x
def addP (K : Carrier U) (g x : Obj U) := K.bind (power K.signs) g x

theorem nameHere (K : Carrier U) : constant K.signs K.signs empty ∈ᵛ K.names :=
  constantMap _ K.blank

theorem rowHere (K : Carrier U) :
    constant K.signs (power K.signs) empty ∈ᵛ K.rows :=
  constantMap _ (powerAt.mpr fun _ k => (nothing k).elim)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
