import ReasonProblem.Diagrams.InterpretationTests

/-! The usual guarded interpretation of every pure set formula in the
two-sorted proof language. The recursive function produces syntax, including
the guarding domain tests at new slots. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

namespace Interpretation
variable {I J A B N V X : Type} (F : Interpretation I J A B)

def insert (e : X → Tuple I J N V) :
    Option X → Tuple I J (I ⊕ N) (J ⊕ V) :=
  place (fun i => (e i).behind) frontTuple

def translate : {X N V : Type} → Formula X → Tuple A B N V →
    (X → Tuple I J N V) → Sentence N V
  | _,_,_,.equal i j,θ,e => relate F.equal θ (e i) (e j)
  | _,_,_,.member i j,θ,e => relate F.member θ (e i) (e j)
  | _,_,_,.bot,_,_ => .absurd
  | _,_,_,.and p q,θ,e => .and (translate p θ e) (translate q θ e)
  | _,_,_,.or p q,θ,e => .imp (negF (translate p θ e)) (translate q θ e)
  | _,_,_,.imp p q,θ,e => .imp (translate p θ e) (translate q θ e)
  | _,_,_,.all p,θ,e => over F.writings F.predicates
      (.imp (F.domainAt θ.behind frontTuple) (translate p θ.behind (insert e)))
  | _,_,_,.ex p,θ,e => someTuple F.writings F.predicates
      (.and (F.domainAt θ.behind frontTuple) (translate p θ.behind (insert e)))

variable {F} {η : Values A B} {θ : Tuple A B N V} {ρ : N → Word} {δ : V → Sign}
  {e : X → Tuple I J N V} {τ : X → F.Item η}

theorem insertReads (h : ∀ i, (e i).reads ρ δ (τ i).val) (t : F.Item η) :
    ∀ i, (insert e i).reads (Sum.elim t.val.n ρ) (Sum.elim t.val.p δ)
      (place τ t i).val := by
  rintro (_|i)
  · exact readsFront _ _ _
  exact (h i).behind t.val

theorem translated (em : Space.ClassicalCases) (p : Formula X)
    (k : θ.reads ρ δ η) (h : ∀ i, (e i).reads ρ δ (τ i).val) :
    Means (F.translate p θ e) ρ δ ↔ Holds (F.candidate η).eq (F.candidate η).mem p τ := by
  induction p generalizing N V with
  | equal i j => exact relationTest _ k (h i) (h j)
  | member i j => exact relationTest _ k (h i) (h j)
  | bot => exact Iff.rfl
  | and _ _ l r => exact and_congr (l k h) (r k h)
  | imp _ _ l r => exact imp_congr (l k h) (r k h)
  | or p q l r =>
    apply (imp_congr (not_congr (l k h)) (r k h)).trans
    exact ⟨fun u => (em _).elim Or.inl (fun t => Or.inr (u t)),
      fun u v => u.elim (fun t => (v t).elim) id⟩
  | all p ih =>
    apply (forAllTuples F.writings F.predicates _ ρ δ).trans
    constructor
    · intro g x
      have t := (F.domainTest (k.behind x.val) (readsFront x.val ρ δ)).mpr x.property
      exact (ih (k.behind x.val) (insertReads h x)).mp (g x.val t)
    intro g x u
    have t := (F.domainTest (k.behind x) (readsFront x ρ δ)).mp u
    exact (ih (k.behind x) (insertReads h ⟨x,t⟩)).mpr (g ⟨x,t⟩)
  | ex p ih =>
    apply (forSomeTuple em F.writings F.predicates _ ρ δ).trans
    constructor
    · rintro ⟨x,t,g⟩
      have u := (F.domainTest (k.behind x) (readsFront x ρ δ)).mp t
      exact ⟨⟨x,u⟩,(ih (k.behind x) (insertReads h ⟨x,u⟩)).mp g⟩
    rintro ⟨x,g⟩
    have t := (F.domainTest (k.behind x.val) (readsFront x.val ρ δ)).mpr x.property
    exact ⟨x.val,t,(ih (k.behind x.val) (insertReads h x)).mpr g⟩

end Interpretation

end Henkin

end ReasonProblem.Diagrams.Reflection
