import Knowing.Bins

/-!
# Exact NOT budget, polynomial changes in circuit size

The tests can be chosen separately for every weighting. The circuit
obtained from them works on the entire domain at once. There is no
promise that both truth values occur.
-/

noncomputable section
namespace Knowing.Inversions.Dual
open Votes
open scoped Classical

variable {X : Type} {src : Set (Signal X)} {s b d : ℕ} {f : Signal X}

/-- A finite upper bound for the conversion to a circuit. -/
def size (s M d : ℕ) := 2*M*(3*budget s (rounds M d)+4)

def Circuit (src : Set (Signal X)) (s b : ℕ) (f : Signal X) :=
  ∃ t ≤ s, ∃ A, Code src t b A ∧ f ∈ A

def Pair (f : Signal X) := {v : X × X // f v.1 ∧ ¬f v.2}

instance [Fintype X] : Fintype (Pair f) := by unfold Pair; infer_instance

def Wins [Fintype X] (src : Set (Signal X)) (s M : ℕ) (f : Signal X) :=
  Duel src s M (fun v : Pair f => v.val.1) (fun v => v.val.2)

variable [Fintype X] (constants : ∀ p : Prop, (fun _ => p) ∈ src)
include constants

theorem forward (c : Circuit src s b f) : Wins src ((b+1)*(s+1)) (2^b) f := by
  obtain ⟨t,le,_,r,o⟩ := c
  have ok := necessary r o constants (fun v : Pair f => v.val.1) (fun v => v.val.2)
    (fun v => v.property.1) (fun v => v.property.2)
  intro W
  obtain ⟨g,h,a,k,v⟩ := ok W
  have e := Nat.mul_le_mul_left (b+1) (Nat.succ_le_succ le)
  exact ⟨g,h,a.weaken e,k.weaken e,v⟩

theorem reverse (bound : Fintype.card (Pair f) < 2^d) (ok : Wins src s (2^b) f) :
    Circuit src (size s (2^b) d) b f := by
  let M := 2^b
  have pos : 0 < M := Nat.pow_pos (by decide)
  obtain ⟨l,r,L,R,a,k,g⟩ := aggregate pos ok bound
  have h : Sorts (bin M r) f l := by
    apply inside
    rw [R]
    exact fun x y hx hy => g ⟨(x,y),hx,hy⟩
  have lp := counters _ constants a
  have rp := counters _ constants k
  rw [L] at lp
  rw [R] at rp
  let p := fun x => 2 * bin M r x + bit (f x)
  have upper (x : X) : p x < 2^(b+1) := by
    have lt := bin_range pos r x
    have := bit_le (f x)
    rw [pow_succ]
    unfold p M at *
    omega
  obtain ⟨t,A,c,u,out⟩ := parity_size p upper (fun j _ _ => read h lp rp j)
  have e : (fun x => p x % 2 = 1) = f := by
    funext x
    by_cases v : f x <;> simp [p,bit,v]
  rw [e] at out
  refine ⟨_,?_,A,u,out⟩
  unfold size
  rw [pow_succ] at c
  rw [mul_comm 2 (2^b),show ∀ y : ℕ, 3*y+4 = y+(y+y+1)+1+2 by intro; omega]
  exact (Nat.le_add_right _ _).trans c

end Knowing.Inversions.Dual
