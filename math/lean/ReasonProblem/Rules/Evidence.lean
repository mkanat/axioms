import ReasonProblem.Rules.TwoSorts

/-! A finite execution witnesses each answer. The variables remain
within the described fragment, so even alternations have finite checks. -/
namespace ReasonProblem.Arity
open Current Quantity CollectionOrderSyntax Script Observe BinaryRule Quantify
open Written (Expr)

def NumeralShape : {s : Kind} → Data s → Prop
  | .num,x => x = .num (content x)
  | .unit,_ | .give ..,_ | .both ..,_ | .choice ..,_ => True

theorem shape {s : Kind} (x : Data s) : NumeralShape x := by
  cases x with
  | num => exact Eq.refl _
  | unit | kept | both | first | second => exact True.intro

def Record (p : Single) (n : Count) (c : Code .num .num) (y : Count) :=
  Run (solve (problem p)).program (input n c) (.num y)

theorem record_iff (p : Single) (n : Count) (c : Code .num .num) (y : Count) :
    Nonempty (Record p n c y) ↔ eval (collect p c) n = y := by
  constructor
  · rintro ⟨r⟩
    exact correct r
  intro h
  let code := (solve (problem p)).program
  let result := run code (input n c)
  have t : result.1 = Data.num y := by
    have ready : content result.1 = y := (Script.answer _ _).trans h
    have v : result.1 = Data.num (content result.1) := shape result.1
    exact v.trans (congrArg Data.num ready)
  exact ⟨Eq.mp (congrArg (Run code (input n c)) t) result.2⟩

theorem positive {D : Domain} (d : IncludesRows D) (p : Single) (n : Count)
    (c : Code .num .num) (b : Binary (eval c)) :
    Nonempty (Record p n c one) ↔ means D p n (eval c) :=
  (record_iff _ _ _ _).trans (comprehension d p c b n)

theorem negative {D : Domain} (d : IncludesRows D) (p : Single) (n : Count)
    (c : Code .num .num) (b : Binary (eval c)) :
    Nonempty (Record p n c zero) ↔ ¬means D p n (eval c) := by
  apply (record_iff _ _ _ _).trans
  have k := comprehension d p c b n
  exact ⟨fun e g => Arithmetic.no_zero _ ((k.mpr g).symm.trans e),
    fun h => (alternative (collection_binary p c n)).resolve_right (fun e => h (k.mp e))⟩

/-- For every X there exists Y which differs from X at every position below n.
The outer predicate parameter is unused in this example. -/
def contrary : Single :=
  .allS (.exS (.allN (.var none)
    (.conj
      (.imp (.belongs (.var none) none) (.neg (.belongs (.var none) (some none))))
      (.imp (.neg (.belongs (.var none) (some none))) (.belongs (.var none) none)))))

theorem contrary_exists (n : Count) (f : Count → Count) :
    means allPatterns contrary n f := by
  intro g _ _
  let k := fun i => BinaryRule.number (!Quantity.agrees (g i) one)
  refine ⟨k,fun _ => number_bit _,True.intro,?_⟩
  intro i _
  have t : k i = one ↔ ¬ g i = one :=
    (number_eq _).trans ((negate_iff _).trans (not_congr (agrees_iff _ _)))
  exact ⟨t.mp,t.mpr⟩

theorem contrary_record (n : Count) (c : Code .num .num) (b : Binary (eval c)) :
    Nonempty (Record contrary n c one) :=
  (positive all_include _ _ _ b).mpr (contrary_exists _ _)

theorem contrary_finite (n : Count) (f : Count → Count) (b : Binary f) :
    means finite contrary n f :=
  (problem_ok _ _ _ _).mp ((Quantify.agrees _ _ b all_include finite_include).mp
    ((problem_ok _ _ _ _).mpr (contrary_exists n f)))

end ReasonProblem.Arity
