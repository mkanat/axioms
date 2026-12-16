import ReasonProblem.Finite.Choice

/-! A finite table, a method for all tables and an unrestricted
propositional specification have distinct uses. -/
namespace ReasonProblem.Selection
open Current Quantity CollectionOrderSyntax Script Instructions Written
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

theorem self (x : Count) : member x (pair x x) = true :=
  (paired _ _ _).mpr (.inl rfl)

def Compiled (P : Count → Prop) :=
  ∃ p, Nonempty (Asks .num p) ∧ ∀ x, p x = true ↔ P x

theorem uniform_separation (P : Count → Prop) :
    (∃ c : Code .num .num, ∀ a, Separates a P (eval c a)) ↔ Compiled P := by
  constructor
  · rintro ⟨c,h⟩
    let t := inspect (use .num) ((written c).after (two (use .num) (use .num)))
    exact ⟨_,⟨t⟩,fun x => (h _ _).trans ⟨And.right,fun p => ⟨self x,p⟩⟩⟩
  rintro ⟨p,⟨c⟩,h⟩
  let b := filter (p := fun _ => p) (use .num) (c.after (last .num .num))
  refine ⟨b.code,?_⟩
  intro a i
  erw [b.ok a]
  exact (restricted _ _ _).trans ⟨fun k => ⟨k.1,(h i).mp k.2⟩,
    fun k => ⟨k.1,(h i).mpr k.2⟩⟩

def Solves (R : Count → Count → Prop) :=
  ∃ c : Code .num .num, ∀ x, R x (eval c x)

def Selects (a : Count) (R : Count → Count → Prop) (g : Count) :=
  (∀ u, member u g = true → ∃ x y, member x a = true ∧ R x y ∧ u = key x y) ∧
    ∀ x, member x a = true → ∃! y, relates g x y = true

theorem uniform_choice (R : Count → Count → Prop) :
    (∃ c : Code .num .num, ∀ a, Selects a R (eval c a)) ↔ Solves R := by
  constructor
  · rintro ⟨c,h⟩
    let t := fetch ((written c).after (two (use .num) (use .num))) (use .num)
    refine ⟨t.code,?_⟩
    intro x
    erw [t.ok x]
    obtain ⟨k,q⟩ := h (pair x x)
    obtain ⟨i,j,_,ok,e⟩ := k _ (read_yes (q x (self x)).exists)
    obtain ⟨rfl,rfl⟩ := key_unique _ _ _ _ e
    exact ok
  rintro ⟨c,h⟩
  let g := tabulate (f := fun _ => eval c) (use .num)
    ((written c).after (last .num .num))
  refine ⟨g.code,?_⟩
  intro a
  erw [g.ok a]
  constructor
  · intro u m
    obtain ⟨x,hx,e⟩ := (in_graph _ _ _).mp m
    exact ⟨x,_,hx,h x,e⟩
  exact fun x k => ⟨_,(lookup _ _ _ _).mpr ⟨k,rfl⟩,fun _ t => ((lookup _ _ _ _).mp t).2⟩

variable {t : Kind} {p : Unary t} {q : Binary t}

def meaning (p : Unary t) (x : Count) := Claim.trueAt noRoles (bind absent x) p
def holds (q : Binary t) (x y : Count) := Claim.trueAt noRoles (bind (bind absent x) y) q

def checkProof (d : TheoremOf (.all (.either p (Claim.deny p)))) :=
  eq (written (decideFor d)) (value .num (next zero))

theorem check_ok (d : TheoremOf (.all (.either p (Claim.deny p)))) (x : Count) :
    agrees (eval (decideFor d) x) (next zero) = true ↔ meaning p x := by
  apply (agrees_iff _ _).trans
  rcases decides d x with h|h
  · exact ⟨fun _ => h.2,fun _ => h.1⟩
  exact ⟨fun e => (Arithmetic.no_zero _ (e.symm.trans h.1)).elim,fun e => (h.2 e).elim⟩

def byDecision (d : TheoremOf (.all (.either p (Claim.deny p)))) :=
  filter (p := fun _ i => agrees (eval (decideFor d) i) (next zero))
    (use .num) ((checkProof d).after (last .num .num))

def byWitness (d : TheoremOf (.all (.witness q))) :=
  tabulate (f := fun _ => eval (solution d)) (use .num)
    ((written (solution d)).after (last .num .num))

theorem filtered (d : TheoremOf (.all (.either p (Claim.deny p)))) (a : Count) :
    Separates a (meaning p) (content (run (byDecision d).code (.num a)).1) := by
  rw [answer,(byDecision d).ok]
  exact fun i => (restricted _ _ _).trans ⟨fun h => ⟨h.1,(check_ok d i).mp h.2⟩,
    fun h => ⟨h.1,(check_ok d i).mpr h.2⟩⟩

theorem solved (d : TheoremOf (.all (.witness q))) (a : Count) :
    Selects a (holds q) (content (run (byWitness d).code (.num a)).1) := by
  rw [answer,(byWitness d).ok]
  constructor
  · intro u m
    obtain ⟨x,k,e⟩ := (in_graph _ _ _).mp m
    exact ⟨x,_,k,solves d x,e⟩
  exact fun x k => ⟨_,(lookup _ _ _ _).mpr ⟨k,rfl⟩,fun _ h => ((lookup _ _ _ _).mp h).2⟩

end ReasonProblem.Selection
