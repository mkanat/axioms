import ReasonProblem.Diagrams.InternalSumsAndProducts

/-! Order means that a remaining part can be supplied. The existence of a part is a
formula of the model. -/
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
namespace Size
variable [Cases] {a b c d x y z : Size}

def Le (a b : Size) := ∃ c, Same (a + c) b
def Lt (a b : Size) := Le a.next b

scoped instance : LE Size where le := Le
scoped instance : LT Size where lt := Lt

theorem samePlus (a b c d : Size) : Same ((a + b) + (c + d)) ((a + c) + (b + d)) :=
  (assoc _ _ _).trans (((Same.refl a).plus (rotate b c d)).trans (assoc _ _ _).symm)

theorem rightCancel (h : Same (a + b) (c + b)) : Same a c := by
  refine Condition.induct (p := fun n => Same (a + n) (c + n) → Same a c) ?_ ?_ ?_ b h
  · intro C _ t
    exact (((Numeric.given a).plus t).same ((Numeric.given c).plus t)).imp
      ((Numeric.given a).same (.given c))
  · exact fun e => (plusZero _).symm.trans (e.trans (plusZero _))
  exact fun _ k e => k (cancel ((plusNext _ _).symm.trans (e.trans (plusNext _ _))))

theorem leftCancel (h : Same (a + b) (a + c)) : Same b c :=
  rightCancel ((swap _ _).trans (h.trans (swap _ _)))

theorem Same.le (h : Same a b) : a ≤ b := ⟨zero,(plusZero _).trans h⟩
theorem refl (a : Size) : a ≤ a := (Same.refl _).le
theorem first (a : Size) : zero ≤ a := ⟨a,zeroPlus _⟩
theorem increase (a b : Size) : a ≤ a + b := ⟨b,.refl _⟩
theorem raise (a : Size) : a ≤ a.next :=
  ⟨one,(plusNext _ _).trans (plusZero _).next⟩

theorem Le.chain (t : a ≤ b) (v : b ≤ c) : a ≤ c := by
  obtain ⟨x,h⟩ := t
  obtain ⟨y,k⟩ := v
  exact ⟨x+y,(assoc _ _ _).symm.trans ((h.plus (.refl _)).trans k)⟩

theorem Le.next (t : a ≤ b) : a.next ≤ b.next :=
  let ⟨x,h⟩ := t
  ⟨x,(nextPlus _ _).trans h.next⟩

theorem Le.lower (t : a.next ≤ b.next) : a ≤ b :=
  let ⟨x,h⟩ := t
  ⟨x,cancel ((nextPlus _ _).symm.trans h)⟩

theorem Lt.le (t : a < b) : a ≤ b := Le.chain (raise a) t
theorem Lt.thenLe (t : a < b) (v : b ≤ c) : a < c := Le.chain t v
theorem Le.thenLt (t : a ≤ b) (v : b < c) : a < c := Le.chain (Le.next t) v

theorem impossible (a : Size) : ¬a < a := by
  rintro ⟨u,h⟩
  have e := (plusNext a u).trans ((nextPlus a u).symm.trans (h.trans (plusZero a).symm))
  exact nonzero _ (leftCancel e)

end Size
end

/-! Strict and weak comparison and quantification of a variable summand all use
internal predicates. -/
section
open Size
variable [Cases] {C : Scope} {a b : C.X → Size}

theorem Numeric.le (l : Numeric C a) (r : Numeric C b) :
    Definable C (fun u => a u ≤ b u) := by
  apply Family.some (p := fun u x => Size.Same (a u + x) (b u))
  intro D f x k
  exact ((l.shift f).plus k).same (r.shift f)

theorem Numeric.lt (l : Numeric C a) (r : Numeric C b) :
    Definable C (fun u => a u < b u) := l.next.le r

namespace Size
variable {i j k : Size}

theorem casesOf (h : i ≤ j) : Same i j ∨ i < j := by
  obtain ⟨d,e⟩ := h
  rcases split d with t|⟨v,t⟩
  · exact .inl ((((Same.refl i).plus t).trans (plusZero _)).symm.trans e)
  exact .inr ⟨v,(nextPlus _ _).trans
    ((plusNext _ _).symm.trans (((Same.refl _).plus t.symm).trans e))⟩

theorem order (i j : Size) : i < j ∨ j ≤ i := by
  refine Condition.induct (p := fun x => i < x ∨ x ≤ i) ?_ (.inr (first _)) ?_ j
  · exact fun ⦃_⦄ _ t => Definable.or Cases.em ((Numeric.given _).lt t) (t.le (.given _))
  intro m h
  rcases h with h|h
  · exact .inl (Le.next (Lt.le h))
  rcases casesOf h with e|e
  · exact .inl e.symm.next.le
  exact .inr e

theorem Lt.notLe (h : i < j) (e : j ≤ i) : False := impossible _ (Lt.thenLe h e)
theorem Le.same (h : i ≤ j) (e : j ≤ i) : Same i j :=
  (casesOf h).resolve_right fun t => Lt.notLe t e

theorem trichotomy (i j : Size) : i < j ∨ j < i ∨ Same i j :=
  (order i j).imp id fun l => (order j i).imp id fun r => Le.same r l

end Size
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
