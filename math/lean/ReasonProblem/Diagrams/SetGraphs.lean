import ReasonProblem.Diagrams.OrderedTerms

/-! Separation for relations, including the proof that each pair test respects
change of representatives. Reading a single-valued row takes a union over the
possible values. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

variable {U : Universe} [Fragment U] {p : Obj U → Obj U → Prop}
  {x y a b t g : Obj U} {C : Context U} {u v : C.X → Obj U}

omit [Fragment U] in
theorem Relation.respects (h : Relation p) (l : a ≈ᵛ x) (r : b ≈ᵛ y) :
    p a b ↔ p x y :=
  have k : FormulaFor (fun t => p t b) := h (.here _) (.param _)
  have m : FormulaFor (fun t => p x t) := h (.param _) (.here _)
  (k.respects l).trans (m.respects r)

def Match (p : Obj U → Obj U → Prop) (t : Obj U) :=
  ∃ x y, t ≈ᵛ ordered x y ∧ p x y

theorem matched (h : Relation p) : Property (Match p) := by
  intro D f k
  unfold Match
  apply Says.existsOne
  apply Says.existsOne
  have l := (Term.here D).old
  have r := Term.here D.more
  exact (k.old.old.eq (l.ordered r)).and (h l r)

theorem matchPair (h : Relation p) : Match p (ordered a b) ↔ p a b := by
  refine ⟨?_,fun k => ⟨_,_,.refl _,k⟩⟩
  rintro ⟨x,y,e,k⟩
  obtain ⟨l,r⟩ := orderedInj e
  exact (Relation.respects h l r).mpr k

def draw (x y : Obj U) (p : Obj U → Obj U → Prop) (h : Relation p) :=
  cut (product x y) (Match p) (Property.form (matched h))

theorem drawn {h : Relation p} : Edge (draw x y p h) a b ↔
    (a ∈ᵛ x ∧ b ∈ᵛ y) ∧ p a b :=
  cutAt.trans (and_congr productPair (matchPair h))

theorem drawIn {h : Relation p} : draw x y p h ∈ᵛ power (product x y) :=
  powerAt.mpr fun _ k => (cutAt.mp k).1

theorem Term.draw {r : C.X → Obj U → Obj U → Prop} {h : ∀ w, Relation (r w)}
    (l : Term C u) (k : Term C v)
    (f : Says C.more.more (fun w => r w.1.1 w.1.2 w.2)) :
    Term C (fun w => Target.draw (u w) (v w) (r w) (h w)) := by
  apply Term.cut (p := fun w => Match (r w)) (l.product k)
  unfold Match
  apply Says.existsOne
  apply Says.existsOne
  apply Says.and ((here C).old.old.eq ((here C.more).old.ordered (here _)))
  obtain ⟨q,m⟩ := f
  let σ : Option (Option C.V) → Option (Option (Option C.V)) :=
    place (fun i => some (place (fun j => some (some j)) none i)) none
  refine ⟨Coding.rename q σ,fun w => ?_⟩
  apply (Coding.renamed _ _ q σ _ (C.more.more.env ((w.1.1.1,w.1.2),w.2)) _).trans
  · exact m _
  rintro (_|_|i) <;> rfl

def pull (g x : Obj U) :=
  union (cut (union (union g)) (Edge g x) ((Term.param _).edge (.param _) (.here _)))

theorem Term.pull (d : Term C u) (k : Term C v) :
    Term C (fun w => Target.pull (u w) (v w)) :=
  (Term.cut (p := fun w => Edge (u w) (v w)) d.union.union
    (d.old.edge k.old (.here _))).union

theorem endpoints (e : Edge g x y) : y ∈ᵛ union (union g) :=
  unionAt.mpr ⟨_,unionAt.mpr ⟨_,e,pairRight _ _⟩,pairRight _ _⟩

theorem pullAt : t ∈ᵛ pull g x ↔ ∃ z, Edge g x z ∧ t ∈ᵛ z := by
  apply unionAt.trans
  exact exists_congr fun _ => and_congr
    (cutAt.trans ⟨And.right,fun h => ⟨endpoints h,h⟩⟩) Iff.rfl

theorem pullEq (d : g ≈ᵛ a) (k : x ≈ᵛ b) : pull g x ≈ᵛ pull a b :=
  ext fun _ => pullAt.trans ((exists_congr fun _ =>
    and_congr (edgeEq d k (.refl _)) Iff.rfl).trans pullAt.symm)

theorem pulled (h : Edge g x y) (k : ∀ z, Edge g x z → z ≈ᵛ y) : pull g x ≈ᵛ y :=
  ext fun _ => pullAt.trans
    ⟨fun ⟨z,u,v⟩ => v.right (k z u),fun v => ⟨_,h,v⟩⟩

end Target

end ReasonProblem.Diagrams.Reflection
