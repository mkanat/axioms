import ReasonProblem.Diagrams.AProposedReader

/-! Recover the result of bracketing with membership tests alone. The
conditions ask which objects occur together in a record and which markers occur
in each entry. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

def MatchRecord (p : Obj U → Obj U → Prop) (e m t x y z k l r : Obj U) :=
  p k t ∧ (p z k ∧ p e z) ∧
    (p l k ∧ ¬p e l ∧ ¬p m l ∧ p x l) ∧
    (p r k ∧ ¬p e r ∧ p m r ∧ p y r)

def Reader.matches (R : Reader K) (x y z k l r : Obj U) :=
  MatchRecord R.test (K.literal R.zero) (K.literal R.one) (K.literal R.records) x y z k l r

def InTable (K : Carrier U) (x y z k l r : Obj U) :=
  MatchRecord Mem empty mark (table K) x y z k l r

variable {f : Sign → Obj U} {R : Reader K}
  {x y z k l r a b c t u v : Obj U}

theorem Faithful.transfer (h : Faithful f R) (i : Names K f x a) (j : Names K f y b)
    (w : Names K f z c) (m : Names K f k t) (p : Names K f l u) (q : Names K f r v) :
    R.matches x y z k l r ↔ InTable K a b c t u v := by
  have e : Names K f (K.literal R.zero) empty := ⟨_,.refl _,h.zero⟩
  have n : Names K f (K.literal R.one) mark := ⟨_,.refl _,h.one⟩
  have o : Names K f (K.literal R.records) (table K) := ⟨_,.refl _,h.records⟩
  exact and_congr (h.read m o) (and_congr (and_congr (h.read w m) (h.read e w))
    (and_congr (and_congr (h.read p m) (and_congr (not_congr (h.read e p))
      (and_congr (not_congr (h.read n p)) (h.read i p))))
    (and_congr (h.read q m) (and_congr (not_congr (h.read e q))
      (and_congr (h.read n q) (h.read j q))))))

theorem exhibit (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    InTable K (node x) (node y) (node (K.bracket x y))
      (triple x y (K.bracket x y)) (left x) (right y) :=
  ⟨record l r,⟨inTriple.mpr (.inr (.inr (.refl _))),pairLeft _ _⟩,
    ⟨inTriple.mpr (.inl (.refl _)),leftOut _,missing _,pairLeft _ _⟩,
    inTriple.mpr (.inr (.inl (.refl _))),rightOut _,pairLeft _ _,pairRight _ _⟩

theorem recover (h : InTable K (node x) (node y) z k l r) : z ≈ᵛ node (K.bracket x y) := by
  obtain ⟨g,⟨a,b⟩,⟨c,d,e,m⟩,i,j,n,t⟩ := h
  obtain ⟨A,B,_,_,w⟩ := tableAt.mp g
  have L := firstEntry (c.right w) d e
  have H := secondEntry (i.right w) j n
  have u := nodeInj (singleAt.mp (m.right L))
  have v := nodeInj ((pairAt.mp (t.right H)).resolve_left (nodeNotMark _))
  have q := K.bracketEq u v
  exact (output (a.right w) b).trans (pairEq (.refl _) (pairEq q.symm q.symm))

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
