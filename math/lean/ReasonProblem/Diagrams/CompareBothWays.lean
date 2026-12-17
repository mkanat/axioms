import ReasonProblem.Diagrams.LawReading

/-! Checks on the guarded comparison conventions. Agreement works with either
strict premise. The two orientations supply both parts of Balance. Three
distinct individuals anywhere suffice for Separation of any distinct pair. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

variable {s p q x y z : Sign} {r : Row}

theorem Ask.reverse (h : Ask s p x y) : Ask s p y x := by
  obtain ⟨a,b,c,u,v,w,i,j,k,d,e,f,l,m,n⟩ := h
  exact ⟨a,c,b,v,u,fun t => w t.rev,i,k,j,d,f,e,m,l,n.symm⟩

theorem Ask.turn (h : Ask s p x y) : Ask s x y p := by
  obtain ⟨a,b,c,u,v,w,i,j,k,d,e,f,l,m,n⟩ := h
  exact ⟨b,c,a,w,fun t => u t.rev,fun t => v t.rev,j,k,i,e,f,d,n,l.symm,m.symm⟩

theorem Ask.transfer (h : Ask s p x y) {a b c}
    (m : Same s p a) (n : Same s x b) (o : Same s y c) : Ask s a b c := by
  obtain ⟨_,_,_,u,v,w,i,j,k,d,e,f,g⟩ := h
  exact ⟨m.formed.2,n.formed.2,o.formed.2,fun t => u (m.chain (t.chain n.rev)),
    fun t => v (m.chain (t.chain o.rev)),fun t => w (n.chain (t.chain o.rev)),
    i,j,k,(m.preserves _).mp d,(n.preserves _).mp e,(o.preserves _).mp f,g⟩

theorem Distinguish.reverse (h : Distinguish s r p q) : Distinguish s r q p :=
  let ⟨x,y,u,v,w⟩ := h
  ⟨x,y,v,u,fun k => w k.symm⟩

def Three (s : Sign) := ∃ a b c, Listed s a ∧ Listed s b ∧ Listed s c ∧ Different a b c

theorem Three.another (h : Three s) (i j : Sign) :
    ∃ k, Listed s k ∧ i ≠ k ∧ j ≠ k := by
  obtain ⟨a,b,c,u,v,w,ab,ac,bc⟩ := h
  rcases signs_generated.decide i a with rfl|ia
  · rcases signs_generated.decide j b with rfl|jb
    · exact ⟨c,w,ac,bc⟩
    exact ⟨b,v,ab,jb⟩
  rcases signs_generated.decide j a with rfl|ja
  · rcases signs_generated.decide i b with rfl|ib
    · exact ⟨c,w,bc,ac⟩
    exact ⟨b,v,ib,ab⟩
  exact ⟨a,u,ia,ja⟩

namespace Lawful
variable (l : Lawful s r)

include l

theorem onDomain (h : Weak r p x y) : Ask s p x y := l.1 _ _ _ h

theorem separates (h : Three s) {i j : Sign} (u : Listed s i) (v : Listed s j) (d : i ≠ j) :
    Distinguish s r (point i) (point j) := by
  obtain ⟨k,w,a,b⟩ := h.another i j
  exact l.2.2.2.2.2.1 _ _ _ u v w ⟨d,a,b⟩

theorem tie (h : Ask s (bracket x y) x y) :
    Weak r (bracket x y) x y ∧ Weak r (bracket x y) y x := by
  have b : Balanced s r := l.2.2.2.2.2.2.1
  have e : Same s (bracket x y) (bracket y x) := .swap h.2.1 h.2.2.1
  have u := Same.self h.2.1
  have v := Same.self h.2.2.1
  exact ⟨(b x y).1 h,(l.2.2.1 _ _ _ _ _ _ e v u).mpr
    ((b y x).1 (h.reverse.transfer e v u))⟩

theorem closer (h : Ask s x (bracket x y) y) (d : Distinguish s r x y) :
    Strict r x (bracket x y) y := by
  have k := (l.2.2.2.2.2.2.1 _ _).2 h d
  exact ⟨(l.2.1 _ _ _ h).resolve_right k,k⟩

theorem secondStrict (n : ¬Same s p q) (a : Weak r p x y) (b : Strict r q x y)
    (h : Ask s (bracket p q) x y) : Strict r (bracket p q) x y := by
  have u : Same s (bracket p q) (bracket q p) := .swap (l.onDomain a).1 (l.onDomain b.1).1
  have v := Same.self h.2.1
  have w := Same.self h.2.2.1
  have g := l.2.2.2.2.1 _ _ _ _ (fun k => n k.rev) b.1 a (h.transfer u v w)
  exact ⟨(l.2.2.1 _ _ _ _ _ _ u v w).mpr g.1,
    fun t => g.2 b.2 ((l.2.2.1 _ _ _ _ _ _ u w v).mp t)⟩

end Lawful

end Space

end ReasonProblem.Diagrams.Reflection
