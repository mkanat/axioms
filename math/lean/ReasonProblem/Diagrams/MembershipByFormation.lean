import ReasonProblem.Diagrams.MissingMembership

/-! A legal regrouping on two distinct individuals forms a cycle for any
membership test that includes the two immediate operands and respects the
identity of the resulting participant. This does not assume that the operands
are the only members. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Observer
open FiniteProof SetLanguage

open Space
variable {s : Sign} {a b : Label s}

def base (a b : Label s) := bracket (point a.val) (point b.val)
def left (a b : Label s) := bracket (point a.val) (base a b)
def right (a b : Label s) := bracket (point b.val) (base a b)

theorem regroups (a b : Label s) :
    Space.Same s (base a b) (bracket (left a b) (right a b)) := by
  have x : Form s (point a.val) := .single a.property
  have y : Form s (point b.val) := .single b.property
  have p : Form s (base a b) := .joint x y
  have k : Space.Same s (bracket (base a b) (bracket (base a b) (base a b))) (base a b) :=
    (Space.Same.joint (.self p) (.repeatAt p)).chain (.repeatAt p)
  exact k.rev.chain (.exchange x y p p)

theorem notLeft (h : a.val ≠ b.val) : ¬Space.Same s (base a b) (left a b) :=
  fun k => Arithmetic.no_zero _
    (Arithmetic.cancel ((armIdentity (a := a) (b := b) h (next zero) (next (next zero))).mp k)).symm

theorem differentSides (h : a.val ≠ b.val) : ¬Space.Same s (left a b) (right a b) := by
  intro e
  have k := e.formed.1
  exact notLeft h ((regroups a b).chain ((Space.Same.joint (.self k) e.rev).chain (.repeatAt k)))

theorem legal (h : a.val ≠ b.val) :
    Built s (base a b) ∧ Built s (left a b) ∧ Built s (right a b) ∧
      Built s (bracket (left a b) (right a b)) := by
  have p : Built s (base a b) := armBuilt (a := a) (b := b) h (next zero)
  have l : Built s (left a b) := armBuilt (a := a) (b := b) h (next (next zero))
  have r : Built s (right a b) := by
    apply Built.group (.single (listed_iff.mpr b.property)) p
    intro k
    exact h (at_point.mp (((same_iff.mp k).preserves _).mpr (.left _ (.one _))))
  exact ⟨p,l,r,.group l r fun k => differentSides h (same_iff.mp k)⟩

abbrev Participant (s : Sign) := {x : Sign // Built s x}

structure Constituents {s : Sign} (R : Participant s → Participant s → Prop) : Prop where
  includeLeft : ∀ (p x y : Participant s), Space.Same s p.val (bracket x.val y.val) →
    ¬Space.Same s x.val y.val → R x p
  includeRight : ∀ (p x y : Participant s), Space.Same s p.val (bracket x.val y.val) →
    ¬Space.Same s x.val y.val → R y p

theorem mutualMembers (h : a.val ≠ b.val) {R : Participant s → Participant s → Prop}
    (c : Constituents R) :
    ∃ x y, ¬Space.Same s x.val y.val ∧ R x y ∧ R y x := by
  obtain ⟨p,l,r,_⟩ := legal h
  let u : Participant s := ⟨_,p⟩
  let v : Participant s := ⟨_,l⟩
  let i : Participant s := ⟨point a.val,.single (listed_iff.mpr a.property)⟩
  have g : Form s (left a b) := encodes (useAt a b (next (next zero)))
  exact ⟨u,v,notLeft h,c.includeRight v i u (.self g) (otherArm a h.symm (next zero)),
    c.includeLeft u v ⟨_,r⟩ (regroups a b) (differentSides h)⟩

open Henkin

theorem cannotIncludeBoth (h : a.val ≠ b.val) (B : Candidate) (f : Participant s → B.D)
    (k : Constituents (fun x y => B.mem (f x) (f y))) (e : B.Sound)
    (p : B.Tests SetLanguage.pairing) (r : B.Tests SetLanguage.foundation) : False := by
  obtain ⟨x,y,_,l,u⟩ := mutualMembers h k
  obtain ⟨c,g⟩ := p (f x) (f y)
  have ref (t : B.D) : B.eq t t := (Candidate.extensional e _ _).mpr (fun _ => Iff.rfl)
  have m : B.mem (f x) c := (g _).2 (.inl (ref _))
  have n : B.mem (f y) c := (g _).2 (.inr (ref _))
  obtain ⟨i,t,d⟩ := r c ⟨_,m⟩
  rcases (g i).1 t with a|a
  · exact d _ ((e.1 _ _ a _).2.mpr u) n
  exact d _ ((e.1 _ _ a _).2.mpr l) m

def Interprets {s : Sign} (B : Candidate) (f : Participant s → B.D) :=
  (∀ x y, Space.Same s x.val y.val → B.eq (f x) (f y)) ∧
    ∀ (x y : Participant s) (d : ¬Space.Same s x.val y.val),
      let p : Participant s := ⟨_,.group x.property y.property fun k => d (same_iff.mp k)⟩
      B.mem (f x) (f p) ∧ B.mem (f y) (f p)

theorem directImpossible (h : a.val ≠ b.val) (B : Candidate) (f : Participant s → B.D)
    (k : Interprets B f) (e : B.Sound)
    (p : B.Tests SetLanguage.pairing) (r : B.Tests SetLanguage.foundation) : False := by
  apply cannotIncludeBoth h B f _ e p r
  have t (u x y : Participant s) (g : Space.Same s u.val (bracket x.val y.val))
      (d : ¬Space.Same s x.val y.val) : B.mem (f x) (f u) ∧ B.mem (f y) (f u) := by
    let v : Participant s := ⟨_,.group x.property y.property fun j => d (same_iff.mp j)⟩
    have z := e.1 _ _ (k.1 u v g)
    exact ⟨(z _).2.mpr (k.2 x y d).1,(z _).2.mpr (k.2 x y d).2⟩
  exact ⟨fun u x y g d => (t u x y g d).1,fun u x y g d => (t u x y g d).2⟩

end Observer

end ReasonProblem.Diagrams.Reflection
