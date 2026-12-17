import ReasonProblem.Diagrams.LastNameStep

/-! At any ordinary literal input, every result from a batch of spelled names
denotes the intended object. Conversely one spelled result works whenever a
particular finite group of labels is available. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {d x a : Obj U} {R : Reader K} {f : Sign → Obj U}

theorem Names.sign (h : Names K f x a) : x ∈ᵛ K.signs :=
  let ⟨i,k,_⟩ := h
  (K.lit i).left k.symm

theorem Faithful.runs (h : Faithful f R) (c : Covers f) (i : Sign) :
    ∃ x, Names K f x (node (K.literal i)) ∧ Enough K (fun d => R.Run d (K.literal i) x) := by
  induction i with
  | tip => exact ⟨K.literal R.start,⟨_,.refl _,h.start⟩,.always _ (R.startHere)⟩
  | fork a b l r =>
    obtain ⟨_,p,t⟩ := l
    obtain ⟨_,q,u⟩ := r
    obtain ⟨z,k,v⟩ := h.find c (K.lit a) (K.lit b) p q
    refine ⟨z,k,?_⟩
    apply ((t.and u).and v).map
    exact fun d g => g.1.1.combine g.1.2 (K.lit a) (K.lit b) p.sign q.sign g.2

theorem Faithful.sound (h : Faithful f R) (d0 : OrdinaryBatch K d)
    (i : Sign) (t : R.Run d (K.literal i) x) : Names K f x (node (K.literal i)) := by
  induction i generalizing x with
  | tip =>
    rcases t.last d0.batch.1 with ⟨_,k⟩|⟨a,b,_,_,_,_,_,_,_,_,_,e⟩
    · exact ⟨_,k,h.start⟩
    exact (K.apart a b e.symm).elim
  | fork a b l r =>
    rcases t.last d0.batch.1 with ⟨e,_⟩|⟨s,t,u,v,p,q,_,_,left,right,k,e⟩
    · exact (K.apart _ _ e).elim
    obtain ⟨g,m⟩ := parts (K.lit a) (K.lit b) p q e
    exact h.output d0.spelled (l (left.change g.symm (.refl _)))
      (r (right.change m.symm (.refl _))) k

theorem Faithful.available (h : Faithful f R) (c : Covers f)
    (b : Batch K d) (i : Sign) (t : ∃ x, R.Run d (K.literal i) x) :
    ∃ x, R.Run d (K.literal i) x ∧ Names K f x (node (K.literal i)) := by
  obtain ⟨x,k,g⟩ := h.runs c i
  rcases g.test d b with s|s
  · exact ⟨x,s,k⟩
  obtain ⟨y,u⟩ := t
  exact ⟨y,u,h.sound ⟨b,s⟩ i u⟩

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
