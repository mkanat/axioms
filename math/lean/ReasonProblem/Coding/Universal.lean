import ReasonProblem.Coding.Derive
import ReasonProblem.Coding.Valid

/-! One arithmetic formula describes every execution on numeral
inputs. Its specialization to any written program is exact. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Simulate Selection
namespace Execution

theorem outputs (p : Code .num .num) (x y : Count) :
    Appears (write p) x y ↔ eval p x = y :=
  ⟨fun h => unique (present _ _) h,fun h => h ▸ present p x⟩

/-- Three free numeral roles. Newest is output, then input, then program. -/
def universal : States (fun ρ : Env (Option (Option (Option Empty))) =>
    Appears (here (outer (outer ρ))) (here (outer ρ)) (here ρ)) :=
  description Names.last.up.up Names.last.up Names.last

theorem exact (p : Code .num .num) (x y : Count) :
    Claim.trueAt noRoles (bind (bind (bind absent (write p)) x) y) universal.text ↔
      eval p x = y :=
  (universal.exactAt _).trans (outputs p x y)

end Execution

namespace Names
variable {V : Type}

/-- We describe the writing recursively, to avoid expanding a
possibly enormous numerical label as a row of step symbols. -/
def label : {s t : Kind} → (p : Code s t) → Names (fun _ : Env V => write p)
  | _,_,.use => (value Tag.take).couple base
  | _,_,.base => (value Tag.base).couple base
  | _,_,.step p => (value Tag.step).couple (label p)
  | _,_,.skip => (value Tag.skip).couple base
  | _,_,.thenDo p q => (value Tag.thenDo).couple ((label p).couple (label q))
  | _,_,.pair p q => (value Tag.pair).couple ((label p).couple (label q))
  | _,_,.left => (value Tag.left).couple base
  | _,_,.right => (value Tag.right).couple base
  | _,_,.first p => (value Tag.first).couple (label p)
  | _,_,.second p => (value Tag.second).couple (label p)
  | _,_,.branch p q r =>
    (value Tag.branch).couple ((label p).couple ((label q).couple (label r)))
  | _,_,.keep p => (value Tag.keep).couple (label p)
  | _,_,.fill p q => (value Tag.fill).couple ((label p).couple (label q))
  | _,_,.repeatOn p q r =>
    (value Tag.repeatOn).couple ((label p).couple ((label q).couple (label r)))

def program (p : Code .num .num) : Numeric (eval p) :=
  fun a => ⟨(Execution.description (label p) a.up last).byIff fun _ => Execution.outputs p _ _⟩

def compiled {f : Count → Count} (p : Instructions.Makes .num f) : Numeric f := by
  intro V g a
  constructor
  apply (program p.code a).graph.byIff
  intro ρ
  have e : eval p.code (g (outer ρ)) = f (g (outer ρ)) := p.ok _
  exact ⟨fun t => e.symm.trans t,fun t => e.trans t⟩

end Names

end ReasonProblem.Describe
