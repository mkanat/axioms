import ReasonProblem.Diagrams.AQuestionForTheReader

/-! No formula of the interpretation, even with parameters, can give the
external membership answers on all pairs of literal names. The argument uses
neither classical logic, well-foundedness of the interpretation nor an
assumption that its signs are all literal. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {R : Reader K} {f : Sign → Obj U}

theorem Faithful.denied (h : Faithful f R) (c : Covers f) (i : Sign) :
    R.denies (K.literal i) ↔ ¬node (K.literal i) ∈ᵛ f i := by
  constructor
  · rintro ⟨d,b,u,v⟩ k
    obtain ⟨x,t,g⟩ := h.available c b i u
    exact v x t ((h.read g (Names.literal K f i)).mpr k)
  intro n
  obtain ⟨x,_,a⟩ := h.runs c i
  obtain ⟨d,k,t⟩ := a.actual
  refine ⟨d,k.batch,⟨x,t⟩,?_⟩
  intro y m r
  exact n ((h.read (h.sound k i m) (Names.literal K f i)).mp r)

theorem opposite (P : Prop) (k : P ↔ ¬P) : False :=
  let n := fun h => k.mp h h
  n (k.mpr n)

theorem impossible (h : Faithful f R) (c : Covers f) : False := by
  obtain ⟨i,k⟩ := c R.diagonal
  exact opposite _ ((memEq (.refl _) k).trans
    ((Reader.diagonalAt (K.lit i)).trans (h.denied c i)))

theorem noReader (K : Carrier U) (f : Sign → Obj U) (c : Covers f)
    (r : Obj U → Obj U → Prop) (a : Relation r) : ¬Correct K f r := by
  intro u
  obtain ⟨_,h,_⟩ := supply a u c
  exact impossible h c

theorem noTable (K : Carrier U) (f : Sign → Obj U) (c : Covers f) (g : Obj U) :
    ¬∀ i j, Edge g (K.literal i) (K.literal j) ↔ f i ∈ᵛ f j :=
  noReader K f c (Edge g) (fun l r => (Term.param _).edge l r)

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
