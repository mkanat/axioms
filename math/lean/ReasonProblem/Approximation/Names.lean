import ReasonProblem.Approximation.Write

/-! A name consists of instructions and proofs of all pairwise
checks. The certificates do not postulate a point at a limit. -/
namespace ReasonProblem.Measure
open Current Script Instructions CollectionRatioSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Valid (x : Count → Band) : Prop where
  overlap : ∀ i j, (x i).low ≤ᵣ (x j).high
  narrow : ∀ i, (x i).high ≤ᵣ (x i).low +ᵣ Ratio.eps i

structure Name where
  reply : Count → Band
  program : Sends .num reply
  valid : Valid reply

def inspect (x y : Band) (i : Count) : Bool :=
  Ratio.test x.low y.high && Ratio.test x.high (x.low +ᵣ Ratio.eps i)

theorem valid_iff (f : Count → Band) :
    Valid f ↔ ∀ i j, inspect (f i) (f j) i = true :=
  ⟨fun h _ _ => (Quantity.both_iff _ _).mpr
    ⟨(Ratio.test_iff _ _).mpr (h.overlap _ _),(Ratio.test_iff _ _).mpr (h.narrow _)⟩,
   fun h => ⟨fun i j => (Ratio.test_iff _ _).mp ((Quantity.both_iff _ _).mp (h i j)).1,
     fun i => (Ratio.test_iff _ _).mp ((Quantity.both_iff _ _).mp (h i i)).2⟩⟩

abbrev Raw := Code .num Report
def decode (p : Raw) (i : Count) := band (eval p i)
def raw (p : Raw) : Sends .num (decode p) := ⟨p,fun _ => rfl⟩

def validate (p : Raw) :
    Asks Two (fun x => inspect (decode p x.1) (decode p x.2) x.1) :=
  let a := (raw p).after (previous .num .num)
  let b := (raw p).after (last .num .num)
  and (test (low a) (high b)) (test (high a) (plus (low a) (eps (previous .num .num))))

def accept (p : Raw) (i j : Count) :=
  content (run (validate p).code (.both (.num i) (.num j))).1 = Sum.inl ()

theorem check (p : Raw) (i j : Count) :
    accept p i j ↔ inspect (decode p i) (decode p j) i = true := by
  have e := (correct (run (validate p).code (.both (.num i) (.num j))).2).symm.trans
    ((validate p).ok (i,j))
  let read := fun a : Value answerKind => Sum.elim (fun _ => true) (fun _ => false) a
  change _ = reply (inspect (decode p i) (decode p j) i) at e
  unfold accept
  rw [e]
  cases inspect (decode p i) (decode p j) i
  · exact ⟨fun k => congrArg read k,fun k => (Bool.false_ne_true k).elim⟩
  exact ⟨fun _ => rfl,fun _ => rfl⟩

theorem checks (p : Raw) : Valid (decode p) ↔ ∀ i j, accept p i j :=
  (valid_iff _).trans (forall_congr' fun i => forall_congr' fun j => (check p i j).symm)

def certify (p : Raw) (h : ∀ i j, accept p i j) : Name :=
  ⟨decode p,raw p,(checks _).mpr h⟩

namespace Name
variable (x : Name)

def lo (i : Count) := (x.reply i).low
def hi (i : Count) := (x.reply i).high
theorem overlap (i j : Count) : x.lo i ≤ᵣ x.hi j := x.valid.overlap _ _
theorem narrow (i : Count) : x.hi i ≤ᵣ x.lo i +ᵣ Ratio.eps i := x.valid.narrow _
def lower : Writes .num x.lo := low x.program
def upper : Writes .num x.hi := high x.program

def output (i : Count) := band (content (run x.program.code (.num i)).1)

theorem delivered (i : Count) : x.output i = x.reply i :=
  congrArg band ((correct (run x.program.code (.num i)).2).symm.trans (x.program.ok i))

theorem certified (i j : Count) : inspect (x.output i) (x.output j) i = true := by
  rw [delivered,delivered]
  exact (valid_iff _).mp x.valid _ _

def exactRatio (a : Ratio) : Name :=
  ⟨fun _ => ⟨a,a⟩,both (literal .num a) (literal .num a),
    fun _ _ => Ratio.refl _,fun _ => Ratio.grow _ _⟩

def Le (y : Name) := ∀ i j, x.lo i ≤ᵣ y.hi j
def Apart (y : Name) := ∃ i j, x.hi i <ᵣ y.lo j
def Same (y : Name) := x.Le y ∧ y.Le x

end Name
end ReasonProblem.Measure

namespace MeasureNotation
scoped infix:50 " ≤ₘ " => ReasonProblem.Measure.Name.Le
scoped infix:50 " <ₘ " => ReasonProblem.Measure.Name.Apart
scoped infix:50 " ≃ₘ " => ReasonProblem.Measure.Name.Same
end MeasureNotation
