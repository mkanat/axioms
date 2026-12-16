import ReasonProblem.Translation.Certificates
import ReasonProblem.Interpret.Omission

/-! The target representation of a rational is a difference of two
fractions. Each denominator is stored less one. This makes every
natural number a valid code. -/
namespace ReasonProblem.Interpret.Recursive
open Current Script Instructions Measure Measure.Balance CollectionRatioSyntax

def fraction (i : ℕ) : ℚ := i.unpair.1 / (i.unpair.2 + 1 : ℚ)
def rational (i : ℕ) := fraction i.unpair.1 - fraction i.unpair.2

def Computes (f : ℕ → ℕ) (r : ℝ) :=
  ∀ i, |(rational (f i) : ℝ) - r| ≤ 1 / ((i : ℝ) + 1)

def Effective (r : ℝ) := ∃ f, Computable f ∧ Computes f r

def storeRatio (a : Ratio) := pack a.num a.tail
def storePoint (a b : Ratio) := pack (storeRatio a) (storeRatio b)

theorem fraction_eq (a : Ratio) : (fraction (standard (storeRatio a)) : ℝ) = number a := by
  rw [storeRatio,pack_eq,fraction,Nat.unpair_pair,number,Ratio.den,standard_next]
  push_cast
  rfl

theorem rational_eq (a b : Ratio) :
    (rational (standard (storePoint a b)) : ℝ) = number a - number b := by
  rw [storePoint,pack_eq,rational,Nat.unpair_pair,Rat.cast_sub,fraction_eq,fraction_eq]

theorem all_rationals (q : ℚ) : ∃ n, rational n = q := by
  obtain ⟨a,b,e⟩ := Interpret.rational q
  refine ⟨standard (storePoint a b),Rat.cast_injective (α := ℝ) ?_⟩
  rw [rational_eq,← point_eq,e]

def readRatio (i : Count) : Ratio := ⟨firstPart i,lastPart i⟩

theorem read_eq (i : Count) : number (readRatio i) = (fraction (standard i) : ℝ) := by
  unfold number readRatio Ratio.den fraction
  dsimp only
  rw [standard_next,(unpack i).1,(unpack i).2]
  push_cast
  rfl

def positive (i : Count) := readRatio (firstPart i) -ᵣ readRatio (lastPart i)

theorem difference (a b : Ratio) : number (a -ᵣ b) = max (number a - number b) 0 := by
  have e := (eq_name _ _).mp (Name.exact_sub a b)
  rw [constant,real_difference,constant,constant] at e
  exact e.symm

theorem positive_eq (i : Count) : number (positive i) = max (rational (standard i) : ℝ) 0 := by
  rw [positive,difference,read_eq,read_eq,(unpack i).1,(unpack i).2,rational,Rat.cast_sub]

variable {s : Kind} {a b : Value s → Ratio}

def encodes (p : Writes s a) (q : Writes s b) :
    Makes s (fun v => storePoint (a v) (b v)) :=
  packed (packed (num p) (tail p)) (packed (num q) (tail q))

def projects : Writes .num positive :=
  let r := Measure.write fstCode sndCode
  Measure.minus (r.after fstCode) (r.after sndCode)

theorem direct {r : ℝ} (h : ∃ x, value x = r) : Effective r := by
  obtain ⟨p,e⟩ := (coverage _).mp h
  refine ⟨_,output (encodes (Measure.low (raw p)) (Measure.high (raw p))),?_⟩
  intro n
  have k := e (standard.symm n)
  rw [Balance.answer,point_eq,Interpret.eps,standard.apply_symm_apply] at k
  dsimp only
  rw [rational_eq]
  exact k

end ReasonProblem.Interpret.Recursive
