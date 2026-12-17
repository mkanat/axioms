import ReasonProblem.Diagrams.FiniteExceptions

/-! Any finite observation of a rule is consistent with a rule having either
answer at an unasked address. The alternative rules have finite instructions
too. The argument supplies both alternatives and a fresh address. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

namespace Rule

def never : Rule := ⟨false,tip⟩
def always : Rule := ⟨true,tip⟩
def just (x : Sign) : Rule := ⟨false,fork x tip⟩

theorem absent (x : Sign) : ¬never.Yes x := initially _
theorem present (x : Sign) : always.Yes x := initially _
theorem only {x y : Sign} : (just x).Yes y ↔ y = x := alone

def Matches (r t : Rule) (s : Sign) := ∀ x, Listed s x → (r.Yes x ↔ t.Yes x)

variable {r t w : Rule} {x s : Sign}

theorem Matches.flip (h : r.Matches t s) : t.Matches r s := fun x k => (h x k).symm
theorem Matches.link (h : r.Matches t s) (g : t.Matches w s) : r.Matches w s :=
  fun x k => (h x k).trans (g x k)

def changeAt (r : Rule) (x : Sign) := Rule.mk r.base (fork x r.changes)

theorem elsewhere (r : Rule) (h : ¬Listed s x) : r.Matches (r.changeAt x) s := by
  intro y k
  have l : y ≠ x := fun e => h (e ▸ k)
  have t : Listed r.changes y ↔ Listed (fork x r.changes) y :=
    ⟨.more _,fun m => (listed.mp m).resolve_left l⟩
  cases r with
  | mk b u =>
    cases b with
    | false => exact t
    | true => exact not_congr t

theorem twoAnswers (r : Rule) (s : Sign) :
    ∃ x, ¬Listed s x ∧ ∃ a b : Rule, r.Matches a s ∧ r.Matches b s ∧ a.Yes x ∧ ¬b.Yes x := by
  obtain ⟨l,k⟩ := outside s r.changes
  have m := r.elsewhere l
  have n := r.self
  have g : r.Matches r s := fun j _ => n j
  obtain ⟨b,u⟩ := r
  cases b with
  | false => exact ⟨_,l,_,_,m,g,.here _ _,k⟩
  | true => exact ⟨_,l,_,_,g,m,k,fun a => a (.here _ _)⟩

theorem missingYes (s : Sign) : never.Matches (just s) s ∧ ¬never.Same (just s) :=
  ⟨never.elsewhere (fresh s),fun h => absent _ ((h _).mpr (only.mpr rfl))⟩

theorem together (r t : Rule) : r.Same t ↔ ∀ s, r.Matches t s :=
  ⟨fun h _ x _ => h x,fun k x => k (fork x tip) _ (.here _ _)⟩

end Rule

end Patterns

end ReasonProblem.Diagrams.Reflection
