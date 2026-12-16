import ReasonProblem.Approximation.Supremum

/-! Inverting an increasing written function of ratios. This
constructs a crossing even if the function has a jump. An actual
equation requires a separate proof that its output intervals shrink. -/
namespace ReasonProblem.Measure
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax MeasureNotation
  Script Instructions Name
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Increasing where
  atRatio : Ratio → Ratio
  program : Writes Two (fun v => atRatio (ratio v))
  order : ∀ a b, atRatio a ≤ᵣ atRatio b ↔ a ≤ᵣ b

namespace Increasing

variable (f : Increasing) (x : Name) (m : Count)

def Ends := Above x (f.atRatio (Ratio.whole m))

theorem strict {a b : Ratio} (h : a <ᵣ b) : f.atRatio a <ᵣ f.atRatio b :=
  Ratio.Lt.of_not_le fun e => h.not_le ((f.order _ _).mp e)

def preimage {P : Ratio → Prop} (r : Locator P) : Locator (fun a => P (f.atRatio a)) :=
  ⟨fun a b => r.check (f.atRatio a) (f.atRatio b),
    r.program.after ((f.program.after (previous Two Two)).withOther
      (f.program.after (last Two Two))),
    fun _ _ h => r.yes _ _ (f.strict h),fun _ _ h => r.no _ _ (f.strict h)⟩

def testAt := f.preimage (locate x)

def answer := (f.testAt x).asWindow.bracket m

variable {f x m}

theorem upper (e : f.Ends x m) (n : Count) :
    x ≤ₘ exactRatio (f.atRatio (f.answer x m n).high) := by
  let w := (f.testAt x).asWindow
  let d := Ratio.half n
  let i := Ratio.length d m
  have hit : w.query d i = true := by
    cases t : w.query d i
    · have h : w.query d i ≠ true := fun a => Bool.false_ne_true (t.symm.trans a)
      exact ((f.testAt x).no _ _ (Ratio.grid_next d i) h
        (Name.Le.chain e ((exact_le _ _).mpr ((f.order _ _).mpr (Ratio.reaches _ _).2)))).elim
    rfl
  exact (f.testAt x).yes _ _ (Ratio.grid_next d (w.hit m n))
    (Window.positive (w := w) (n := n) (m := m) hit)

theorem lower (a : exactRatio (f.atRatio Ratio.none) ≤ₘ x) (m n : Count) :
    exactRatio (f.atRatio (f.answer x m n).low) ≤ₘ x := by
  let w := (f.testAt x).asWindow
  let d := Ratio.half n
  change exactRatio (f.atRatio (Ratio.grid d (prior (w.hit m n)))) ≤ₘ x
  rcases split (w.hit m n) with t|⟨i,t⟩
  · rw [t,prior_zero]
    exact ((exact_le _ _).mpr ((f.order _ _).mpr (Ratio.initial _).1)).chain a
  rw [t,prior_next]
  exact no_apart fun h => (f.testAt x).no _ _ (Ratio.grid_next d i)
    (Window.previous_no t) h.le

def invert (a : exactRatio (f.atRatio Ratio.none) ≤ₘ x) (e : f.Ends x m) : Name :=
  ⟨f.answer x m,(f.testAt x).asWindow.supply m,
    fun i j => (f.order _ _).mp ((exact_le _ _).mp ((lower a m i).chain (upper e j))),
    (f.testAt x).asWindow.width m⟩

def Between (f : Increasing) (y x : Name) :=
  (∀ i, exactRatio (f.atRatio (y.lo i)) ≤ₘ x) ∧
  (∀ i, x ≤ₘ exactRatio (f.atRatio (y.hi i)))

theorem crossing (a : exactRatio (f.atRatio Ratio.none) ≤ₘ x) (e : f.Ends x m) :
    f.Between (invert a e) x := ⟨lower a m,upper e⟩

theorem unique {y z u : Name} (h : f.Between y x) (g : f.Between z u)
    (s : x ≤ₘ u) : y ≤ₘ z := fun i j =>
  (f.order _ _).mp ((exact_le _ _).mp ((h.1 i).chain (s.chain (g.2 j))))

end Increasing

def square : Increasing :=
  ⟨fun a => a *ᵣ a, times (use Two) (use Two),
    fun _ _ => ⟨Ratio.square_order,fun h => h.mul h⟩⟩

namespace Name

theorem begin_square (x : Name) : exactRatio (square.atRatio Ratio.none) ≤ₘ x :=
  ((exact_le _ _).mpr (Ratio.mul_none _).1).chain (Name.bottom x)

theorem end_square (x : Name) : square.Ends x x.bound := by
  have e : Ratio.whole x.bound ≤ᵣ Ratio.whole x.bound *ᵣ Ratio.whole x.bound :=
    ((Ratio.whole_le _ _).mpr (Quantity.Le.grow _ _)).chain (Ratio.times_whole _ _).2
  exact (x.high_bound zero).chain ((exact_le _ _).mpr ((x.bounded zero).chain e))

def root (x : Name) := Increasing.invert (begin_square x) (end_square x)

theorem root_iff (y x : Name) : square.Between y x ↔ y *ₘ y ≃ₘ x := by
  constructor
  · intro h
    exact ⟨fun i j => h.1 (askFor y y i) zero j,fun i j => h.2 (askFor y y j) i zero⟩
  intro h
  exact ⟨fun i => (exact_mul _ _).2.chain (((y.low_bound i).mul (y.low_bound i)).chain h.1),
    fun i => h.2.chain (((y.high_bound i).mul (y.high_bound i)).chain (exact_mul _ _).1)⟩

theorem root_square (x : Name) : x.root *ₘ x.root ≃ₘ x :=
  (root_iff _ _).mp (Increasing.crossing (begin_square x) (end_square x))

theorem order_square {x y : Name} (e : x *ₘ x ≤ₘ y *ₘ y) : x ≤ₘ y :=
  Increasing.unique ((root_iff x _).mpr (same _)) ((root_iff y _).mpr (same _)) e

theorem Le.root {x y : Name} (h : x ≤ₘ y) : x.root ≤ₘ y.root :=
  order_square ((root_square _).1.chain (h.chain (root_square _).2))

theorem unique_root {x y : Name} (e : y *ₘ y ≃ₘ x) : y ≃ₘ x.root :=
  ⟨order_square (e.1.chain (root_square _).2),order_square ((root_square _).1.chain e.2)⟩

end Name
end ReasonProblem.Measure
