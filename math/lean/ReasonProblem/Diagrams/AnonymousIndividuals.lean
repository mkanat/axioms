import ReasonProblem.Diagrams.OtherThanTheObserver

/-! A membership test using only a distinguished Observer and equality cannot
distinguish two anonymous individuals while excluding membership loops of
lengths one and two. The argument uses only invariance under their
transposition. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Observer
open FiniteProof SetLanguage

variable {D : Type} {R : D → D → Prop} {a b : D}

def NoShortLoop (R : D → D → Prop) := ∀ x y, R x y → ¬R y x

theorem twoNames (f : D → D) (swap : f a = b) (back : f b = a)
    (rest : ∀ x, x = a ∨ x = b ∨ f x = x)
    (inv : ∀ x y, R (f x) (f y) ↔ R x y) (free : NoShortLoop R) :
    ∀ x, R x a ↔ R x b := by
  have t := inv a b
  rw [swap,back] at t
  have u : ¬R a b := fun k => free a b k (t.mpr k)
  have v : ¬R b a := fun k => u (t.mp k)
  intro x
  rcases rest x with rfl|rfl|k
  · exact ⟨fun h => (free _ _ h h).elim,fun h => (u h).elim⟩
  · exact ⟨fun h => (v h).elim,fun h => (free _ _ h h).elim⟩
  have m := inv x a
  rw [k,swap] at m
  exact m.symm

open Space Henkin

abbrev Stage (s : Sign) := Option (Label s)
def observer (s : Sign) : Stage s := none
def individual {s : Sign} (a : Label s) : Stage s := some a

variable {s : Sign} {i j : Label s}

def created : Stage s → Prop
  | none => False
  | some _ => True

theorem different (i : Label s) : individual i ≠ observer s :=
  fun h => (congrArg created h).mp True.intro

def exchangeAt (i j a : Label s) : Stage s :=
    match equalSigns a.val i.val with
    | .isTrue _ => some j
    | .isFalse _ =>
      match equalSigns a.val j.val with
      | .isTrue _ => some i
      | .isFalse _ => some a

def exchange (i j : Label s) : Stage s → Stage s
  | none => none
  | some a => exchangeAt i j a

theorem swaps (i j : Label s) : exchange i j (individual i) = individual j := by
  change exchangeAt i j i = some j
  unfold exchangeAt
  cases equalSigns i.val i.val with
  | isTrue => rfl
  | isFalse k => exact (k rfl).elim

theorem swapsBack (h : i.val ≠ j.val) : exchange i j (individual j) = individual i := by
  change exchangeAt i j j = some i
  unfold exchangeAt
  cases equalSigns j.val i.val with
  | isTrue e => exact (h e.symm).elim
  | isFalse =>
    cases equalSigns j.val j.val with
    | isTrue => rfl
    | isFalse k => exact (k rfl).elim

theorem unaffected (i j : Label s) :
    ∀ x : Stage s, x = individual i ∨ x = individual j ∨ exchange i j x = x := by
  rintro (_|a)
  · exact .inr (.inr rfl)
  change _ ∨ _ ∨ exchangeAt i j a = some a
  unfold exchangeAt
  cases equalSigns a.val i.val with
  | isTrue e => exact .inl (congrArg some (Subtype.ext e))
  | isFalse =>
    cases equalSigns a.val j.val with
    | isTrue e => exact .inr (.inl (congrArg some (Subtype.ext e)))
    | isFalse => exact .inr (.inr rfl)

theorem cannotTell {r : Stage s → Stage s → Prop} (h : i.val ≠ j.val)
    (inv : ∀ x y, r (exchange i j x) (exchange i j y) ↔ r x y)
    (free : NoShortLoop r) : ¬Ext r := by
  intro e
  have g := e _ _ (twoNames _ (swaps i j) (swapsBack h) (unaffected i j) inv free)
  exact h (congrArg Subtype.val (Option.some.inj g))

theorem emptyStage (x : Stage .tip) : x = observer .tip := by
  cases x with
  | none => rfl
  | some i => exact (initially _ i.property).elim

end Observer

end ReasonProblem.Diagrams.Reflection
