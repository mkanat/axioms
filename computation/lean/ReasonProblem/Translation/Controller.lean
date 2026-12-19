import ReasonProblem.Translation.Certificates
import ReasonProblem.Storage.LineComparison

/-! Both directions for a single literal controller on the current
three individuals. This file is imported only for the comparison. -/
namespace ReasonProblem.Implementation
open ReasonSpace ReasonComputation Current Machine Simulate
open Interpret.Recursive (writes can_run terminates runUntil)

/-- All words ending an execution are accounted for, even when no
output is specified. -/
def Gives (t : ReasonComputation.Program) (p : ℕ) (r : Count → Count → Prop) :=
  ∀ {I : Type} [Fintype I] (s : Paper.Laws I) (a b c : I),
    a ≠ b → a ≠ c → b ≠ c → ∀ x,
    (∀ y, (∃ d, RunTo s a b c (compile t) (input t p (standard x)) d ∧
      Table.Represents a b d (Machine.store (output t (standard y)))) ↔ r x y) ∧
    (∀ d, RunTo s a b c (compile t) (input t p (standard x)) d →
      ∃ y, r x y ∧ Table.Represents a b d (Machine.store (output t (standard y))))

def Functional (r : Count → Count → Prop) :=
  ∀ x y z, r x y → r x z → y = z

def Presented (r : Count → Count → Prop) :=
  ∃ d : Certificate, ∀ x y, d.Reports x y ↔ r x y

variable {t : ReasonComputation.Program} {r : Count → Count → Prop} {p : ℕ}

theorem unique {f : ℕ →. ℕ} (h : ∀ x y, standard y ∈ f (standard x) ↔ r x y) :
    Functional r :=
  fun x y z a b => standard.injective (Part.mem_unique ((h x y).mpr a) ((h x z).mpr b))

theorem run_iff (e : Interprets t) :
    Gives t p r ↔ ∀ x y, standard y ∈ interpret p (standard x) ↔ r x y := by
  constructor
  · intro h x y
    let s := (FirstSuccess.exampleAt 0).val
    have k := (h s 0 1 2 (by decide) (by decide) (by decide) x).1 y
    rw [exact_run s (by decide) (by decide) (by decide),execute e] at k
    exact Iff.trans ⟨fun a => ⟨_,a,rfl⟩,
      fun ⟨_,a,b⟩ => output_injective t b ▸ a⟩ k
  intro h I inst s a b c ab ac bc x
  constructor
  · intro y
    rw [exact_run s ab ac bc,execute e]
    exact Iff.trans ⟨fun ⟨_,a,b⟩ => output_injective t b ▸ a,fun a => ⟨_,a,rfl⟩⟩ (h x y)
  intro d k
  obtain ⟨w,u,v⟩ := final_row s ab ac bc k
  obtain ⟨m,g,rfl⟩ := (execute e _ _ _).mp u
  obtain ⟨y,rfl⟩ := standard.surjective m
  exact ⟨y,(h x y).mp g,v⟩

theorem describe (e : Interprets t) (g : Gives t p r) : Functional r ∧ Presented r := by
  have h := (run_iff e).mp g
  have k : Partrec (interpret p) := interpreter.comp (Computable.const p) Computable.id
  obtain ⟨d,u⟩ := writes k
  exact ⟨unique h,d,fun x y => (u x y).trans (h x y)⟩

theorem implement (e : Interprets t) (a : Functional r) (b : Presented r) :
    ∃ p, Gives t p r := by
  obtain ⟨d,h⟩ := b
  obtain ⟨c,k⟩ := Nat.Partrec.Code.exists_code.mp (Partrec.nat_iff.mp (can_run d))
  refine ⟨Encodable.encode c,(run_iff e).mpr ?_⟩
  intro x y
  rw [interpret,Denumerable.ofNat_encode,k]
  constructor
  · exact fun g => (h x y).mp (Interpret.Recursive.found d _ _ g)
  intro g
  have u := terminates d x y ((h x y).mpr g)
  have j := Part.get_mem u
  obtain ⟨z,m⟩ := standard.surjective ((runUntil d (standard x)).get u)
  rw [← m] at j
  have v := (h x z).mp (Interpret.Recursive.found d _ _ j)
  rwa [a x y z g v]

theorem exact : ∃ t, ∀ r : Count → Count → Prop,
    (∃ p, Gives t p r) ↔ Functional r ∧ Presented r := by
  obtain ⟨t,h⟩ := fixed_table
  exact ⟨t,fun _ => ⟨fun ⟨_,g⟩ => describe h g,fun ⟨a,b⟩ => implement h a b⟩⟩

end ReasonProblem.Implementation

namespace ReasonProblem.Implementation
open Current Script Simulate Quantity Arithmetic Instructions

theorem direct (p : Code .num .num) : Presented (fun x y => y = eval p x) := by
  let d : Certificate := ⟨fun x _ => next (eval p x),more ((written p).extend .num)⟩
  exact ⟨d,fun x y =>
    ⟨fun ⟨k,e⟩ => (cancel (x := eval p x) e).symm,
      fun h => ⟨zero,congrArg next h.symm⟩⟩⟩

theorem all_programs : ∃ t, ∀ p : Code .num .num,
    ∃ i, Gives t i (fun x y => y = eval p x) := by
  obtain ⟨t,h⟩ := Implementation.exact
  exact ⟨t,fun p => (h _).mpr ⟨fun _ _ _ a b => a.trans b.symm,direct p⟩⟩

end ReasonProblem.Implementation
