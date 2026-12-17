import ReasonProblem.Diagrams.RepeatedReference

/-! For a fixed finite grammar a proof of a mark has a last rule. The proof
below treats the whole list uniformly, including rules that use earlier marks.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {b : Book} {r : Rules V} {ρ : V → Sign} {t : Sign}

def Last (b : Book) (t : Sign) : {V : Type} → Rules V → (V → Sign) → Prop
  | _,.mark p,ρ => t = p.value signs ρ
  | _,.given p r,ρ => Written b (p.value signs ρ) ∧ Last b t r ρ
  | _,.both r s,ρ => Last b t r ρ ∨ Last b t s ρ
  | _,.every r,ρ => ∃ x, Last b t r (place ρ x)

theorem applyRule (h : Use b r ρ) (g : Last b t r ρ) : Written b t := by
  induction r with
  | mark _ => exact ⟨_,_,_,h,Eq.symm g⟩
  | given _ _ ih =>
    obtain ⟨_,_,_,v,e⟩ := g.1
    exact ih (.pass h v e) g.2
  | both _ _ l k => exact g.elim (l (.first h)) (k (.second h))
  | every _ ih =>
    obtain ⟨x,m⟩ := g
    exact ih (.supply x h) m

theorem traceRule (h : Use b r ρ) (g : Last b t r ρ) : Last b t b Empty.elim := by
  induction h with
  | start => exact g
  | first _ f => exact f (.inl g)
  | second _ f => exact f (.inr g)
  | supply x _ f => exact f ⟨x,g⟩
  | pass _ u e f _ => exact f ⟨⟨_,_,_,u,e⟩,g⟩

theorem last_rule : Written b t ↔ Last b t b Empty.elim := by
  refine ⟨?_,applyRule .start⟩
  rintro ⟨_,_,_,k,e⟩
  exact traceRule k (Eq.symm e)

end FiniteProof

end ReasonProblem.Diagrams.Reflection
