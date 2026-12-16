import ReasonProblem.Prediction.Fold
import ReasonProblem.Approximation.Write

/-! Keep a legality answer and three ratios. Tests on this
finite record are exact, including the need for three different
contributors to a question. -/
namespace ReasonProblem.Prediction
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Written Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Rewriting ReasonSpace CollectionRatioSyntax

structure Row where
  ok : Bool
  a : Ratio
  b : Ratio
  c : Ratio

def info (w : Word) : Row :=
  ⟨legal w,portion (some false) w,portion (some true) w,portion none w⟩

def share (r : Row) : Label → Ratio
  | some false => r.a
  | some true => r.b
  | none => r.c

theorem shares (w : Word) (i : Label) : share (info w) i = portion i w := by
  rcases i with _|(_|_) <;> rfl

def equalParts (a b : Ratio) := Ratio.test a b && Ratio.test b a
def matchRow (x y : Row) :=
  equalParts x.a y.a && (equalParts x.b y.b && equalParts x.c y.c)

theorem equal_iff (a b : Ratio) : equalParts a b = true ↔ a ≃ᵣ b :=
  (both_iff _ _).trans (and_congr (Ratio.test_iff _ _) (Ratio.test_iff _ _))

theorem match_exact (x y : Word) : matchRow (info x) (info y) = equivalent x y := by
  apply same_answer
  apply (both_iff _ _).trans
  apply (and_congr (equal_iff _ _) ((both_iff _ _).trans
    (and_congr (equal_iff _ _) (equal_iff _ _)))).trans
  apply Iff.trans _ (criterion.symm.trans (equivalent_iff x y).symm)
  constructor
  · rintro ⟨a,b,c⟩ (_|(_|_))
    · exact c
    · exact a
    exact b
  exact fun h => ⟨h (some false),h (some true),h none⟩

def merge (x y : Row) : Row :=
  ⟨x.ok && y.ok && !matchRow x y, Formation.mean x.a y.a,
    Formation.mean x.b y.b, Formation.mean x.c y.c⟩

theorem paired (x y : Word) : merge (info x) (info y) = info (.joint x y) := by
  unfold merge
  rw [match_exact]
  rfl

def present (r : Row) (i : Label) := !Ratio.test (share r i) Ratio.none

theorem present_iff (w : Word) (i : Label) : present (info w) i = true ↔ Occurs i w := by
  unfold present
  rw [shares]
  apply (negate_iff _).trans
  apply (not_congr (Ratio.test_iff _ _)).trans
  exact ⟨fun h => (occurs_or_not i w).resolve_right (fun k => h (absent k).1),
    fun k => (occurs k).not_le⟩

def someRole (f : Label → Bool) := f (some false) || (f (some true) || f none)

theorem some_iff (f : Label → Bool) : someRole f = true ↔ ∃ i, f i = true := by
  apply (one_iff _ _).trans
  apply (or_congr Iff.rfl (one_iff _ _)).trans
  constructor
  · rintro (h|h|h)
    · exact ⟨some false,h⟩
    · exact ⟨some true,h⟩
    exact ⟨none,h⟩
  rintro ⟨(_|(_|_)),h⟩
  · exact .inr (.inr h)
  · exact .inl h
  exact .inr (.inl h)

def contributing (r : Row) (f : Label → Bool) := someRole fun i => present r i && f i

theorem contributing_iff (w : Word) (f : Label → Bool) :
    contributing (info w) f = true ↔ ∃ i, Occurs i w ∧ f i = true :=
  (some_iff _).trans (exists_congr fun i => (both_iff _ _).trans
    (and_congr (present_iff w i) Iff.rfl))

def participate (p x y : Row) :=
  contributing p fun i => contributing x fun j => contributing y fun k =>
    decide (i ≠ j ∧ i ≠ k ∧ j ≠ k)

theorem participants (p x y : Word) : participate (info p) (info x) (info y) = three p x y := by
  apply same_answer
  apply Iff.trans _ (three_iff p x y).symm
  apply (contributing_iff _ _).trans
  apply exists_congr
  intro i
  apply and_congr Iff.rfl
  apply (contributing_iff _ _).trans
  apply exists_congr
  intro j
  apply and_congr Iff.rfl
  apply (contributing_iff _ _).trans
  exact exists_congr fun _ => and_congr Iff.rfl ⟨of_decide_eq_true,decide_eq_true⟩

def permit (p x y : Row) :=
  (p.ok && (x.ok && y.ok)) &&
    ((!matchRow p x && (!matchRow p y && !matchRow x y)) && participate p x y)

theorem check_question (p x y : Word) : permit (info p) (info x) (info y) = ask p x y := by
  unfold permit
  rw [match_exact,match_exact,match_exact,participants]
  rfl

end ReasonProblem.Prediction
