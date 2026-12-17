import ReasonProblem.Diagrams.QuestionBound

/-! Infinitely many different questions need not allow independently specified
answers. Two families on a single triple illustrate the restrictions from
Balance and Agreement. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

open Quantity CollectionOrderSyntax
variable {s : Sign} {a b c : Label s} {r : Row}

def moving (a b : Label s) (n : Count) := arm a b (next n)

theorem moves (a b : Label s) (n : Count) : Uses (moving a b n) a.val :=
  .left _ (.one _)

theorem onLine (a b : Label s) (n : Count) {i : Sign} (h : Uses (arm a b n) i) :
    i = a.val ∨ i = b.val := by
  revert h
  apply Attach.every (fun k => Uses (arm a b k) i → i = a.val ∨ i = b.val) _ _ n
  · exact fun t => .inr (at_point.mp t)
  exact fun _ ih t => (at_bracket.mp t).elim (fun g => .inl (at_point.mp g)) ih

variable (d : Different a.val b.val c.val)

include d

theorem centerQuestion (n : Count) :
    Ask s (bracket (moving a b n) (point c.val)) (moving a b n) (point c.val) := by
  have m : Form s (moving a b n) := encodes _
  have w : Form s (point c.val) := .single c.property
  refine ⟨.joint m w,m,w,?_,?_,fun t => otherArm a d.2.2 _ t.rev,
    a.val,b.val,c.val,.left _ (moves _ _ _),armUses _ _ _,.one _,d⟩
  · intro t
    exact (onLine a b (next n) ((t.preserves _).mp (.right _ (.one _)))).elim
      d.2.1.symm d.2.2.symm
  intro t
  exact d.2.1 (at_point.mp ((t.preserves _).mp (.left _ (moves _ _ _))))

theorem fixedAnswers (n : Count) (l : Lawful s r) :
    answers r (bracket (moving a b n) (point c.val)) (moving a b n) (point c.val) .tie :=
  l.tie (centerQuestion d n)

theorem noNewStrict (k : Record) (l : Lawful s r) :
    let t := moving a b (recordCost k)
    Ask s (bracket t (point c.val)) t (point c.val) ∧ ¬Mentioned s t k ∧
    ¬Strict r (bracket t (point c.val)) t (point c.val) ∧
    ¬Strict r (bracket t (point c.val)) (point c.val) t :=
  ⟨centerQuestion d _,unread d.1 _ (before _),fun h => h.2 (fixedAnswers d _ l).2,
    fun h => h.2 (fixedAnswers d _ l).1⟩

theorem movingQuestion (n : Count) : Ask s (moving a b n) (point b.val) (point c.val) :=
  ⟨encodes _,.single b.property,.single c.property,
    fun e => d.1 (at_point.mp ((e.preserves _).mp (moves a b n))),
    fun e => otherArm a d.2.2 _ e.rev,fun e => d.2.2 e.individuals,
    a.val,b.val,c.val,moves _ _ _,.one _,.one _,d⟩

theorem initialQuestion : Ask s (point a.val) (point b.val) (point c.val) :=
  ⟨.single a.property,.single b.property,.single c.property,fun e => d.1 e.individuals,
    fun e => d.2.1 e.individuals,fun e => d.2.2 e.individuals,
    a.val,b.val,c.val,.one _,.one _,.one _,d⟩

omit d in
theorem persist {x y : Sign} (l : Lawful s r) (ab : a.val ≠ b.val)
    (q : ∀ n, Ask s (moving a b n) x y) (e : Weak r (point a.val) x y)
    {n m : Count} (h : n ≤ₙ m) (u : Strict r (moving a b n) x y) :
    Strict r (moving a b m) x y := by
  obtain ⟨k,rfl⟩ := h
  rw [Arithmetic.commute n k]
  apply Attach.every (fun t => Strict r (moving a b (plus t n)) x y) u _ k
  intro t v
  exact l.secondStrict (otherArm a ab.symm _) e v (q (next (plus t n)))

theorem noAlternation (l : Lawful s r) {i j k : Count} (ij : i ≤ₙ j) (jk : j ≤ₙ k)
    (u : Strict r (moving a b i) (point b.val) (point c.val))
    (v : Strict r (moving a b j) (point c.val) (point b.val)) :
    ¬Weak r (moving a b k) (point b.val) (point c.val) := by
  rcases l.2.1 _ _ _ (initialQuestion d) with e|e
  · exact (v.2 (persist l d.1 (movingQuestion d) e ij u).1).elim
  exact (persist l d.1 (fun n => (movingQuestion d n).reverse) e jk v).2

theorem notAllPatterns :
    ¬∀ f : Count → Response, ∃ r, Lawful s r ∧
      ∀ n, answers r (moving a b n) (point b.val) (point c.val) (f n) := by
  intro h
  let f : Count → Response := Attach.iterate .left fun t =>
    match t with
    | .left => .right
    | .right | .tie => .left
  obtain ⟨r,l,q⟩ := h f
  have u : Strict r (moving a b zero) (point b.val) (point c.val) := q zero
  have v : Strict r (moving a b (next zero)) (point c.val) (point b.val) := q (next zero)
  have w : Strict r (moving a b (next (next zero))) (point b.val) (point c.val) :=
    q (next (next zero))
  exact noAlternation d l (le_next _) (le_next _) u v w.1

end Space

end ReasonProblem.Diagrams.Reflection
