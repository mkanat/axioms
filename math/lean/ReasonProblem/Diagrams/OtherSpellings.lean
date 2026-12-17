import ReasonProblem.Diagrams.FormulasOnSigns

/-! An alternate code may put a writing anywhere in the interpretation. Only
the operation of combining two actual codes has to be expressible and correct
there. No single set of all codes is required. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

def Ternary (P : Obj U → Obj U → Obj U → Prop) :=
  ∀ {C : Context U} {x y z : C.X → Obj U}, Term C x → Term C y → Term C z →
    Says C (fun w => P (x w) (y w) (z w))

omit [Fragment U] in
theorem Ternary.change {p : Obj U → Obj U → Obj U → Prop} {x y z a b c : Obj U}
    (h : Ternary p) (u : x ≈ᵛ a) (v : y ≈ᵛ b) (t : z ≈ᵛ c) : p x y z ↔ p a b c :=
  have l : FormulaFor (fun i => p i y z) := h (.here _) (.param _) (.param _)
  have r : Relation (p a) := fun s t => h (.param _) s t
  (l.respects u).trans (r.respects v t)

structure Spelling (U : Universe) where
  code : Sign → Obj U
  join : Obj U → Obj U → Obj U → Prop
  formula : Ternary join
  correct : ∀ i j z, join (code i) (code j) z ↔ z ≈ᵛ code (fork i j)

namespace Spelling
variable (P : Spelling U) (K : Carrier U)

def Justifies (g s z : Obj U) :=
  (s ≈ᵛ empty ∧ z ≈ᵛ P.code tip) ∨
    ∃ a b x y, a ∈ᵛ K.signs ∧ b ∈ᵛ K.signs ∧ s ≈ᵛ K.bracket a b ∧
      Edge g a x ∧ Edge g b y ∧ P.join x y z

def Valid (g : Obj U) := ∀ s z, Edge g s z → P.Justifies K g s z

def Encodes (s z : Obj U) := ∃ g, P.Valid K g ∧ Edge g s z

theorem formulaOn : Relation (P.Encodes K) := by
  intro C u v h t
  unfold Encodes
  apply Says.existsOne
  apply Says.and _ ((Term.here _).edge h.old t.old)
  unfold Valid
  apply Says.forallAll
  apply Says.forallAll
  have g := (Term.here C).old.old
  have s := (Term.here C.more).old
  have z := Term.here C.more.more
  apply Says.imp (g.edge s z)
  unfold Justifies
  apply Says.or ((s.eq (.param _)).and (z.eq (.param _)))
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  have a := (Term.here C.more.more.more).old.old.old
  have b := (Term.here C.more.more.more.more).old.old
  have x := (Term.here C.more.more.more.more.more).old
  have y := Term.here C.more.more.more.more.more.more
  have r := g.old.old.old.old
  apply Says.and (a.mem (.param _))
  apply Says.and (b.mem (.param _))
  apply Says.and (s.old.old.old.old.eq (K.bracketTerm a b))
  apply Says.and (r.edge a x)
  apply Says.and (r.edge b y)
  exact P.formula x y z.old.old.old.old

end Spelling

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
