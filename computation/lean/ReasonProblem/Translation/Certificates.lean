import ReasonProblem.Translation.Primitive
import ReasonProblem.Interpreter.Certificates

/-! Compare finite reports with the ordinary partial recursive
functions on natural numbers, including undefined arguments. -/
namespace ReasonProblem.Interpret.Recursive
open Current Quantity Script Instructions Simulate Encodable

def Presents (d : Certificate) (f : ℕ →. ℕ) :=
  ∀ x y, d.Reports x y ↔ standard y ∈ f (standard x)

theorem checked (c : Program) : Primrec₂
    (fun x k => encode (Nat.Partrec.Code.evaln k c x)) :=
  (Primrec.encode.comp (Nat.Partrec.Code.primrec_evaln.comp
    ((Primrec.snd.pair (Primrec.const c)).pair Primrec.fst))).to₂

theorem writes {f : ℕ →. ℕ} (h : Partrec f) : ∃ d, Presents d f := by
  obtain ⟨c,rfl⟩ := Nat.Partrec.Code.exists_code.mp (Partrec.nat_iff.mp h)
  obtain ⟨p⟩ := primitive₂ (checked c)
  let d : Certificate :=
    ⟨fun x k => standard.symm (encode (Nat.Partrec.Code.evaln (standard k) c (standard x))),p⟩
  refine ⟨d,fun x y => ?_⟩
  have reports (k : Count) : d.tryAt x k = next y ↔
      standard y ∈ Nat.Partrec.Code.evaln (standard k) c (standard x) := by
    have e : standard (d.tryAt x k) = encode (Nat.Partrec.Code.evaln (standard k) c (standard x)) :=
      standard.apply_symm_apply _
    apply Iff.trans standard.injective.eq_iff.symm
    rw [e,standard_next]
    exact Encodable.encode_injective.eq_iff (b := some (standard y))
  rw [Nat.Partrec.Code.evaln_complete]
  constructor
  · exact fun ⟨k,e⟩ => ⟨_,(reports k).mp e⟩
  rintro ⟨k,e⟩
  exact ⟨standard.symm k,(reports _).mpr (by rwa [standard.apply_symm_apply])⟩

variable {g : Count → Count → Count}

theorem output₂ (a : Makes Simulate.Test (fun u => g u.1 u.2)) :
    Computable₂ (fun x k => standard (g (standard.symm x) (standard.symm k))) := by
  have t := output (a.after (fstCode.withOther sndCode))
  refine (t.comp (Primrec₂.natPair.comp Primrec.fst Primrec.snd).to_comp).of_eq ?_
  rintro ⟨x,k⟩
  let z := standard.symm (Nat.pair x k)
  have r := unpack z
  rw [show standard z = _ from standard.apply_symm_apply _,Nat.unpair_pair] at r
  have hx : firstPart z = standard.symm x :=
    standard.injective (r.1.trans (standard.apply_symm_apply _).symm)
  have hk : lastPart z = standard.symm k :=
    standard.injective (r.2.trans (standard.apply_symm_apply _).symm)
  change standard (g (firstPart z) (lastPart z)) = _
  rw [hx,hk]

def report (d : Certificate) (x k : ℕ) :=
  let i := standard.symm x
  let j := standard.symm k
  if d.accepts i j then some (standard (d.read i j)) else Option.none

theorem testable (d : Certificate) : Computable₂ (report d) := by
  apply Computable.encode_iff.mp
  apply (show Computable (fun v : ℕ × ℕ =>
    standard (d.tryAt (standard.symm v.1) (standard.symm v.2))) from output₂ d.program).of_eq
  rintro ⟨x,k⟩
  let i := standard.symm x
  let j := standard.symm k
  change standard (d.tryAt i j) = encode (if d.accepts i j then some (standard (d.read i j)) else Option.none)
  by_cases e : d.accepts i j = true
  · rw [ite_eq_left e,d.retrieves e,standard_next]
    rfl
  rw [ite_eq_right e,not_not.mp (mt d.accepts_iff.mpr e)]
  rfl

theorem report_at (d : Certificate) (x k y : Count) : standard y ∈ report d (standard x) (standard k)
    ↔ d.tryAt x k = next y := by
  simp only [report,standard.symm_apply_apply]
  constructor
  · intro h
    split at h
    · rename_i a
      have b := standard.injective (Option.some.inj (Option.mem_def.mp h))
      exact (d.retrieves a).trans (congrArg next b)
    exact (Option.not_mem_none _ h).elim
  intro e
  rw [ite_eq_left (d.gets e).1,(d.gets e).2]
  exact rfl

end ReasonProblem.Interpret.Recursive

namespace ReasonProblem.Interpret.Recursive
open Current Simulate

def runUntil (d : Certificate) (n : ℕ) := Nat.rfindOpt (report d n)

theorem can_run (d : Certificate) : Partrec (runUntil d) :=
  Partrec.rfindOpt (testable d)

theorem found (d : Certificate) (x y : Count)
    (h : standard y ∈ runUntil d (standard x)) : d.Reports x y := by
  obtain ⟨k,e⟩ := Nat.rfindOpt_spec h
  exact ⟨standard.symm k,(report_at _ _ _ _).mp (by rwa [standard.apply_symm_apply])⟩

theorem terminates (d : Certificate) (x y : Count) (h : d.Reports x y) :
    (runUntil d (standard x)).Dom := by
  obtain ⟨k,e⟩ := h
  exact Nat.rfindOpt_dom.mpr ⟨_,_,(report_at d x k y).mpr e⟩

theorem select_report (d : Certificate) (h : ∀ x, ∃ y, d.Reports x y) :
    ∃ f : ℕ → ℕ, Computable f ∧ ∀ x, d.Reports x (standard.symm (f (standard x))) := by
  have done (i : ℕ) : (runUntil d i).Dom := by
    obtain ⟨y,e⟩ := h (standard.symm i)
    simpa using terminates d _ y e
  let f := fun i => (runUntil d i).get (done i)
  have e (i : ℕ) : f i ∈ runUntil d i := Part.get_mem _
  exact ⟨f,(can_run d).of_eq_tot e,fun x =>
    found _ _ _ (by rw [standard.apply_symm_apply]; exact e _)⟩

theorem reads {d : Certificate} {f : ℕ →. ℕ} (a : Presents d f) : Partrec f := by
  apply (can_run d).of_eq
  intro n
  obtain ⟨x,rfl⟩ := standard.surjective n
  apply Part.ext
  intro m
  obtain ⟨y,rfl⟩ := standard.surjective m
  constructor
  · exact fun h => (a _ _).mp (found d x y h)
  intro h
  have t := terminates d x y ((a _ _).mpr h)
  have e := Part.get_mem t
  obtain ⟨z,g⟩ := standard.surjective ((runUntil d (standard x)).get t)
  rw [← g] at e
  have k := (a x z).mp (found d _ _ e)
  rwa [Part.mem_unique h k]

theorem exact_graph (f : ℕ →. ℕ) : Partrec f ↔ ∃ d, Presents d f :=
  ⟨writes,fun ⟨_,h⟩ => reads h⟩

theorem total_graph (f : ℕ → ℕ) : Computable f ↔
    ∃ d : Certificate, ∀ x y, d.Reports x y ↔ standard y = f (standard x) := by
  apply Iff.trans (exact_graph (fun i => Part.some (f i)))
  exact exists_congr fun _ => forall_congr' fun _ => forall_congr' fun _ =>
    iff_congr Iff.rfl Part.mem_some_iff

end ReasonProblem.Interpret.Recursive
