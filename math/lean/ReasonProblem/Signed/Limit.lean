import ReasonProblem.Signed.Error

/-! Programmed signed sequences. A rate passes through positive
and negative parts without asking whether a term is zero. -/
namespace ReasonProblem.Measure
open Current CollectionOrderSyntax CollectionRatioSyntax MeasureNotation
  BalanceNotation Script Instructions

def Sequence.difference (x y : Sequence) : Sequence :=
  let i := (previous .num .num).withOther (half (last .num .num))
  let a := x.program.after i
  let b := y.program.after i
  ⟨fun n => Name.differenceBand (x.term n) (y.term n),
    both (minus (low a) (high b)) (minus (high a) (low b)),
    fun n => ((x.term n) -ₘ (y.term n)).valid⟩

namespace Balance
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure SignedSequence where
  credits : Sequence
  debits : Sequence

namespace SignedSequence

def term (s : SignedSequence) (i : Count) : Balance := ⟨s.credits.term i,s.debits.term i⟩
def above (s : SignedSequence) := s.credits.difference s.debits
def below (s : SignedSequence) := s.debits.difference s.credits

def CauchyAt (s : SignedSequence) (r : Code .num .num) :=
  ∀ n i j, eval r n ≤ₙ i → eval r n ≤ₙ j → (s.term i).Within (s.term j) (Ratio.eps n)

def ConvergesAt (s : SignedSequence) (x : Balance) (r : Code .num .num) :=
  ∀ n i, eval r n ≤ₙ i → (s.term i).Close x n

variable {s : SignedSequence} {x y : Balance} {r t : Code .num .num}

theorem CauchyAt.above (h : s.CauchyAt r) : s.above.CauchyAt r :=
  fun n i j a b => (h n i j a b).part

theorem CauchyAt.below (h : s.CauchyAt r) : s.below.CauchyAt r :=
  fun n i j a b => (h n j i b a).negative.part

def limit (h : s.CauchyAt r) : Balance :=
  ⟨Sequence.limit h.above,Sequence.limit h.below⟩

def finer (r : Code .num .num) := Code.thenDo (half (use .num)).code r

theorem fine (r : Code .num .num) (n : Count) : eval (finer r) n = eval r (Ratio.half n) :=
  congrArg (eval r) ((half (use .num)).ok n)

theorem reaches (h : s.CauchyAt r) : s.ConvergesAt (limit h) (finer r) := by
  intro n i e
  rw [fine r n] at e
  have a := Sequence.reaches h.above (Ratio.half n) i e
  have b := Sequence.reaches h.below (Ratio.half n) i e
  exact (Close.assemble (n := n) a b).replace (canonical (s.term i)) (same _)

theorem unique (h : s.ConvergesAt x r) (k : s.ConvergesAt y t) : x ≃ₛ y := by
  apply exact_of_close
  intro n
  let m := Ratio.half n
  let i := eval r m +ₙ eval t m
  exact Close.twice (n := n) (h m i (Quantity.le_sum _ _)).flip
    (k m i (Quantity.le_sum_right _ _))

theorem cauchy (h : s.ConvergesAt x r) : s.CauchyAt (finer r) := by
  intro n i j a b
  rw [fine r n] at a b
  exact Within.twice (n := n) (h _ _ a).1 (h _ _ b).2

theorem exact_requirement (s : SignedSequence) :
    (∃ r, s.CauchyAt r) ↔ ∃ x r, s.ConvergesAt x r :=
  ⟨fun ⟨_,h⟩ => ⟨_,_,reaches h⟩,fun ⟨_,_,h⟩ => ⟨_,cauchy h⟩⟩

end SignedSequence
end Balance
end ReasonProblem.Measure

namespace ReasonProblem.Measure.Balance.SignedSequence
open Current CollectionOrderSyntax CollectionRatioSyntax MeasureNotation
  BalanceNotation Script Instructions
variable {s : SignedSequence} {r : Code .num .num}

theorem no_loss (h : s.CauchyAt r) : s.ConvergesAt (limit h) r := by
  intro n i a
  have close (k : Count) :=
    reaches h k (eval r n +ₙ eval (finer r) k) (Quantity.le_sum_right _ _)
  constructor
  · apply from_errors
    intro k
    let j := eval r n +ₙ eval (finer r) k
    have e := Le.chain (h n i j a (Quantity.le_sum _ _))
      ((Le.add (close k).1 (refl _)).chain (flip_last _ _ _).1)
    exact e
  apply from_errors
  intro k
  let j := eval r n +ₙ eval (finer r) k
  exact Le.chain (close k).2 (Le.add (h n j i (Quantity.le_sum _ _) a) (refl _))

end ReasonProblem.Measure.Balance.SignedSequence
