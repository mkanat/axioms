import ReasonProblem.Derivation.Complete

/-! Every index denotes a program. In particular the enumeration
has a total evaluation relation with finite certificates. -/
namespace ReasonProblem.Derivation.Index
open Current Quantity Arithmetic Selection Arity Script Simulate Instructions Typing
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def signature (p : Count) := triple (code .num) (code .num) p

def listed (i : Count) :=
  member (signature (firstPart i)) (Ruleset.all.table (secondPart i))

def entry (i : Count) := if listed i then firstPart i else write (Code.base (s := .num))

def program : Makes .num entry :=
  let t := value .num (code .num)
  conditional (inspect (couple t (couple t firstProgram))
    (Ruleset.all.build.after secondProgram)) firstProgram (value _ (write (Code.base (s := .num))))

theorem typed (i : Count) : ∃ p : Code .num .num, entry i = write p := by
  cases h : listed i with
  | false => exact ⟨.base,ite_eq_right (fun e => Bool.false_ne_true (h.symm.trans e))⟩
  | true =>
    obtain ⟨p,e⟩ := (iff_code .num .num (firstPart i)).mp ⟨secondPart i,h⟩
    exact ⟨p,Eq.trans (ite_eq_left h) e⟩

theorem covers (p : Code .num .num) : ∃ i, entry i = write p := by
  obtain ⟨n,e⟩ := complete p
  refine ⟨key (write p) n,?_⟩
  rw [entry,listed,firstPart_key,secondPart_key]
  exact ite_eq_left e

def applyAt (i x k : Count) := trial k (entry i) x

theorem runs (i x : Count) : ∃ y, Returns (applyAt i x) y := by
  obtain ⟨p,e⟩ := typed i
  exact ⟨eval p x,(all_runs p x).change (fun k => congrArg (fun v => trial k v x) e)⟩

def each : Certificate :=
  let i := previous .num .num
  ⟨fun i => applyAt (firstPart i) (secondPart i),
   evaluate (last .num .num) (program.after (firstProgram.after i)) (secondProgram.after i)⟩

theorem universal (p : Code .num .num) : ∃ i, ∀ x y,
    each.Reports (key i x) y ↔ y = eval p x := by
  obtain ⟨i,e⟩ := covers p
  refine ⟨i,fun x y => ?_⟩
  have test (k : Count) : each.tryAt (key i x) k = trial k (write p) x := by
    change trial k (entry (firstPart (key i x))) (secondPart (key i x)) = _
    rw [firstPart_key,secondPart_key,e]
  constructor
  · rintro ⟨k,h⟩
    rw [test] at h
    rcases Returns.safe (all_runs p x) k with a|a
    · exact (no_zero _ (h.symm.trans a)).elim
    exact cancel (h.symm.trans a)
  rintro rfl
  obtain ⟨k,t⟩ := Returns.ready (all_runs p x)
  exact ⟨k,(test k).trans (t _ (le_self _))⟩

theorem total (i : Count) : ∃ y, each.Reports i y ∧ ∀ z, each.Reports i z → z = y := by
  obtain ⟨y,a⟩ := runs (firstPart i) (secondPart i)
  obtain ⟨k,e⟩ := a.ready
  refine ⟨y,⟨k,e _ (le_self _)⟩,?_⟩
  rintro z ⟨j,h⟩
  rcases a.safe j with g|g
  · exact (no_zero _ (h.symm.trans g)).elim
  exact cancel (h.symm.trans g)

theorem no_single (p : Code .num .num) (h : ∀ x, each.Reports x (eval p x)) : False := by
  let g : Code .num .num := .step (.thenDo (couple (use .num) (use .num)).code p)
  obtain ⟨i,e⟩ := universal g
  have t := (e i _).mp (h (key i i))
  have j : eval g i = next (eval p (key i i)) :=
    congrArg (fun v => next (eval p v)) ((couple (use .num) (use .num)).ok i)
  exact (before _).ne (t.trans j)

end ReasonProblem.Derivation.Index
