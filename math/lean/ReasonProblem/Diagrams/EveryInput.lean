import ReasonProblem.Diagrams.JoinReadings

/-! The model can read every one of its sign terms in the proposed alphabet.
The existence proof uses induction only for the formula that says a good table
covers the term. -/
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

variable {d r m v : Sign} {a b : H} {x y : Word}

theorem Good.adjoin (l : A.Good d r) (p : Has d x) (q : Has d y)
    (u : A.AtRow r x a) (w : A.AtRow r y b)
    (k : A.Retains d r m v) (h : ∀ z, Has m z → Has d z ∨ Eqv z (.pair x y))
    (f : A.AtRow v (.pair x y) (B.join a b)) : A.Good m v := by
  refine ⟨fun z t => ?_,fun t => ?_,fun s j t => ?_⟩
  · rcases h _ t with old|e
    · exact l.copyValue k old
    exact row_iff.mpr ⟨_,f.respects e.symm⟩
  · rcases h _ t with old|e
    · exact (k _ old).2 _ (l.begin old)
    exact (Eqv.separate _ _ e.symm).elim
  rcases h _ t with old|e
  · exact l.copyStep k old
  have i := e.parts.1.symm
  have j := e.parts.2.symm
  exact ⟨(i.respects m).mp (k _ p).1,(j.respects m).mp (k _ q).1,
    (link_iff (((k _ p).2 _ u).respects i) (((k _ q).2 _ w).respects j)).mpr
      (f.respects e.symm)⟩

variable (em : Space.ClassicalCases)
include em

theorem start (A : Atlas B W) : A.Rel alphabet.blank B.blank := by
  obtain ⟨i,u⟩ := A.onto B.blank
  obtain ⟨d,k⟩ := singleton em alphabet.blank
  obtain ⟨r,t⟩ := constantRows em i
  have p (x) : A.AtRow r x B.blank := ⟨i,t x,u⟩
  exact ⟨d,r,⟨fun _ _ => row_iff.mpr ⟨_,p _⟩,fun _ => p _,
    fun _ _ g => (Eqv.separate _ _ ((k _).mp g)).elim⟩,(k _).mpr (.self _),p _⟩

theorem Good.attach (l : A.Good d r) (p : Has d x) (q : Has d y)
    (u : A.AtRow r x a) (w : A.AtRow r y b) : A.Rel (.pair x y) (B.join a b) := by
  rcases em (Has d (.pair x y)) with e|e
  · exact ⟨_,_,l,e,l.nextRow e u w⟩
  obtain ⟨i,t⟩ := A.onto (B.join a b)
  obtain ⟨m,v,h,j,s⟩ := insert em d r i _ e
  have k : A.Retains d r m v :=
    fun z o => ⟨(h _).mpr (.inl o),fun _ f => f.moves (s z o)⟩
  have f : A.AtRow v (.pair x y) (B.join a b) := ⟨i,j,t⟩
  exact ⟨m,v,l.adjoin p q u w k (fun _ => (h _).mp) f,(h _).mpr (.inr (.self _)),f⟩

variable (g : A.Visible)
include g

theorem Rel.join (u : A.Rel x a) (w : A.Rel y b) : A.Rel (.pair x y) (B.join a b) := by
  obtain ⟨_,_,l,p,f⟩ := u
  obtain ⟨_,_,k,q,t⟩ := w
  obtain ⟨_,_,c,r,s⟩ := unite em g l k
  exact c.attach em (r _ p).1 (s _ q).1 ((r _ p).2 _ f) ((s _ q).2 _ t)

omit em g in
theorem covered_iff : A.Covered x ↔ ∃ a, A.Rel x a := by
  refine ⟨?_,fun ⟨_,d,r,l,p,_⟩ => ⟨d,r,l,p⟩⟩
  rintro ⟨d,r,l,p⟩
  obtain ⟨a,t⟩ := l.atValue p
  exact ⟨a,d,r,l,p,t⟩

theorem total : ∀ x, ∃ a, A.Rel x a := by
  have t : ∀ x, A.Covered x := by
    apply (coveredDef em g).induction em
    · exact covered_iff.mpr ⟨_,start em A⟩
    intro x y p q
    obtain ⟨a,u⟩ := covered_iff.mp p
    obtain ⟨b,v⟩ := covered_iff.mp q
    exact covered_iff.mpr ⟨_,u.join em g v⟩
  exact fun x => covered_iff.mp (t x)

def copy : Copy alphabet B := ⟨A.Rel,total em g,start em A,fun u v => u.join em g v⟩

end Atlas

end Henkin

end ReasonProblem.Diagrams.Reflection
