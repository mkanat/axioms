import ReasonProblem.Diagrams.WriteTables

/-! Two compatible local tables can be combined. At an overlap they can
disagree on the letters chosen while naming equivalent values. -/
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

variable {d r e t m v : Sign} {a b : H} {x y : Word}

def Retains (A : Atlas B W) (d r m v : Sign) :=
  ∀ x, Has d x → Has m x ∧ ∀ a, A.AtRow r x a → A.AtRow v x a

theorem Good.copyValue (l : A.Good d r) (k : A.Retains d r m v) (h : Has d x) :
    RowTest A.valid v x := by
  obtain ⟨a,g⟩ := l.atValue h
  exact row_iff.mpr ⟨a,(k x h).2 a g⟩

theorem Good.copyStep (l : A.Good d r) (k : A.Retains d r m v) (h : Has d (.pair x y)) :
    Has m x ∧ Has m y ∧ A.Link v x y := by
  obtain ⟨p,q⟩ := l.subterms h
  obtain ⟨a,f⟩ := l.atValue p
  obtain ⟨b,g⟩ := l.atValue q
  exact ⟨(k x p).1,(k y q).1,(link_iff ((k _ p).2 _ f) ((k _ q).2 _ g)).mpr
    ((k _ h).2 _ (l.nextRow h f g))⟩

theorem Good.combine (l : A.Good d r) (k : A.Good e t)
    (u : A.Retains d r m v) (w : A.Retains e t m v)
    (domain : ∀ x, Has m x → Has d x ∨ Has e x) : A.Good m v :=
  ⟨fun x h => (domain x h).elim (l.copyValue u) (k.copyValue w),
    fun h => (domain _ h).elim (fun g => (u _ g).2 _ (l.begin g))
      (fun g => (w _ g).2 _ (k.begin g)),
    fun _ _ h => (domain _ h).elim (l.copyStep u) (k.copyStep w)⟩

variable (em : Space.ClassicalCases) (g : A.Visible)
include em g

theorem unite (l : A.Good d r) (k : A.Good e t) :
    ∃ m v, A.Good m v ∧ A.Retains d r m v ∧ A.Retains e t m v := by
  obtain ⟨m,h⟩ := unionDomain em d e
  obtain ⟨v,p,q⟩ := switch em d r t
  have u : A.Retains d r m v :=
    fun x a => ⟨(h x).mpr (.inl a),fun _ c => c.moves (p x a).symm⟩
  have w : A.Retains e t m v := by
    intro x a
    refine ⟨(h x).mpr (.inr a),fun _ c => ?_⟩
    rcases em (Has d x) with j|j
    · exact (k.transfer em g l a j c).moves (p x j).symm
    exact c.moves (q x j).symm
  exact ⟨m,v,l.combine k u w (fun _ => (h _).mp),u,w⟩

end Atlas

end Henkin

end ReasonProblem.Diagrams.Reflection
