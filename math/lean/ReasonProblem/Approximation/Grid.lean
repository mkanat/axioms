import ReasonProblem.Approximation.Limit
import ReasonProblem.Rules.Least

/-! A finite list of tests on successive ratios. No monotonicity
of the answers in the undecided region is needed. -/
namespace ReasonProblem.Ratio
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax

def grid (d i : Count) : Ratio := ⟨i,d⟩
def length (d m : Count) := m *ₙ next d

theorem initial (d : Count) : grid d zero ≃ᵣ none := by
  apply same_of_cross
  rfl

theorem reaches (d m : Count) : grid d (length d m) ≃ᵣ whole m := by
  apply same_of_cross
  rw [d_whole,times_one]
  rfl

theorem grid_next (d i : Count) : grid d i <ᵣ grid d (next i) :=
  same_tail_lt (before _)

theorem spacing (d i : Count) : grid d i +ᵣ eps d ≃ᵣ grid d (next i) := by
  apply same_of_cross
  change ((i *ₙ next d +ₙ next zero *ₙ next d) *ₙ next d) =
    next i *ₙ (next d *ₙ next d)
  rw [one_times,commute,← step_times,regroup_times]

theorem grid_bound (d i : Count) : grid d i ≤ᵣ grid d (prior i) +ᵣ eps d := by
  rcases split i with rfl|⟨j,rfl⟩
  · rw [prior_zero]
    exact grow _ _
  rw [prior_next]
  exact (spacing d _).2

theorem grid_gap (n i : Count) :
    grid (half n) (next i) ≤ᵣ grid (half n) (prior i) +ᵣ eps n :=
  (spacing _ _).2.chain (((grid_bound _ _).add (refl _)).chain
    ((assoc_add _ _ _).1.chain ((refl _).add (two_parts _).1)))

end ReasonProblem.Ratio

namespace ReasonProblem.Measure
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
  Script Instructions BinaryRule
variable {s : Kind} {m n : Value s → Count}

def grid (d : Makes s n) (i : Makes s m) : Writes s (fun x => Ratio.grid (n x) (m x)) :=
  write i d

def firstYes {p : Value s → Count → Bool} (b : Makes s n) (a : CheckedAt s p) :
    Makes s (fun x => earliest (p x) (n x)) :=
  repeatFor (t := .num) (step := fun x i j => if p x j then j else next i)
    b (value s zero) (conditional (a.after ((env s .num).withOther (result s .num)))
      (result _ _) (more (index _ _)))

set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Window where
  query : Count → Count → Bool
  program : Asks Two (fun x => query x.1 x.2)

namespace Window

def hit (w : Window) (m n : Count) :=
  earliest (w.query (Ratio.half n)) (Ratio.length (Ratio.half n) m)

def hitProgram (w : Window) (m : Count) : Makes .num (w.hit m) :=
  let d := half (use .num)
  firstYes (s := .num) (p := fun n => w.query (Ratio.half n))
    (multiply (value .num m) (more d))
    (w.program.after ((d.extend .num).withOther (last .num .num)))

def bracket (w : Window) (m n : Count) : Band :=
  let d := Ratio.half n
  let i := w.hit m n
  ⟨Ratio.grid d (prior i),Ratio.grid d (next i)⟩

def supply (w : Window) (m : Count) : Sends .num (w.bracket m) :=
  let d := half (use .num)
  let i := w.hitProgram m
  both (grid d (previousNumber i)) (grid d (more i))

theorem width (w : Window) (m n : Count) :
    (w.bracket m n).high ≤ᵣ (w.bracket m n).low +ᵣ Ratio.eps n :=
  Ratio.grid_gap n (w.hit m n)

theorem positive {w : Window} {m n : Count}
    (yes : w.query (Ratio.half n) (Ratio.length (Ratio.half n) m) = true) :
    w.query (Ratio.half n) (w.hit m n) = true :=
  ((first_ok _ _).2 _ yes).2 (le_self _)

theorem previous_no {w : Window} {m n i : Count} (h : w.hit m n = next i) :
    w.query (Ratio.half n) i ≠ true := by
  intro e
  have t : w.hit m n ≤ₙ i := ((first_ok _ _).2 _ e).1
  rw [h] at t
  exact no_loop _ t

end Window
end ReasonProblem.Measure
