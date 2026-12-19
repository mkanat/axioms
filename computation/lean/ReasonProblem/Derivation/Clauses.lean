import ReasonProblem.Rules.Arguments

/-! Positive rules on numeral descriptions. Row is only a way of
naming the fields of one numerical parameter. Every use of a field
must itself have an instruction. -/
namespace ReasonProblem.Derivation
open Current Quantity Selection Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {Row : Type} {read : Count → Row}

structure Entry (read : Count → Row) where
  item : Row → Count
  code : Makes .num (fun i => item (read i))

def fixed (x : Count) : Entry read := ⟨fun _ => x,value _ x⟩

def paired (x y : Entry read) : Entry read :=
  ⟨fun u => key (x.item u) (y.item u),couple x.code y.code⟩

inductive Rules (read : Count → Row) where
  | record (x : Entry read)
  | require (x : Entry read) (r : Rules read)
  | both (r s : Rules read)

namespace Rules
variable (u : Row) (d : Count)

def closed (p : Count → Prop) : Rules read → Prop
  | .record x => p (x.item u)
  | .require x r => p (x.item u) → closed p r
  | .both r s => closed p r ∧ closed p s

/-- Read premises in d. Accumulate conclusions in z. -/
def add : Rules read → Count → Count
  | .record x,z => Selection.insert (x.item u) z
  | .require x r,z => if member (x.item u) d then add r z else z
  | .both r s,z => add s (add r z)

theorem keep (r : Rules read) {x : Count} (z : Count) :
    member x z = true → member x (add u d r z) = true := by
  induction r generalizing z with
  | record a => exact fun h => (inserted _ _ _).mpr (.inr h)
  | require a r ih =>
    rw [add]; split
    · exact ih _
    exact id
  | both r s a b => exact fun h => b _ (a z h)

def Included (z : Count) (p : Count → Prop) := ∀ x, member x z = true → p x

theorem adds (r : Rules read) {p : Count → Prop} (h : Included d p) (g : r.closed u p)
    {z : Count} (e : Included z p) : Included (add u d r z) p := by
  induction r generalizing z with
  | record a =>
    exact fun x t => ((inserted _ _ _).mp t).elim (fun q => q.symm ▸ g) (e x)
  | require a r ih =>
    rw [add]
    split
    · exact ih (g (h _ (by assumption))) e
    exact e
  | both r s a b => exact b g.2 (a g.1 e)

variable {k : Kind} {a b : Value k → Count}

def compute (i : Makes k a) (t : Makes k b) :
    (r : Rules read) → {c : Value k → Count} → Makes k c →
    Makes k (fun x => add (read (a x)) (b x) r (c x))
  | .record e,_,z => adjoin (e.code.after i) z
  | .require e r,_,z => conditional (inspect (e.code.after i) t) (compute i t r z) z
  | .both r s,_,z => compute i t s (compute i t r z)

end Rules
end ReasonProblem.Derivation
