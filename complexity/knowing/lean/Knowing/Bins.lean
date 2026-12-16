import Knowing.Parity
import Knowing.Aggregate
import Knowing.Ballot

/-!
# An integer counter with exactly M available levels

Divide the count of votes against the input into M bins.
On each bin the count of votes for the input separates yes from no.
Both these counts use only monotone tests.
-/

noncomputable section
namespace Knowing.Inversions.Dual
open Votes
open scoped Classical

variable {X : Type} {src : Set (Signal X)} {s M : ℕ} {f : Signal X}

def bin (M : ℕ) (r : List (Signal X)) (x : X) :=
  M*((M-1)*votes r x) / ((M-1)*r.length+1)

theorem bin_range (p : 0 < M) (r : List (Signal X)) (x : X) : bin M r x < M := by
  apply (Nat.div_lt_iff_lt_mul (Nat.succ_pos _)).mpr
  exact Nat.mul_lt_mul_of_pos_left
    (Nat.lt_succ_of_le (Nat.mul_le_mul_left _ (limit r x))) p

def Sorts (z : X → ℕ) (f : Signal X) (l : List (Signal X)) :=
  ∀ x y, f x → ¬f y → z x = z y → votes l y < votes l x

theorem inside {l r : List (Signal X)}
    (gap : ∀ x y, f x → ¬f y → M*mark M l r y x + (M-1)*r.length < M*mark M l r x y) :
    Sorts (bin M r) f l := by
  intro x y hx hy e
  by_contra! le
  have k := Nat.mul_le_mul_left M (Nat.mul_le_mul_left M le)
  have g := gap x y hx hy
  unfold mark at g
  rw [mul_add,mul_add M (M*_)] at g
  let S := (M-1)*r.length
  let z := fun a => M*((M-1)*votes r a)
  have eq (a : X) : z a % (S+1) + (S+1) * bin M r a = z a := Nat.mod_add_div _ _
  have same := eq x
  rw [e] at same
  have := eq y
  have := Nat.mod_lt (z y) (show 0 < S+1 by omega)
  unfold z S at *
  omega

def Ready (src : Set (Signal X)) (s : ℕ) (l : List (Signal X)) :=
  ∀ j, Small src s (fun x => j ≤ votes l x)

theorem counters (l : List (Signal X)) (constants : ∀ p : Prop, (fun _ => p) ∈ src)
    (h : ∀ g ∈ l, Small src s g) : Ready src (budget s l.length) l := by
  obtain ⟨D,u,le,c,o⟩ := construct l constants h
  exact fun j => ⟨_,le,D,c,o j⟩

/-- Any upward closed predicate on vote counts is one of the available
thresholds. The extra threshold above the maximum is constant false. -/
theorem Ready.test {l : List (Signal X)} (ok : Ready src s l)
    (up : ∀ x y, votes l x ≤ votes l y → f x → f y) : Small src s f := by
  by_cases h : ∃ a, ∃ x, f x ∧ votes l x = a
  · obtain ⟨x,hx,e⟩ := Nat.find_spec h
    have same : f = fun y => Nat.find h ≤ votes l y := by
      funext y
      exact propext ⟨fun hy => Nat.find_min' h ⟨y,hy,rfl⟩,
        fun ge => up x y (e.trans_le ge) hx⟩
    rw [same]
    exact ok _
  have same : f = fun y => l.length + 1 ≤ votes l y := by
    funext y
    exact propext ⟨fun hy => (h ⟨_,y,hy,rfl⟩).elim,
      fun le => False.elim (by have := limit l y; omega)⟩
  rw [same]
  exact ok _

theorem Ready.bin {r : List (Signal X)} (ok : Ready src s r) (j : ℕ) :
    Small src s (fun x => j ≤ Dual.bin M r x) := by
  apply ok.test
  intro x y le v
  exact le_trans v (Nat.div_le_div_right (Nat.mul_le_mul_left M (Nat.mul_le_mul_left _ le)))

theorem read {l r : List (Signal X)} (h : Sorts (bin M r) f l)
    (a : Ready src s l) (b : Ready src s r) (j : ℕ) :
    Small src (s+(s+s+1)+1) (fun x => j ≤ 2 * bin M r x + bit (f x)) := by
  let i := j / 2
  by_cases even : j % 2 = 0
  · have same : (fun x => j ≤ 2 * bin M r x + bit (f x)) = (fun x => i ≤ bin M r x) := by
      funext x
      have := bit_le (f x)
      unfold i
      apply propext
      omega
    rw [same]
    exact (b.bin _).weaken (by omega)
  let good := fun x => ∃ y, f y ∧ bin M r y = i ∧ votes l y ≤ votes l x
  have yes : Small src s good := by
    apply a.test
    exact fun _ _ le ⟨y,v,e,d⟩ => ⟨y,v,e,d.trans le⟩
  have same : (fun x => j ≤ 2 * bin M r x + bit (f x)) =
      binaryGate false (fun x => i+1 ≤ bin M r x)
        (binaryGate true (fun x => i ≤ bin M r x) good) := by
    funext x
    simp only [binaryGate,Bool.false_eq_true,ite_false,ite_true]
    have eq : j = 2*i+1 := by unfold i; omega
    apply propext
    by_cases v : f x
    · simp only [bit,v,ite_true]
      have ok : bin M r x = i → good x := fun e => ⟨x,v,e,le_rfl⟩
      by_cases e : bin M r x = i
      · simp only [ok e,and_true]; omega
      omega
    simp only [bit,v,ite_false]
    have bad : good x → bin M r x ≠ i := by
      rintro ⟨y,w,d,le⟩ e
      exact (h y x w v (d.trans e.symm)).not_ge le
    by_cases e : good x
    · have := bad e; omega
    simp only [e,and_false,or_false]
    omega
  rw [same]
  exact composed (b.bin _) (composed (b.bin _) yes true) false

end Knowing.Inversions.Dual
