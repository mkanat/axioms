import ReasonProblem.Diagrams.WrittenOverlap

/-! Extend a written comparison by one arbitrary unary test. Tag all earlier
names with a bracket and reserve the blank for the added test. The extension by
the diagonal pattern is strict for every book and every valuation of the
parameters. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

namespace Comparison

variable {V : Type} (b : Book) (ρ : Env V)

def older (c : Sign) := fork tip c

def insert (q : Binary V) (p : Unary V) : Binary V :=
  .alt (.both (.eq (up head) blank) (sub (under shift) p))
    (.ex (.both (.eq (up (up head)) (.pair blank head))
      (sub (place (place (fun i => up (up (shift i))) head) (up head)) q)))

theorem inserted (q : Binary V) (p : Unary V) (c x : Sign) :
    run b ρ (insert q p) c x ↔
      (c = tip ∧ test b ρ p x) ∨ ∃ i, c = older i ∧ run b ρ q i x := by
  refine or_congr (and_congr Iff.rfl ?_) (exists_congr fun i => and_congr Iff.rfl ?_)
  · apply eval_sub
    rintro (_|i) <;> rfl
  apply eval_sub
  rintro (_|_|i) <;> rfl

theorem here (q : Binary V) (p : Unary V) (x : Sign) :
    run b ρ (insert q p) tip x ↔ test b ρ p x := by
  apply (inserted b ρ q p tip x).trans
  refine ⟨?_,fun k => .inl ⟨rfl,k⟩⟩
  rintro (⟨_,g⟩|⟨i,e,_⟩)
  · exact g
  exact (Raw.apart _ _ e).elim

theorem preserved (q : Binary V) (p : Unary V) (c x : Sign) :
    run b ρ (insert q p) (older c) x ↔ run b ρ q c x := by
  apply (inserted b ρ q p (older c) x).trans
  refine ⟨?_,fun k => .inr ⟨c,rfl,k⟩⟩
  rintro (⟨e,_⟩|⟨i,e,g⟩)
  · exact (Raw.apart _ _ e.symm).elim
  cases (Raw.parts e).2
  exact g

def stronger (q : Binary V) := insert q (opposite q)

def Includes (q r : Binary V) :=
  ∀ c, ∃ i, ∀ x, run b ρ q c x ↔ run b ρ r i x

theorem strictlyMore (q : Binary V) :
    Includes b ρ q (stronger q) ∧ ¬Includes b ρ (stronger q) q := by
  refine ⟨fun c => ⟨older c,fun x => (preserved b ρ q _ _ x).symm⟩,?_⟩
  intro g
  obtain ⟨c,k⟩ := g tip
  exact atName b ρ q c ((k c).symm.trans (here b ρ q _ _))

end Comparison

end FiniteProof

end ReasonProblem.Diagrams.Reflection
