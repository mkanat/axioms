import ReasonProblem.Diagrams.Failures
import ReasonProblem.Diagrams.Height

/-! Any specified finite iterate exists. Containing those iterates all together
would require a description of unbounded height. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {a b x y g : Value} {i : Count}

theorem Sub.height (h : Sub a b) (q : Below i b) : Below i a := by
  refine Attach.every (fun i => ∀ a b, Sub a b → Below i b → Below i a) ?_ ?_ i a b h q
  · exact fun _ _ k t p => t (k.new p)
  intro n ih a b k t
  have lower : Next (Below n) b := t
  constructor
  · intro u p
    rcases k.direct (.inr p) with e|⟨v,j,r,_⟩|⟨v,j,r⟩
    · exact plain_below e.1 n
    · exact ih _ _ r (lower.1 _ j)
    exact ih _ _ r (lower.2 _ j)
  intro u p
  obtain ⟨v,j,r⟩ := k.rule p
  exact ih _ _ r (lower.2 _ j)

theorem descends (q : Below (next i) b) (m : Inside x b) : Below i x := by
  have lower : Next (Below i) b := q
  rcases m with e|⟨v,j,r,_⟩|⟨v,j,r⟩
  · exact plain_below e.1 i
  · exact r.height (lower.1 _ j)
  exact r.height (lower.2 _ j)

theorem PowerSet.change (p : PowerSet x a) (e : Eqv x y) (k : Eqv a b) :
    PowerSet y b :=
  fun u => ((inside_congr (.refl _) k.symm).trans (p u)).trans
    ⟨fun t _ m => e.1.push (t _ m),fun t _ m => e.2.push (t _ m)⟩

theorem PowerSet.same (em : Cases) (p : PowerSet x a) (q : PowerSet y b)
    (e : Eqv x y) : Eqv a b :=
  (ext em).mpr fun z => ((p.change e (.refl _) z)).trans (q z).symm

def Layer := Attach.iterate (PowerSet (old omega))
  (fun P y => ∃ x, P x ∧ PowerSet x y)

theorem layer_exists (em : Cases) : ∀ n, ∃ a, Layer n a := by
  apply Attach.every (fun n => ∃ a, Layer n a)
  · exact power_set em _
  rintro n ⟨x,p⟩
  obtain ⟨y,q⟩ := power_set em x
  exact ⟨y,x,p,q⟩

theorem layer_unique (em : Cases) (h : Layer i a) (k : Layer i b) : Eqv a b := by
  refine Attach.every (fun n => ∀ a b, Layer n a → Layer n b → Eqv a b) ?_ ?_ i a b h k
  · exact fun _ _ p q => PowerSet.same em p q (.refl _)
  rintro n ih a b ⟨x,p,t⟩ ⟨y,q,w⟩
  exact t.same em w (ih _ _ p q)

theorem layer_height (t : Layer i a) : ¬Below i a := by
  refine Attach.every (fun n => ∀ a, Layer n a → ¬Below n a) ?_ ?_ i a t
  · intro b p q
    apply no_bound b.body
    intro X h
    exact old_inside.mp ((from_body q).1.push (in_powers p h))
  rintro n ih a ⟨x,p,k⟩ h
  exact ih x p (descends h ((k _).mpr (fun _ => id)))

theorem no_layers (b : Value) : ¬∀ n, ∃ a, Layer n a ∧ Inside a b := by
  obtain ⟨n,h⟩ := height b
  intro all
  obtain ⟨a,t,p⟩ := all n
  exact layer_height t (descends (higher (Quantity.le_next _) h) p)

end ReasonProblem.Diagrams.Extended
