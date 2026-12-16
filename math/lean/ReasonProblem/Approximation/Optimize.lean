import ReasonProblem.Approximation.Supremum

/-! Maximizing a written ratio over binary rules. The two numerical
fields can depend on different positions of the input. -/
namespace ReasonProblem.Measure.Optimize
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
  Script Instructions BinaryRule Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Trial where
  top : Task
  bottom : Task

namespace Trial
variable (p : Trial)

def score (n : Count) (f : Count → Count) : Ratio :=
  ⟨atInput p.top n f,atInput p.bottom n f⟩
def length (n : Count) := eval (modulus p.top) n +ₙ eval (modulus p.bottom) n
def limit (n : Count) := indices (p.length n)
def attempt (n a : Count) := p.score n (row a)

def bound : Makes .num p.limit :=
  allIndices (add (written (modulus p.top)) (written (modulus p.bottom)))

def tryRow : Writes Two (fun x => p.attempt x.1 x.2) :=
  write (evaluate p.top) (evaluate p.bottom)

theorem represented (n : Count) {f : Count → Count} (h : Binary f) :
    ∃ a, a ≤ₙ p.limit n ∧ p.score n f = p.attempt n a := by
  let a := initialRow (p.length n) f
  have e := initialRow_agrees (p.length n) h
  have hi : atInput p.top n f = atInput p.top n (row a) :=
    uniform _ _ h fun i k => e i (k.then_le (le_sum _ _))
  have lo : atInput p.bottom n f = atInput p.bottom n (row a) :=
    uniform _ _ h fun i k => e i (k.then_le (le_sum_right _ _))
  exact ⟨a,initialRow_le _ _,congrArg₂ Ratio.mk hi lo⟩

theorem onCode (n a : Count) : p.score n (eval (rowCode a)) = p.attempt n a :=
  congrArg₂ Ratio.mk (BinaryRule.ext p.top n (rowCode_at _))
    (BinaryRule.ext p.bottom n (rowCode_at _))

def prefer (n i j : Count) :=
  if Ratio.test (p.attempt n j) (p.attempt n (next i)) then next i else j

def best (n : Count) := Attach.recOn zero (p.prefer n)

theorem optimal (n : Count) : ∀ k i, i ≤ₙ k →
    p.attempt n i ≤ᵣ p.attempt n (p.best n k) := by
  apply Attach.every (fun k => ∀ i, i ≤ₙ k → p.attempt n i ≤ᵣ p.attempt n (p.best n k))
  · intro i h
    rw [zero_iff h]
    exact Ratio.refl _
  intro k ih i h
  have e : p.best n (next k) = p.prefer n k (p.best n k) :=
    Attach.continue_at (P := fun _ => Count) _ _ k
  rw [e,prefer]
  cases a : Ratio.test (p.attempt n (p.best n k)) (p.attempt n (next k)) with
  | true =>
    rcases h.cases with rfl|le
    · exact Ratio.refl _
    exact (ih _ (lt_next.mp le)).chain ((Ratio.test_iff _ _).mp a)
  | false =>
    rcases h.cases with rfl|le
    · exact Ratio.Le.of_not_lt fun k =>
        Bool.false_ne_true (a.symm.trans ((Ratio.test_iff _ _).mpr k.le))
    exact ih _ (lt_next.mp le)

def winner (n : Count) := p.best n (p.limit n)
def maximize : Makes .num p.winner :=
  let x := env .num .num
  let a := more (index .num .num)
  let b := result .num .num
  repeatFor (s := .num) (t := .num) (step := p.prefer) p.bound
    (value _ zero) (conditional (test (p.tryRow.after (x.withOther b))
      (p.tryRow.after (x.withOther a))) a b)

def valueAt (n : Count) := p.attempt n (p.winner n)
def maximum : Writes .num p.valueAt := p.tryRow.after ((use .num).withOther p.maximize)

theorem dominates (n : Count) {f : Count → Count} (h : Binary f) :
    p.score n f ≤ᵣ p.valueAt n := by
  obtain ⟨a,k,e⟩ := p.represented n h
  rw [e]
  exact p.optimal _ _ _ k

end Trial
end ReasonProblem.Measure.Optimize
namespace ReasonProblem.Measure.Optimize
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax MeasureNotation
  Script Instructions BinaryRule Name

set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Argument where
  code : Code .num .num
  binary : Binary (eval code)

def finiteRow (a : Count) : Argument := ⟨rowCode a,rowCode_binary _⟩

structure Family where
  code : Code Request Report
  works : ∀ a : Argument, Valid (fun i => band (eval code (i,eval a.code)))

namespace Family
variable (F : Family)

def atRule (a : Argument) : Name :=
  ⟨_,⟨.thenDo (.pair .use (.keep (.thenDo .right a.code))) F.code,fun _ => rfl⟩,F.works a⟩

def trial : Trial :=
  ⟨.thenDo F.code (.thenDo .left .left),.thenDo F.code (.thenDo .left .right)⟩

def pick (n : Count) := finiteRow (F.trial.winner n)
def lower (n : Count) := F.trial.valueAt n

theorem achieved (n : Count) : (F.atRule (F.pick n)).lo n = F.lower n :=
  F.trial.onCode _ _

theorem dominates (n : Count) (a : Argument) : (F.atRule a).lo n ≤ᵣ F.lower n :=
  F.trial.dominates _ a.binary

def reply (n : Count) : Band := ⟨F.lower n,F.lower n +ᵣ Ratio.eps n⟩

theorem covers (a : Argument) (i j : Count) : (F.atRule a).lo i ≤ᵣ (F.reply j).high :=
  ((F.atRule a).overlap i j).chain (((F.atRule a).narrow j).chain
    ((F.dominates j a).add (Ratio.refl _)))

def sup : Name :=
  let p := F.trial.maximum
  ⟨F.reply,both p (plus p (eps (use .num))),
    fun i j => by
      change F.lower i ≤ᵣ _
      rw [← F.achieved i]
      exact F.covers (F.pick i) i j,fun _ => Ratio.refl _⟩

theorem least : Least F.atRule F.sup := by
  refine ⟨F.covers,?_⟩
  intro u e i j
  change F.lower i ≤ᵣ u.hi j
  rw [← F.achieved i]
  exact e _ i j

theorem near (n : Count) : (F.atRule (F.pick n)).Close F.sup n := by
  refine ⟨(F.least.1 _).chain (grow _ _),within ?_⟩
  intro i j
  have e : F.lower n ≤ᵣ (F.atRule (F.pick n)).hi j := by
    rw [← F.achieved n]
    exact Name.overlap _ _ _
  exact (F.sup.overlap i n).chain (e.add (Ratio.refl _))

theorem attained_at_precision (n : Count) :
    let a := content (run F.trial.maximize.code (.num n)).1
    ∀ t, (F.atRule t).Within (F.atRule (finiteRow a)) (Ratio.eps n) := by
  rw [Script.answer,F.trial.maximize.ok]
  intro _ t
  exact (F.least.1 t).chain (F.near n).2

end Family
end ReasonProblem.Measure.Optimize
