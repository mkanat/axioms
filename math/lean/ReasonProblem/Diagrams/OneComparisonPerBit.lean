import ReasonProblem.Diagrams.ComputingTheSecondaryReply

/-! Using the finite calculation in place of the secondary question
leaves one comparison per position up to and including the requested bit. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace Calculated
open Quantity CollectionOrderSyntax

variable {s : Sign} (F : Axis s) {r : Row}

def scan (n : Count) : Count → Window → Tree :=
  Attach.iterate (fun _ d => Tree.test F d Tree.out)
    (fun t m d => Tree.test F d (fun b => t (next m) (update F m d b))) n

def lookup (u : Sign) := scan F u.label zero (.start F)

theorem depth : ∀ n m d, Window.Ready F d → Tree.Legal s (scan F n m d) (next n) := by
  apply Attach.every
  · exact fun _ _ a => Tree.permitted (t := Tree.out) a fun _ => .out
  intro n h m d a
  exact Tree.permitted (t := fun b => scan F n (next m) (update F m d b)) a
    fun b => h _ _ (a.advance b _)

theorem legal (u : Sign) : Tree.Legal s (lookup F u) (next u.label) :=
  depth F _ _ _ (Window.beginAt F)

theorem suffix (g : Splits r) : ∀ n, ∀ {m d u}, Stage F r m d →
    u.label = plus n m → ∃ b, Signals (r u) b ∧ Tree.Gives (answers F r) b (scan F n m d) := by
  apply Attach.every
  · intro _ _ _ h a
    obtain ⟨b,_,k,l,_⟩ := h.replies g a
    exact ⟨b,k,Tree.follow (t := Tree.out) l rfl⟩
  intro n ih m d u h a
  obtain ⟨b,_,t,l,_⟩ := h.replies g (atWriting m)
  have v := h.step (moves F m d b t)
  obtain ⟨z,j,w⟩ := ih v (a.trans (Arithmetic.move m n).symm)
  exact ⟨z,j,Tree.follow (t := fun b => scan F n (next m) (update F m d b)) l w⟩

theorem retrieves (g : Splits r) (u : Sign) :
    ∃ b, Signals (r u) b ∧ Tree.Gives (answers F r) b (lookup F u) :=
  suffix F g u.label Stage.base (Arithmetic.end_plus _).symm

theorem consult (g : Splits r) (u : Sign) :
    Tree.Gives (answers F r) true (lookup F u) ↔ Consult F (answers F r) u := by
  obtain ⟨b,a,k⟩ := retrieves F g u
  apply Iff.trans _ (reads F g u).symm
  exact ⟨fun t => a.mp (Tree.unique _ k t),fun h => by cases a.mpr h; exact k⟩

end Calculated

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
