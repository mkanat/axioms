import ReasonProblem.Signed.Limit

/-! A single signed ratio per request suffices. In this module the
two ratio fields of the report play the roles of credit and debit. -/
namespace ReasonProblem.Measure.Balance
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax MeasureNotation
  BalanceNotation Script Instructions

def point (a b : Ratio) : Balance := ⟨Name.exactRatio a,Name.exactRatio b⟩
def answer (p : Raw) (i : Count) := point (decode p i).low (decode p i).high

def repeated {f : Count → Ratio} (c : Writes .num f) : Sequence :=
  let p := c.extend .num
  ⟨fun i => (Name.exactRatio (f i)).reply,both p p,fun i => (Name.exactRatio (f i)).valid⟩

def sequence (p : Raw) : SignedSequence :=
  ⟨repeated (low (raw p)),repeated (high (raw p))⟩

def Fits (p : Raw) (x : Balance) := ∀ i, (answer p i).Close x i

def approximate (x : Balance) :=
  let k := half (use .num)
  both (x.credit.lower.after k) (x.debit.lower.after k)

theorem lower_close (x : Name) (n : Count) : (Name.exactRatio (x.lo n)).Close x n :=
  ⟨(x.low_bound n).chain (Name.grow _ _),
   (x.high_bound n).chain (((Name.exact_le _ _).mpr (x.narrow n)).chain
      (Name.exact_add _ _).2)⟩

theorem fits (x : Balance) : Fits (approximate x).code x := by
  intro n
  unfold answer decode
  rw [(approximate x).ok n]
  exact Close.assemble (n := n) (lower_close _ _) (lower_close _ _)

theorem fits_unique {p : Raw} {x y : Balance} (h : Fits p x) (k : Fits p y) : x ≃ₛ y :=
  exact_of_close fun n => Close.twice (n := n) (h _).flip (k _)

def two_requests := (half (use .num)).code

theorem two_at (n : Count) : eval two_requests n = Ratio.half n := (half (use _)).ok n

theorem Close.loosen {x y : Balance} {i j : Count} (h : x.Close y i) (e : j ≤ₙ i) :
    x.Close y j := ⟨h.1.relax (Ratio.smaller e),h.2.relax (Ratio.smaller e)⟩

theorem fits_cauchy {p : Raw} {x : Balance} (h : Fits p x) :
    (sequence p).CauchyAt two_requests := by
  intro n i j a b
  rw [two_at n] at a b
  exact Within.twice (n := n) ((h i).loosen a).1 ((h j).loosen b).2

theorem limit_eq {p : Raw} {x : Balance} (h : Fits p x) :
    SignedSequence.limit (fits_cauchy h) ≃ₛ x :=
  SignedSequence.unique (SignedSequence.no_loss _) (r := two_requests) (t := .use)
    (fun _ i e => (h i).loosen e)

end ReasonProblem.Measure.Balance
