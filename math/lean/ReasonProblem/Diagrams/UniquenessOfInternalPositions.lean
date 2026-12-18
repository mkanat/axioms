import ReasonProblem.Diagrams.AssigningInternalPositions

/-! To exclude a second position for a particular description, refine the graph only
there. At a point the numbering already has the required uniqueness. -/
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

def Fixed (f : Sign) (x : Word) (a : Fraction) :=
  At f x a ∧ ∀ b, At f x b → Equal a b

theorem At.move (h : At f x a) (e : Eqv x y) : At f y a :=
  fun r k => by
    obtain ⟨_,_,u,v,w⟩ := h r k
    exact ⟨_,_,u,v,adjust w e (.self _)⟩

theorem Fixed.move (h : Fixed f x a) (e : Eqv x y) : Fixed f y a :=
  ⟨h.1.move e,fun _ t => h.2 _ (t.move e.symm)⟩

theorem restrict (f : Sign) (x : Word) (a : Fraction) :
    Relation (fun y b => At f y b ∧ (Eqv x y → Equal a b)) :=
  fun ⦃_⦄ _ _ t v => (canPlace f t v).and
    (((Named.given x).eq t).imp ((Measured.given a).eq v))

theorem entryEqual (e : Numbering s f) (u : Number x) (v : Entry f i x)
    (w : Number y) (k : Entry f j y) (p : Eqv i j) :
    Equal (whole (value x)) (whole (value y)) := by
  have l := e.2.1 _ _ _ (adjust v p (.self _)) k
  have t := Size.sameOf ((Size.atName (valid u)).mpr l) (valid w)
  exact ⟨(wholeLe _ _).mpr t.le,(wholeLe _ _).mpr t.symm.le⟩

theorem initial (e : Numbering s f) (u : Number x) (v : Entry f i x) :
    Fixed f (point i) (whole (value x)) := by
  refine ⟨(ready f).1 i x u v,fun b h => ?_⟩
  refine (minimal (restrict f (point i) (whole (value x))) ⟨?_,?_⟩ h).2 (.self _)
  · exact fun j y w k => ⟨(ready f).1 j y w k,fun p => entryEqual e u v w k p.parts.2⟩
  exact fun _ _ _ _ l m => ⟨(ready f).2 _ _ _ _ l.1 m.1,
    fun p => (Eqv.separate _ _ p.parts.1.symm).elim⟩

end Positions
end

/-! The same refinement works for a bracket with known inputs. Internal induction
then gives a position for every formed description, including those whose depth is
not specified externally. -/
section
open Space (point bracket)
open Grammar Labels Fraction
namespace Positions

variable [Cases] {s i j x y z : Word} {f r : Sign} {a b c d : Fraction}

theorem fixedName (f : Sign) : Relation (Fixed f) := by
  intro C x a p m
  unfold Fixed
  apply (canPlace f p m).and
  apply MeasureTest.all
  intro D k b n
  exact (canPlace f (k.term p) n).imp ((m.shift k).eq n)

theorem Fixed.joint (l : Fixed f x a) (r : Fixed f y b) :
    Fixed f (bracket x y) (mid a b) := by
  refine ⟨(ready f).2 _ _ _ _ l.1 r.1,fun c h => ?_⟩
  refine (minimal (restrict f (bracket x y) (mid a b)) ⟨?_,?_⟩ h).2 (.self _)
  · exact fun i n u v => ⟨(ready f).1 i n u v,fun p => (Eqv.separate _ _ p.parts.1).elim⟩
  exact fun _ _ _ _ u v => ⟨(ready f).2 _ _ _ _ u.1 v.1,fun p =>
    (l.2 _ (u.1.move p.parts.2.parts.1.symm)).midpoint
      (r.2 _ (v.1.move p.parts.2.parts.2.symm))⟩

theorem locate (e : Numbering s f) (h : Listed s i) : ∃ a, Fixed f (point i) a :=
  let ⟨_,u,v⟩ := e.1 _ h
  ⟨_,initial e u v⟩

theorem position (e : Numbering s f) (h : Form s x) : ∃ a, Fixed f x a := by
  apply onForm (r := fun t y => Eqv s t → ∃ a, Fixed f y a) ?_ ?_ ?_ h (.self _)
  · intro C t z p q
    apply ((Named.given s).eq p).imp
    apply MeasureTest.some
    exact fun ⦃_⦄ k _ n => fixedName f (k.term q) n
  · exact fun _ _ g l => locate e ((listName.shift l (.self _)).mpr g)
  intro _ _ _ _ _ u v g
  obtain ⟨_,l⟩ := u g
  obtain ⟨_,r⟩ := v g
  exact ⟨_,l.joint r⟩

end Positions
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
