import Knowing.NarrowList

/-!
# A single padded parallel query problem

The tape is a list of bit strings. The first string serves only as
padding. Decoding is total. No assumption on the growth of the allowance
is used by the decoder or the definition of the oracle class.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Finset
open scoped Classical

def FPparallelUpTo (g : ℕ → ℕ) : Set BinaryFunction :=
  {f | ∃ D ∈ NP, ∃ q : Word → List Word, Rows raw q ∧
    (∀ x, (q x).length ≤ g x.length) ∧ ∃ post : Processor, Point raw post ∧
    ∀ x, f x = post x ((q x).map D)}

def SuperLog (g : ℕ → ℕ) :=
  ∀ c : ℕ, ∃ N : ℕ, ∀ m, N ≤ m → c * logWidth m ≤ g m

namespace Padded

def tape (p : ℕ) (q : List Word) := encodeBitChunks (unary p :: q)

theorem time {I : Type} {e : I → Word} {p : I → ℕ} {r : I → ℕ}
    {q : ∀ i, Requests (r i)} (u : E e p) (a : E e r) (b : E e q) :
    E e (fun i => tape (p i) (List.ofFn (q i))) := by
  have l := tab (f:=q) a ((b.ix _).apply (atIndex _ _))
  exact (u.write.singleton.append l).chunks

theorem length_le {n p c r : ℕ} (np : n ≤ p) (cp : c ≤ p)
    (size : r ≤ c * logWidth p) {q : Requests r} (ok : ∀ j, (q j).length ≤ n) :
    p ≤ (tape p (List.ofFn q)).length ∧ (tape p (List.ofFn q)).length + 2 ≤ (p+2)^5 := by
  have rows := pack_le (List.ofFn q) p (fun x mem => by
    obtain ⟨j,rfl⟩ := List.mem_ofFn.mp mem
    exact (ok j).trans np)
  simp only [List.length_ofFn,Fast.pack,show (put : Word → Word) = id from rfl,List.map_id] at rows
  have rbound := size.trans (Nat.mul_le_mul cp (clog_le (p+2)))
  have body := rows.trans (Nat.mul_le_mul_right (2*p+2) rbound)
  unfold tape
  rw [length_encodeBitChunks_cons,length_unary]
  exact ⟨by omega,by nlinarith [Nat.zero_le (p^5),Nat.zero_le (p^4),Nat.zero_le (p^3)]⟩

variable {D : Word → Bool} {g : ℕ → ℕ}

def Listed (g : ℕ → ℕ) (D : Word → Bool) :=
  ∃ L : Word → Finset Word, E raw L ∧ ∀ p q,
    q.length ≤ g (tape p q).length → q.map D ∈ L (tape p q)

theorem listed (fast : E unary g) (inclusion : FPparallelUpTo g ⊆ FPlog) (a : D ∈ NP) :
    Listed g D := by
  obtain ⟨read,clock,good⟩ := totalRows
  let q := fun w : Word => ((read w).drop 1).take (g w.length)
  have t : Rows raw q := (clock.drop (fixed 1)).take (fast.pull _ (input raw).length.write)
  have ask : (fun w => (q w).map D) ∈ FPparallelUpTo g :=
    ⟨D,a,_,t,fun w => by simp [q],fun _ b => b,inner raw (fun _ => Word),fun _ => rfl⟩
  obtain ⟨L,cost,covers⟩ := adaptive_list (inclusion ask)
  refine ⟨L,cost,fun p l le => ?_⟩
  have eq : q (tape p l) = l := by
    unfold q tape
    rw [good]
    exact List.take_of_length_le le
  simpa only [eq] using covers (tape p l)

end Padded
end Knowing
