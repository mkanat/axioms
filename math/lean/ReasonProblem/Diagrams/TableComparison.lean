import ReasonProblem.Diagrams.VisibleTables

/-! Compare two partial readings on any common input by induction in the term
model. The induction formula compares their rows by the existence of names for
a common value. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

namespace Atlas
variable {H : Type} {B : Alphabet H} {W : H → Prop} {A : Atlas B W}

variable {d r e t : Sign} {x y : Word} {a b : H}

theorem agree_iff (u : A.AtRow r x a) (v : A.AtRow t x b) : A.AgreesAt r t x ↔ A.eq a b := by
  constructor
  · rintro ⟨i,j,g,k,h⟩
    exact (same (u.read g) (v.read k)).mp h
  intro h
  obtain ⟨i,g,p⟩ := u
  obtain ⟨j,k,q⟩ := v
  exact ⟨i,j,g,k,(same p q).mpr h⟩

def Compare (A : Atlas B W) (d r e t : Sign) (x : Word) :=
  Has d x → Has e x → A.AgreesAt r t x

theorem compareDef (em : Space.ClassicalCases) (g : A.Visible) (d r e t : Sign) :
    FormulaOn (A.Compare d r e t) := by
  have u := Named.latest plain
  exact ((Letter.given d).read u).imp (((Letter.given e).read u).imp
    (agreeDef em g (.given r) (.given t) u))

theorem Good.stepMatch (l : A.Good d r) (k : A.Good e t)
    (h : A.Compare d r e t x) (j : A.Compare d r e t y) :
    A.Compare d r e t (.pair x y) := by
  intro m n
  obtain ⟨p,q⟩ := l.subterms m
  obtain ⟨u,v⟩ := k.subterms n
  obtain ⟨a,s⟩ := l.atValue p
  obtain ⟨b,g⟩ := l.atValue q
  obtain ⟨c,f⟩ := k.atValue u
  obtain ⟨z,w⟩ := k.atValue v
  exact (agree_iff (l.nextRow m s g) (k.nextRow n f w)).mpr
    (A.join ((agree_iff s f).mp (h p u)) ((agree_iff g w).mp (j q v)))

theorem Good.compare (em : Space.ClassicalCases) (g : A.Visible)
    (l : A.Good d r) (k : A.Good e t) : ∀ x, A.Compare d r e t x :=
  (compareDef em g d r e t).induction em
    (fun m n => (agree_iff (l.begin m) (k.begin n)).mpr (A.refl _))
    (fun _ _ => l.stepMatch k)

theorem Good.transfer (em : Space.ClassicalCases) (g : A.Visible)
    (l : A.Good d r) (k : A.Good e t) (m : Has d x) (n : Has e x)
    (p : A.AtRow r x a) : A.AtRow t x a := by
  obtain ⟨b,u⟩ := k.atValue n
  exact u.change (A.symm ((agree_iff p u).mp (l.compare em g k _ m n)))

theorem Rel.unique (em : Space.ClassicalCases) (g : A.Visible)
    (u : A.Rel x a) (v : A.Rel x b) : A.eq a b := by
  obtain ⟨_,_,l,m,p⟩ := u
  obtain ⟨_,_,k,n,q⟩ := v
  exact (l.transfer em g k m n p).only q

end Atlas

end Henkin

end ReasonProblem.Diagrams.Reflection
