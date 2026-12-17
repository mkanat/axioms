import ReasonProblem.Diagrams.ACertifiedSearchTree

/-! A standard input has a result on sufficient batches. In
every ordinary batch each result names the intended node. These statements
concern an arbitrary external assignment of names to sets. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Search
variable {f : Sign → Obj U} {R : Search K}

variable {d s t x : Obj U}

theorem Run.change (u : R.Run d s x) (e : s ≈ᵛ t) : R.Run d t x :=
  (edgeEq (.refl _) e (.refl _)).mp u

theorem Ready.runs (h : Ready f R) (c : SelfNames.Covers f) (i : Sign) :
    ∃ x, Names K f x (node (K.literal i)) ∧ Enough K (fun d => R.Run d (K.literal i) x) := by
  induction i with
  | tip => exact ⟨K.literal R.start,⟨_,.refl _,h.start⟩,.always _ R.startHere⟩
  | fork a b l r =>
    obtain ⟨x,p,t⟩ := l
    obtain ⟨y,q,u⟩ := r
    obtain ⟨z,k,v⟩ := h.find c (K.lit a) (K.lit b) p q
    refine ⟨z,k,?_⟩
    apply ((t.and u).and v).map
    exact fun d g => Rule.unfoldAt.mpr ⟨⟨K.lit _,k.sign⟩,
      .inr ⟨K.literal a,K.literal b,x,y,K.lit a,K.lit b,p.sign,q.sign,g.1.1,g.1.2,g.2,.refl _⟩⟩

theorem Ready.sound (h : Ready f R) (d0 : OrdinaryBatch K d)
    (i : Sign) (t : R.Run d (K.literal i) x) : Names K f x (node (K.literal i)) := by
  induction i generalizing x with
  | tip =>
    rcases (Rule.unfoldAt.mp t).2 with ⟨_,k⟩|⟨a,b,_,_,_,_,_,_,_,_,_,e⟩
    · exact ⟨_,k,h.start⟩
    exact (K.apart a b e.symm).elim
  | fork a b l r =>
    rcases (Rule.unfoldAt.mp t).2 with ⟨e,_⟩|⟨s,t,u,v,p,q,_,_,left,right,k,e⟩
    · exact (K.apart _ _ e).elim
    obtain ⟨g,m⟩ := parts (K.lit a) (K.lit b) p q e
    exact h.output d0.spelled (l (Run.change left g.symm)) (r (Run.change right m.symm)) k

end Search

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
