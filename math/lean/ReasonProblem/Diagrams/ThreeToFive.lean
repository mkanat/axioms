import ReasonProblem.Diagrams.SeparateIntervals

/-! Three layouts for direct comparison. With three points the intervals share
an endpoint. Four points give disjoint endpoint pairs, with their two near
endpoints forming the subject. A fifth individual can take over that role. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

open Line CollectionRatioSyntax Formation
variable {s : Sign}

namespace Axis
variable (F : Axis s)

def down : Rail s := ⟨F.c,F.a,F.distinct.2.1.symm⟩
def up : Rail s := ⟨F.c,F.b,F.distinct.2.2.symm⟩

theorem direct : Facing F.positions F.C F.down F.up := by
  have k := atStops F.distinct
  have a : F.positions F.a.val = Ratio.none := k.1
  have b : F.positions F.b.val = Ratio.one := k.2.1
  have c : F.positions F.c.val = middleMark := k.2.2
  refine ⟨.single (listed_iff.mpr F.c.property),⟨_,.one _,F.distinct.2.1.symm,
    F.distinct.2.2.symm,F.distinct.1⟩,(reserved _ _ _).1.placed s,Ratio.same _,?_,Ratio.refl _,?_⟩
  · change F.positions F.a.val +ᵣ F.positions F.b.val ≃ᵣ F.positions F.c.val +ᵣ F.positions F.c.val
    rw [a,b,c]
    exact (doubled _ _).flip
  change F.positions F.c.val <ᵣ F.positions F.b.val
  rw [c,b]
  exact midBelow

end Axis

structure Four (s : Sign) where
  a : Label s
  b : Label s
  u : Label s
  v : Label s
  third : Different a.val b.val u.val
  fourth : Different a.val b.val v.val
  split : u.val ≠ v.val

namespace Four
variable (F : Four s)

def down : Rail s := ⟨F.u,F.a,F.third.2.1.symm⟩
def up : Rail s := ⟨F.v,F.b,F.fourth.2.2.symm⟩
def middlePair := bracket (point F.u.val) (point F.v.val)

def positions (t : Sign) := five F.a.val F.b.val t F.u.val F.v.val

variable {F} {t : Sign}
theorem locations (d : Different F.a.val F.b.val t) :
    F.positions t F.a.val = Ratio.none ∧ F.positions t F.b.val = Ratio.one ∧
      F.positions t F.u.val = lowMark ∧ F.positions t F.v.val = highMark := by
  obtain ⟨a,b,_⟩ := atStops d
  unfold positions five
  rw [atOther _ _ F.fourth.2.1,atOther _ _ F.fourth.2.2,atOther _ _ F.split,
    atOther _ _ F.third.2.1,atOther _ _ F.third.2.2,atAssigned,atAssigned,a,b]
  exact ⟨rfl,rfl,rfl,rfl⟩

theorem facing (d : Different F.a.val F.b.val t) {m : Sign} (k : Built s m)
    (h : ∃ i, Uses m i ∧ Different i F.a.val F.b.val)
    (e : atSign (F.positions t) m ≃ᵣ middleMark) :
    Facing (F.positions t) m F.down F.up := by
  obtain ⟨a,b,u,v⟩ := F.locations d
  refine ⟨k,h,(fiveSupply _ _ _ _ _).placed s,?_,?_,?_,?_⟩
  · change F.positions t F.u.val +ᵣ F.positions t F.v.val ≃ᵣ _
    rw [u,v]
    exact (doubled _ _).flip.link
      ((evenStops.link e.flip).add (evenStops.link e.flip))
  · change F.positions t F.a.val +ᵣ F.positions t F.b.val ≃ᵣ _
    rw [a,b]
    exact (doubled _ _).flip.link (e.flip.add e.flip)
  · change _ ≤ᵣ F.positions t F.v.val
    rw [v]
    exact e.1.chain highAbove.le
  change F.positions t F.v.val <ᵣ F.positions t F.b.val
  rw [v,b]
  exact highBelow

variable (F)

theorem direct : Facing (F.positions F.u.val) F.middlePair F.down F.up := by
  have k := F.locations F.third
  apply F.facing F.third (Axis.pairBuilt F.split)
    ⟨_,.left _ (.one _),F.third.2.1.symm,F.third.2.2.symm,F.third.1⟩
  change mean (F.positions _ F.u.val) (F.positions _ F.v.val) ≃ᵣ _
  rw [k.2.2.1,k.2.2.2]
  exact evenStops

theorem withFifth (z : Label s) (d : Different F.a.val F.b.val z.val)
    (u : z.val ≠ F.u.val) (v : z.val ≠ F.v.val) :
    Facing (F.positions z.val) (point z.val) F.down F.up := by
  apply F.facing d (.single (listed_iff.mpr z.property))
    ⟨_,.one _,d.2.1.symm,d.2.2.symm,d.1⟩
  rw [Line.placed]
  unfold positions five
  rw [atOther _ _ v,atOther _ _ u,(atStops d).2.2]
  exact Ratio.same _

end Four

end Interval

end ReasonProblem.Diagrams.Reflection
