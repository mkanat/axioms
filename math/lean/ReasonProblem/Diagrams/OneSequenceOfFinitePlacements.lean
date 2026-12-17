import ReasonProblem.Diagrams.EveryFiniteRecordEventually

/-! At step n use all candidate proofs whose labels
precede n, and the bits at the addresses in that same range. Define a
weak comparison to hold in the limit if it holds from some step onward. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Approximate
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax SetProof Completion Revision

variable {s : Sign} {F : Axis s} {n : Count} {b c d : Sign} {a : Record}

def Eventually (P : Count → Prop) := ∃ k, ∀ n, k ≤ₙ n → P n

namespace Eventually
variable {P Q : Count → Prop}

theorem fromNow (h : ∀ n, P n) : Eventually P := ⟨zero,fun i _ => h i⟩

theorem beyond (k : Count) : Eventually (fun n => k ≤ₙ n) := ⟨k,fun _ => id⟩

theorem map (h : Eventually P) (t : ∀ n, P n → Q n) : Eventually Q :=
  let ⟨k,v⟩ := h
  ⟨k,fun i l => t i (v i l)⟩

theorem both (h : Eventually P) (t : Eventually Q) :
    Eventually (fun n => P n ∧ Q n) :=
  let ⟨k,v⟩ := h
  let ⟨l,w⟩ := t
  ⟨plus k l,fun n g => ⟨v n ((le_sum k l).chain g),w n ((le_sum_right k l).chain g)⟩⟩

theorem exampleAt (h : Eventually P) : ∃ n, P n :=
  let ⟨k,v⟩ := h
  ⟨k,v k (le_self k)⟩

theorem constant {p : Prop} (h : Eventually (fun n => P n ↔ p)) :
    Eventually P ↔ p :=
  ⟨fun g => let ⟨_,k,t⟩ := (h.both g).exampleAt
            k.mp t,fun t => h.map (fun _ e => e.mpr t)⟩

end Eventually

theorem covers (b : Sign) : Eventually (fun n => Grows b (requests n)) := by
  induction b with
  | tip => exact .fromNow (fun _ i h => (initially i h).elim)
  | fork i b _ ih =>
    apply (ih.both (.beyond (next i.label))).map
    rintro n ⟨u,v⟩ j l
    rcases Patterns.listed.mp l with rfl|k
    · exact ((addresses n).2 _).mpr v
    exact u j k

def trial (F : Axis s) (n : Count) := system F (requests n) n
def forecast (F : Axis s) : Row := fun u => Eventually (fun n => trial F n u)
def current (F : Axis s) (n : Count) := answers F (provisional (requests n))

theorem eachLawful (F : Axis s) (n : Count) : Lawful s (trial F n) :=
  (lawful F _ _).2

theorem late (F : Axis s) (p x y : Sign) :
    Eventually (fun n => Weak (current F n) p x y ↔ Weak (trial F n) p x y) :=
  (Eventually.beyond (Calculated.byThen p x y)).map fun _ l =>
    (Calculated.agrees F (follows _ _) l).2.1

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
