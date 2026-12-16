import ReasonProblem.Approximation.Grid

/-! Which upper-bound questions describe a name? The predicate P
occurs in the specification only. The program takes two ratios. -/
namespace ReasonProblem.Measure
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
  MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Above (x : Name) (q : Ratio) := x ≤ₘ Name.exactRatio q
def Upward (P : Ratio → Prop) := ∀ a b, a ≤ᵣ b → P a → P b
def Closed (P : Ratio → Prop) := ∀ a, (∀ n, P (a +ᵣ Ratio.eps n)) → P a

structure Locator (P : Ratio → Prop) where
  check : Ratio → Ratio → Bool
  program : Asks Report (fun x => check (ratio x.1) (ratio x.2))
  yes : ∀ a b, a <ᵣ b → check a b = true → P b
  no : ∀ a b, a <ᵣ b → check a b ≠ true → ¬P a

variable {P : Ratio → Prop}

theorem above_up (x : Name) : Upward (Above x) :=
  fun _ _ e h => Name.Le.chain h ((Name.exact_le _ _).mpr e)

theorem above_closed (x : Name) : Closed (Above x) :=
  fun _ h i _ => Ratio.close fun n => h n i zero

def reach (x : Name) (a b : Ratio) := Ratio.test (x.lo (Ratio.between a b)) a

def locate (x : Name) : Locator (Above x) := by
  have l : Writes Report (fun x => ratio x.1) := previous _ _
  have r : Writes Report (fun x => ratio x.2) := last _ _
  refine ⟨reach x,test (x.lower.after (between l r)) l,?_,?_⟩
  · intro a b e t i _
    let k := Ratio.between a b
    have h : x.lo k ≤ᵣ a := (Ratio.test_iff _ _).mp t
    exact (x.overlap i k).chain ((x.narrow k).chain
      ((h.add (Ratio.refl _)).chain (Ratio.gap e).le))
  exact fun a b _ t h => t ((Ratio.test_iff _ _).mpr (h _ zero))

def Locator.asWindow (L : Locator P) : Window :=
  let d := previous .num .num
  let i := last .num .num
  ⟨fun d i => L.check (Ratio.grid d i) (Ratio.grid d (next i)),
    L.program.after ((grid d i).withOther (grid d (more i)))⟩

structure Description (P : Ratio → Prop) where
  up : Upward P
  closed : Closed P
  bound : Count
  atBound : P (Ratio.whole bound)
  locator : Locator P

namespace Description
variable (d : Description P)

def reply := d.locator.asWindow.bracket d.bound

theorem high (n : Count) : P (d.reply n).high := by
  let w := d.locator.asWindow
  let k := Ratio.half n
  let j := Ratio.length k d.bound
  have hit : w.query k j = true := by
    cases e : w.query k j
    · have no : w.query k j ≠ true := fun r => Bool.false_ne_true (e.symm.trans r)
      exact (d.locator.no _ _ (Ratio.grid_next k j) no
        (d.up _ _ (Ratio.reaches _ _).2 d.atBound)).elim
    rfl
  exact d.locator.yes _ _ (Ratio.grid_next k (w.hit d.bound n))
    (Window.positive (w := w) (n := n) (m := d.bound) hit)

theorem low (n : Count) {q : Ratio} (h : P q) : (d.reply n).low ≤ᵣ q := by
  let w := d.locator.asWindow
  let k := Ratio.half n
  change Ratio.grid k (prior (w.hit d.bound n)) ≤ᵣ q
  rcases split (w.hit d.bound n) with e|⟨j,e⟩
  · rw [e,prior_zero]
    exact (Ratio.initial _).1.chain (Ratio.bottom _)
  rw [e,prior_next]
  apply Ratio.Le.of_not_lt
  intro g
  exact d.locator.no _ _ (Ratio.grid_next k j)
    (Window.previous_no e) (d.up _ _ g.le h)

def name : Name :=
  ⟨d.reply,d.locator.asWindow.supply d.bound,
    fun i j => d.low i (d.high j),d.locator.asWindow.width d.bound⟩

theorem exact (q : Ratio) : P q ↔ Above d.name q := by
  refine ⟨fun h i _ => d.low i h,?_⟩
  intro h
  apply d.closed
  intro n
  exact d.up _ _ ((d.name.narrow n).chain ((h n zero).add (Ratio.refl _))) (d.high n)

end Description

def Name.description (x : Name) : Description (Above x) :=
  ⟨above_up x,above_closed x,x.bound,
    (x.high_bound zero).chain ((Name.exact_le _ _).mpr (x.bounded zero)),locate x⟩

theorem determined {x y : Name} (h : ∀ q, Above x q ↔ Above y q) : x ≃ₘ y :=
  ⟨fun i j => (h (y.hi j)).mpr (y.high_bound j) i zero,
    fun i j => (h (x.hi j)).mp (x.high_bound j) i zero⟩

theorem recovered (x : Name) : x ≃ₘ x.description.name :=
  determined x.description.exact

end ReasonProblem.Measure

namespace ReasonProblem.Measure
open Current CollectionRatioSyntax MeasureNotation
variable {P Q : Ratio → Prop}

def Locator.change (e : ∀ q, P q ↔ Q q) (l : Locator P) : Locator Q :=
  ⟨l.check,l.program,fun a b h t => (e b).mp (l.yes a b h t),
    fun a b h t r => l.no a b h t ((e a).mpr r)⟩

def Description.change (e : ∀ q, P q ↔ Q q) (d : Description P) : Description Q :=
  ⟨fun a b h k => (e b).mp (d.up a b h ((e a).mpr k)),
    fun a h => (e a).mp (d.closed a fun n => (e _).mpr (h n)),
    d.bound,(e _).mp d.atBound,d.locator.change e⟩

theorem exact_description (P : Ratio → Prop) :
    Nonempty (Description P) ↔ ∃ x : Name, ∀ q, P q ↔ Above x q :=
  ⟨fun ⟨d⟩ => ⟨_,d.exact⟩,
    fun ⟨x,e⟩ => ⟨x.description.change (fun q => (e q).symm)⟩⟩

theorem exact_conditions (P : Ratio → Prop) :
    (∃ x : Name, ∀ q, P q ↔ Above x q) ↔
      Upward P ∧ Closed P ∧ (∃ q, P q) ∧ Nonempty (Locator P) := by
  apply (exact_description P).symm.trans
  constructor
  · rintro ⟨d⟩
    exact ⟨d.up,d.closed,⟨_,d.atBound⟩,⟨d.locator⟩⟩
  rintro ⟨u,c,⟨q,h⟩,⟨l⟩⟩
  exact ⟨⟨u,c,q.num,u _ _ (Ratio.upper q) h,l⟩⟩

end ReasonProblem.Measure
