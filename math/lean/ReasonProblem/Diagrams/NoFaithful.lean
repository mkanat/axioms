import ReasonProblem.Diagrams.CodingTests

/-! One instance of Separation contradicts a faithful presentation. The
representation of each set by some predicate is sufficient, even when a set has
many codes. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {D O I V : Type} {E M : D → D → Prop} {F : Frame E M O I}

namespace Presentation
variable (A : Presentation F V)

def represents (s x : D) := ∃ u, F.reads u s ∧ A.names u x

theorem covers (y : D) : ∃ s, M s F.p ∧ A.represents s y := by
  obtain ⟨u,h⟩ := A.onto y
  obtain ⟨s,p⟩ := F.full u
  exact ⟨s,p.1,u,p,h⟩

theorem detects {b : D} (a : A.represents b F.p) (s x : D) (h : M x F.p) :
    ask E M (place F.env b) A.real s x ↔ A.represents s x := by
  obtain ⟨v,k,t⟩ := a
  constructor
  · rintro ⟨m,r,d⟩
    obtain ⟨u,p⟩ := F.extract s m
    obtain ⟨y,g,n⟩ := (A.lookup_iff b s x third p k t).mp r
    have e := (A.compare_iff b s x p g n).mp d
    refine ⟨u,p,A.congruent _ _ _ g fun z => ?_⟩
    exact ⟨fun j => (e _ (F.subsets y n z j)).mp j,
      fun j => (e _ (F.subsets x h z j)).mpr j⟩
  rintro ⟨u,p,g⟩
  exact ⟨p.1,(A.lookup_iff b s x third p k t).mpr ⟨x,g,h⟩,
    (A.compare_iff b s x p g h).mpr (fun _ _ => Iff.rfl)⟩

theorem reads (b s c x y : D) (p : A.represents s x) (q : A.represents c y) :
    ask E M (place F.env b) (A.lookup second) s c ↔ M x y := by
  obtain ⟨u,k,h⟩ := p
  obtain ⟨v,t,e⟩ := q
  apply (A.lookup_iff b s c second k t e).trans
  exact ⟨fun ⟨z,r,m⟩ => (A.agrees _ _ _ r h _).mp m,fun m => ⟨x,h,m⟩⟩

/-- The bad formula is in the language of equality and membership.
Its only extra parameter is the predicate coding the proposed power set. -/
def bad : Formula (Option (Option I)) := diagonal A.real (A.lookup second)

theorem omitted {b : D} (p : A.represents b F.p) :
    ¬∃ d, ∀ x, M x d ↔ M x F.p ∧ Holds E M A.bad (place (place F.env b) x) := by
  exact omission F.p A.represents (place F.env b) A.real (A.lookup second)
    A.covers (A.detects p) (A.reads b)

include A in
theorem no_separation : ¬Separates E M := by
  intro sep
  obtain ⟨b,_,p⟩ := A.covers F.p
  exact obstruction sep F.p A.represents (place F.env b) A.real (A.lookup second)
    A.covers (A.detects p) (A.reads b)

end Presentation

end ReasonProblem.Diagrams.Coding
