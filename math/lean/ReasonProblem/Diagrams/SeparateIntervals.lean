import ReasonProblem.Diagrams.ReflectedIntervals

/-! A direct comparison uses one subject and two pairs of endpoints. The near
endpoints may both be the subject. The far endpoints and subject provide three
different representatives. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

open Line CollectionRatioSyntax

structure Rail (s : Sign) where
  near : Label s
  far : Label s
  apart : near.val ≠ far.val

namespace Rail
variable {s : Sign} (R : Rail s)

def mark (p : Path) := Path.placeAt (point R.near.val) (point R.far.val) p

theorem form (p : Path) : Form s (R.mark p) :=
  Path.formed (.single R.near.property) (.single R.far.property) p

theorem usesNear (p : Path) : Uses (R.mark p) R.near.val :=
  Path.both _ _ (.inl (.one _))

theorem usesFar (p : Path) : Uses (R.mark p) R.far.val :=
  Path.both _ _ (.inr (.one _))

theorem built (p : Path) : Built s (R.mark p) := by
  induction p with
  | center => exact Axis.pairBuilt R.apart
  | left p k =>
    apply Axis.joinBuilt (.single (listed_iff.mpr R.near.property)) k
    exact fun e => R.apart (at_point.mp ((e.preserves _).mpr (R.usesFar p))).symm
  | right p k =>
    apply Axis.joinBuilt (.single (listed_iff.mpr R.far.property)) k
    exact fun e => R.apart (at_point.mp ((e.preserves _).mpr (R.usesNear p)))

theorem positionAt (f : Sign → Ratio) (p : Path) :
    atSign f (R.mark p) = position (f R.near.val) (f R.far.val) p :=
  location _ _ _ _

end Rail

structure Facing {s : Sign} (f : Sign → Ratio) (m : Sign) (L R : Rail s) : Prop where
  subject : Built s m
  representatives : ∃ i, Uses m i ∧ Different i L.far.val R.far.val
  placed : Placement s f
  near : f L.near.val +ᵣ f R.near.val ≃ᵣ atSign f m +ᵣ atSign f m
  far : f L.far.val +ᵣ f R.far.val ≃ᵣ atSign f m +ᵣ atSign f m
  start : atSign f m ≤ᵣ f R.near.val
  outward : f R.near.val <ᵣ f R.far.val

namespace Facing

variable {s : Sign} {f : Sign → Ratio} {m : Sign} {L R : Rail s}
  (h : Facing f m L R)

include h

theorem aligned (p : Path) :
    atSign f (L.mark p) +ᵣ atSign f (R.mark p) ≃ᵣ atSign f m +ᵣ atSign f m := by
  rw [L.positionAt,R.positionAt]
  exact mirrored h.near h.far p

theorem outwardRight (p : Path) : atSign f m <ᵣ atSign f (R.mark p) := by
  rw [R.positionAt]
  exact h.start.then_lt (interior h.outward p).1

theorem outwardLeft (p : Path) : atSign f (L.mark p) <ᵣ atSign f m :=
  Ratio.Lt.of_not_le fun k => (k.add_lt (h.outwardRight p)).not_le (h.aligned p).1

theorem ask (p q : Path) : Ask s m (L.mark p) (R.mark q) := by
  obtain ⟨i,u,d⟩ := h.representatives
  obtain ⟨v,g,_⟩ := h.subject.recovers
  have a : Form s m := g ▸ encodes v
  exact ⟨a,L.form p,R.form q,
    notSame f (fun t => (h.outwardLeft p).not_le t.1),
    notSame f (fun t => (h.outwardRight q).not_le t.2),
    notSame f (fun t => ((h.outwardLeft p).then_le (h.outwardRight q).le).not_le t.2),
    i,L.far.val,R.far.val,u,L.usesFar p,R.usesFar q,d⟩

theorem result (p q : Path) :
    answers (reading s f) m (L.mark p) (R.mark q) (Axis.compare p q) := by
  have g : Ordered (atSign f (R.mark p)) (atSign f (R.mark q)) (Axis.compare p q) := by
    rw [R.positionAt,R.positionAt]
    exact pathOrder h.outward p q
  cases e : Axis.compare p q with
  | left =>
    rw [e] at g
    have u := displays (h.aligned p) (h.outwardRight p) (h.outwardRight q) g
    exact (Line.strict f).mpr ⟨h.ask p q,u⟩
  | right =>
    rw [e] at g
    have u := displays (h.aligned p) (h.outwardRight p) (h.outwardRight q) g
    exact (Line.strict f).mpr ⟨(h.ask p q).reverse,u⟩
  | tie =>
    rw [e] at g
    have u := displays (h.aligned p) (h.outwardRight p) (h.outwardRight q) g
    exact ⟨⟨h.ask p q,u.1⟩,⟨(h.ask p q).reverse,u.2⟩⟩

theorem equal (p q : Path) :
    answers (reading s f) m (L.mark p) (R.mark q) .tie ↔ p = q := by
  have k := h.result p q
  refine ⟨fun t => Axis.equalPaths p q (Axis.singleAnswer k t),?_⟩
  rintro rfl
  rw [Axis.equalTie] at k
  exact k

theorem allTests :
    ∃ r, Lawful s r ∧ ∀ p q, Built s (L.mark p) ∧ Built s (R.mark q) ∧
      Ask s m (L.mark p) (R.mark q) ∧
      answers r m (L.mark p) (R.mark q) (Axis.compare p q) ∧
      (answers r m (L.mark p) (R.mark q) .tie ↔ p = q) :=
  ⟨_,lawful h.placed,fun p q => ⟨L.built p,R.built q,h.ask p q,h.result p q,h.equal p q⟩⟩

end Facing

end Interval

end ReasonProblem.Diagrams.Reflection
