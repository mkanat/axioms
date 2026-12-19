import ReasonProblem.Interpreter.Diagonal

/-! Permit a supplied candidate and one test. The graph records
the possibility of finite success. No rule for performing an infinite
search or recognizing a failed search is added. -/
namespace ReasonProblem.Simulate
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Certificate where
  tryAt : Count → Count → Count
  program : Makes Test (fun x => tryAt x.1 x.2)

namespace Certificate
variable (d : Certificate) {x y k : Count}

def Reports (x y : Count) := ∃ k, d.tryAt x k = next y
def accepts (x k : Count) := !(agrees (d.tryAt x k) zero)
def read (x k : Count) := prior (d.tryAt x k)

def check : CheckedAt .num d.accepts :=
  negate (eq d.program (value _ zero))

def result : Makes Test (fun a => d.read a.1 a.2) := previousNumber d.program

theorem accepts_iff : d.accepts x k = true ↔ d.tryAt x k ≠ zero :=
  (negate_iff _).trans (not_congr (agrees_iff _ _))

theorem gets (e : d.tryAt x k = next y) :
    d.accepts x k = true ∧ d.read x k = y :=
  ⟨d.accepts_iff.mpr fun h => no_zero _ (e.symm.trans h),
    (congrArg prior e).trans (prior_next _)⟩

theorem retrieves (e : d.accepts x k = true) : d.tryAt x k = next (d.read x k) := by
  obtain ⟨y,g⟩ := (Arithmetic.split _).resolve_left (d.accepts_iff.mp e)
  exact g.trans (congrArg next (d.gets g).2.symm)

theorem run_iff (x y : Count) : d.Reports x y ↔
    ∃ k, content (run d.program.code (.both (.num x) (.num k))).1 = next y := by
  apply exists_congr
  intro k
  have e : content (run d.program.code (.both (.num x) (.num k))).1 = d.tryAt x k :=
    (correct (run d.program.code (.both (.num x) (.num k))).2).symm.trans (d.program.ok (x,k))
  exact ⟨fun h => e.trans h,fun h => e.symm.trans h⟩

def sees (x n : Count) := someBefore n (d.accepts x)
def scan : CheckedAt .num d.sees :=
  anyBefore (s := Test) (p := fun z => d.accepts z.1) (last _ _)
    (d.check.after (((previous _ _).extend .num).withOther (last Test .num)))

theorem sees_iff (x n : Count) : d.sees x n = true ↔
    ∃ k, k <ₙ n ∧ ∃ y, d.tryAt x k = next y := by
  apply (some_iff _ _).trans
  exact ⟨fun ⟨k,h,e⟩ => ⟨k,h,_,d.retrieves e⟩,
    fun ⟨k,h,_,e⟩ => ⟨k,h,(d.gets e).1⟩⟩

theorem succeeds (x : Count) : (∃ y, d.Reports x y) ↔ ∃ n, d.sees x n = true :=
  ⟨fun ⟨y,k,e⟩ => ⟨_,(d.sees_iff _ _).mpr ⟨k,before _,y,e⟩⟩,
    fun ⟨_,e⟩ => let ⟨k,_,y,g⟩ := (d.sees_iff _ _).mp e; ⟨y,k,g⟩⟩

end Certificate
end ReasonProblem.Simulate
