import ReasonProblem.Diagrams.RecordFormula
import ReasonSpace.Foundations.Regrouping

/-! Compare the deep grammatical marks with the two inductive judgments of the
space formalization. Only the constructors of Regroup and Legal are used. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

open ReasonSpace.Paper
abbrev Label (s : Sign) := {i : Sign // Listed s i}
abbrev Description (s : Sign) := ReasonSpace.Term (Label s)

variable {s x y : Sign}
def encode : Description s → Sign
  | .point i => point i.val
  | .joint a b => bracket (encode a) (encode b)

theorem encodes (a : Description s) : Form s (encode a) := by
  induction a with
  | point i => exact .single i.property
  | joint _ _ h k => exact .joint h k

theorem Form.recovers (h : Form s x) : ∃ u : Description s, encode u = x := by
  induction h with
  | single k => exact ⟨.point ⟨_,k⟩,rfl⟩
  | joint _ _ l r =>
    obtain ⟨a,rfl⟩ := l
    obtain ⟨b,rfl⟩ := r
    exact ⟨.joint a b,rfl⟩

theorem unique {u v : Description s} (h : encode u = encode v) : u = v := by
  induction u generalizing v with
  | point i =>
    cases v with
    | point j => exact congrArg ReasonSpace.Term.point (Subtype.ext (particle h))
    | joint _ _ => exact (different _ _ _ h).elim
  | joint _ _ l r =>
    cases v with
    | point _ => exact (different _ _ _ h.symm).elim
    | joint _ _ => exact congrArg₂ ReasonSpace.Term.joint (l (composite h).1) (r (composite h).2)

theorem fromPaper {u v : Description s} (h : Regroup u v) : Same s (encode u) (encode v) := by
  induction h with
  | refl => exact .self (encodes _)
  | symm _ k => exact .rev k
  | trans _ _ l r => exact .chain l r
  | inside _ _ l r => exact .joint l r
  | keep => exact .repeatAt (encodes _)
  | swap => exact .swap (encodes _) (encodes _)
  | exchange => exact .exchange (encodes _) (encodes _) (encodes _) (encodes _)

theorem Same.recovers (h : Same s x y) :
    ∃ u v : Description s, encode u = x ∧ encode v = y ∧ Regroup u v := by
  induction h with
  | self g =>
    obtain ⟨u,rfl⟩ := g.recovers
    exact ⟨u,u,rfl,rfl,.refl _⟩
  | rev _ t =>
    obtain ⟨u,v,rfl,rfl,k⟩ := t
    exact ⟨v,u,rfl,rfl,.symm k⟩
  | chain _ _ l r =>
    obtain ⟨u,v,rfl,rfl,a⟩ := l
    obtain ⟨w,z,e,rfl,b⟩ := r
    cases unique e
    exact ⟨u,z,rfl,rfl,.trans a b⟩
  | joint _ _ l r =>
    obtain ⟨u,v,rfl,rfl,a⟩ := l
    obtain ⟨w,z,rfl,rfl,b⟩ := r
    exact ⟨.joint u w,.joint v z,rfl,rfl,.inside a b⟩
  | swap a b =>
    obtain ⟨u,rfl⟩ := a.recovers
    obtain ⟨v,rfl⟩ := b.recovers
    exact ⟨.joint u v,.joint v u,rfl,rfl,.swap _ _⟩
  | exchange a b c d =>
    obtain ⟨u,rfl⟩ := a.recovers
    obtain ⟨v,rfl⟩ := b.recovers
    obtain ⟨w,rfl⟩ := c.recovers
    obtain ⟨z,rfl⟩ := d.recovers
    exact ⟨.joint (.joint u v) (.joint w z),.joint (.joint u w) (.joint v z),
      rfl,rfl,.exchange _ _ _ _⟩
  | repeatAt a =>
    obtain ⟨u,rfl⟩ := a.recovers
    exact ⟨.joint u u,u,rfl,rfl,.keep _⟩

theorem paper_identity (u v : Description s) :
    Written grammar (same s (encode u) (encode v)) ↔ Regroup u v := by
  apply same_iff.trans
  refine ⟨fun g => ?_,fromPaper⟩
  obtain ⟨a,b,h,k,e⟩ := g.recovers
  cases unique h
  cases unique k
  exact e

inductive Built (s : Sign) : Sign → Prop where
  | single {i} : Written grammar (listed s i) → Built s (point i)
  | group {x y : Sign} : Built s x → Built s y →
      (Written grammar (same s x y) → False) → Built s (bracket x y)

theorem Built.recovers (h : Built s x) :
    ∃ t : Description s, encode t = x ∧ Legal t := by
  induction h with
  | single k => exact ⟨.point ⟨_,listed_iff.mp k⟩,rfl,.single _⟩
  | group _ _ n l r =>
    obtain ⟨u,rfl,a⟩ := l
    obtain ⟨v,rfl,b⟩ := r
    exact ⟨.joint u v,rfl,.group a b (fun h => n ((paper_identity _ _).mpr h))⟩

theorem paper_legal (t : Description s) : Built s (encode t) ↔ Legal t := by
  constructor
  · intro k
    obtain ⟨u,e,h⟩ := k.recovers
    exact unique e ▸ h
  intro h
  induction h with
  | single i => exact .single (listed_iff.mpr i.property)
  | group _ _ n l r => exact .group l r fun g => n ((paper_identity _ _).mp g)

theorem every_description (em : ClassicalCases) (h : Form s x) :
    ∃ y, Built s y ∧ Same s x y := by
  induction h with
  | single k => exact ⟨_,.single (listed_iff.mpr k),.self (.single k)⟩
  | joint _ _ l r =>
    obtain ⟨u,a,f⟩ := l
    obtain ⟨v,b,g⟩ := r
    rcases em (Same s u v) with e|e
    · exact ⟨u,a,.chain (.joint f g) (same_reference e)⟩
    exact ⟨_,.group a b (fun w => e (same_iff.mp w)),.joint f g⟩

end Space

end ReasonProblem.Diagrams.Reflection
