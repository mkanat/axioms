import ReasonProblem.Diagrams.UniquenessOfInternalPositions

/-! An expressible relation says that two descriptions have equal positions. It is
transitive by uniqueness and stable under brackets. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
open Space (point bracket)
open Grammar Labels Fraction
namespace Positions

variable [Cases] {s i j x y z : Word} {f r : Sign} {a b c d : Fraction}

theorem Fixed.unique (l : Fixed f x a) (m : Fixed f x b) : Equal a b := l.2 _ m.1

theorem injects (e : Numbering s f) (u : Listed s i) (v : Listed s j)
    (l : Fixed f (point i) a) (m : Fixed f (point j) b) (h : Equal a b) : Eqv i j := by
  obtain ⟨x,g,w⟩ := e.1 i u
  obtain ⟨y,k,p⟩ := e.1 j v
  have t := ((initial e g w).unique l).trans (h.trans (m.unique (initial e k p)))
  have q := Size.Le.same ((wholeLe _ _).mp t.1) ((wholeLe _ _).mp t.2)
  exact e.2.2 _ _ _ (adjust w (.self _) (q.names (valid g) (valid k))) p

def Together (f : Sign) (x y : Word) :=
  ∃ a b, Fixed f x a ∧ Fixed f y b ∧ Equal a b

theorem together (f : Sign) : Link (Together f) := by
  intro C x y l m
  unfold Together
  apply MeasureTest.some
  intro D u a p
  apply MeasureTest.some
  intro E v b q
  exact (fixedName f (v.term (u.term l)) (p.shift v)).and
    ((fixedName f (v.term (u.term m)) q).and ((p.shift v).eq q))

theorem Together.symm (h : Together f x y) : Together f y x :=
  let ⟨_,_,l,r,t⟩ := h
  ⟨_,_,r,l,t.symm⟩

theorem Together.trans (h : Together f x y) (v : Together f y z) : Together f x z :=
  let ⟨_,_,l,r,t⟩ := h
  let ⟨_,_,a,b,k⟩ := v
  ⟨_,_,l,b,t.trans ((r.unique a).trans k)⟩

theorem Together.both {w : Word} (h : Together f x y) (v : Together f z w) :
    Together f (bracket x z) (bracket y w) :=
  let ⟨_,_,l,r,t⟩ := h
  let ⟨_,_,a,b,k⟩ := v
  ⟨_,_,l.joint a,r.joint b,t.midpoint k⟩

end Positions
end

/-! The midpoint rules verify the three exchange conditions, so the grammar cannot
identify descriptions at distinct positions. -/
section
open Space (point bracket)
open Grammar Labels Fraction
namespace Positions

variable [Cases] {s i j x y z : Word} {f r : Sign} {a b c d : Fraction}

theorem samePlace (e : Numbering s f) (h : Grammar.Same s x y) : Together f x y := by
  have u {t p : Word} (g : Eqv s t) (k : Form t p) : ∃ a, Fixed f p a :=
    position e ((formName.shift g (.self _)).mpr k)
  refine onSame (r := fun t p q => Eqv s t → Together f p q)
    (fun n l m => ((Named.given s).eq n).imp (together f l m)) ?_ h (.self _)
  refine ⟨?_,fun l g => (l g).symm,fun l m g => (l g).trans (m g),
    fun l m g => (l g).both (m g),?_,?_,?_⟩
  · intro _ _ k g
    obtain ⟨_,l⟩ := u g k
    exact ⟨_,_,l,l,.refl _⟩
  · intro _ _ _ v w g
    obtain ⟨_,a⟩ := u g v
    obtain ⟨_,b⟩ := u g w
    exact ⟨_,_,a.joint b,b.joint a,balanced _ _⟩
  · intro _ _ _ _ _ v w i j g
    obtain ⟨_,a⟩ := u g v
    obtain ⟨_,b⟩ := u g w
    obtain ⟨_,c⟩ := u g i
    obtain ⟨_,d⟩ := u g j
    exact ⟨_,_,(a.joint b).joint (c.joint d),(a.joint c).joint (b.joint d),grouping _ _ _ _⟩
  intro _ _ k g
  obtain ⟨_,a⟩ := u g k
  exact ⟨_,_,a.joint a,a,unchanged _⟩

theorem coincide (e : Numbering s f) (h : Grammar.Same s x y)
    (l : Fixed f x a) (r : Fixed f y b) : Equal a b :=
  let ⟨_,_,m,n,t⟩ := samePlace e h
  (l.unique m).trans (t.trans (n.unique r))

theorem apart (e : Numbering s f) (l : Fixed f x a)
    (r : Fixed f y b) (k : ¬Equal a b) : ¬Grammar.Same s x y :=
  fun h => k (coincide e h l r)

end Positions
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
