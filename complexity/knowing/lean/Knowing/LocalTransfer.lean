import Knowing.WeakAdvantage
import Knowing.RealTable

/-! # Transferring the estimate through a projection and randomizing the circuit -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
open Knowing.Packing.Split Matching
variable {Ω : Type} {k n N l s t : ℕ} {p q : ℝ}
    {B : Set (Signal Ω)} {u f : Signal Ω} {valid : Ω → Prop}

/-- A size upper bound. The source bits, gates and threshold may all depend on the circuit. -/
def test (B : Set (Signal Ω)) (k s : ℕ) (u : Signal Ω) :=
  ∃ m a : ℕ, a ≤ s ∧ ∃ b : Fin m → Signal Ω, (∀ i, b i ∈ B) ∧
    ∃ C : MonotoneRealCircuit k m a, ∃ τ : ℝ, ∀ x, u x ↔ τ ≤ C.eval (univ.filter fun i => b i x)

def solvesOn (B : Set (Signal Ω)) (valid : Ω → Prop) (f : Signal Ω) (k s : ℕ) (p q : ℝ) :=
  ∃ R : Draw (Signal Ω), (∀ z, test B k s (R.val z)) ∧
    ∀ x, valid x → (f x → p ≤ R.ev (fun g => ind (g x))) ∧
      (¬f x → R.ev (fun g => ind (g x)) ≤ q)

theorem exact_random (run : test B k s u) (ok : ∀ x, valid x → (u x ↔ f x)) :
    solvesOn B valid f k s 1 0 := by
  let R : Draw (Signal Ω) := ⟨Unit,univ,fun _ => 1,by simp,by simp,fun _ => u⟩
  refine ⟨R,fun _ => run,fun x h => ?_⟩
  have val : R.ev (fun g => ind (g x)) = ind (u x) := by simp [R,Draw.ev]
  rw [val,ok _ h]
  exact ⟨fun t => (ind_true t).symm.le,fun t => (ind_false t).le⟩

theorem advantage_test (big : 10 ≤ l) (tp : 0 < t) (h : Capacity l k t)
    {r : Table l → Ω} (proj : project (bits (hrN 2 l)) B r) (run : test B k s u) :
    (2:ℝ)^t * ((positive l).ev (fun x => ind (u (r x))) -
      (negative l).ev (fun x => ind (u (r x)))) ≤ 3*s+2 := by
  obtain ⟨m,a,le,b,old,C,τ,eq⟩ := run
  obtain ⟨z,wiring⟩ := Rewire.realize (fun i => b i ∘ r) (fun i => proj _ (old i))
  let D := Rewire.pull C z
  let g x := τ ≤ D.eval x
  have same (x) : u (r x) ↔ g x := by
    unfold g D
    rw [Rewire.equal,wiring]
    exact eq _
  simp_rw [same]
  have raw : (2:ℝ)^t*((positive l).ev (fun x => ind (g x)) -
      (noise l).ev (fun x => ind (g x))) ≤ 3*a+1 := weak_table big tp h D τ
  have c := clean_gap (g:=g) big
  have pay : (2:ℝ)^t * ((4:ℝ)^l)⁻¹ ≤ 1 := by
    rw [← div_eq_mul_inv,div_le_one (by positivity)]
    have := h.width (by omega)
    exact (pow_le_pow_left₀ (by norm_num) (by norm_num : (2:ℝ) ≤ 4) _).trans
      (pow_le_pow_right₀ (by norm_num) (by omega))
  linarith only [raw,pay,mul_le_mul_of_nonneg_left c (by positivity : 0 ≤ (2:ℝ)^t),
    (show (a:ℝ) ≤ s by exact_mod_cast le)]

set_option maxHeartbeats 800000 in
theorem transfer (big : 10 ≤ l) (tp : 0 < t) (h : Capacity l k t)
    {r : Table l → Ω} (proj : project (bits (hrN 2 l)) B r) (allowed : ∀ x, valid (r x))
    (ok : ∀ x, f (r x) ↔ Hard l x) (solve : solvesOn B valid f k s p q) :
    (2:ℝ)^t * (p-q) ≤ 3*s+2 := by
  obtain ⟨R,tests,win⟩ := solve
  let v x := R.ev (fun u => ind (u (r x)))
  have yes : p ≤ (positive l).ev v :=
    Draw.lower _ fun i => (win _ (allowed _)).1 ((ok _).mpr (yes_table (l:=l) big i))
  have no : (negative l).ev v ≤ q :=
    Draw.upper _ fun i => (win _ (allowed _)).2 (mt (ok _).mp (no_table (l:=l) i))
  rw [mul_comm,← le_div_iff₀ (by positivity)]
  apply (sub_le_sub yes no).trans
  let funs := fun x (u : Signal Ω) => ind (u (r x))
  change (positive l).ev (fun x => R.ev (funs x)) - (negative l).ev (fun x => R.ev (funs x)) ≤ _
  rw [Draw.commute (positive l) R funs,Draw.commute (negative l) R funs,← Draw.sub]
  apply Draw.upper
  intro i
  rw [le_div_iff₀ (by positivity),mul_comm]
  exact advantage_test big tp h proj (tests i)

def onTable (l k s : ℕ) (p q : ℝ) :=
  solvesOn (bits (hrN 2 l)) (fun _ => True) (Hard l) k s p q

def onClique (N n k s : ℕ) (p q : ℝ) :=
  solvesOn (inputs (Fin N)) simple (clique n) k s p q

theorem table_gap (big : 10 ≤ l) (tp : 0 < t) (h : Capacity l k t) (solve : onTable l k s p q) :
    (2:ℝ)^t * (p-q) ≤ 3*s+2 :=
  transfer big tp h (r:=id) (fun _ h => h) (fun _ => trivial) (fun _ => Iff.rfl) solve

theorem graph_gap (big : 10 ≤ l) (tp : 0 < t) (h : Capacity l k t)
    (roles : needed l ≤ n) (room : space l 1 ≤ N-n) (le : n ≤ N) (solve : onClique N n k s p q) :
    (2:ℝ)^t * (p-q) ≤ 3*s+2 := by
  obtain ⟨_,proj,allowed,ok⟩ := single_graph big roles room le
  exact transfer big tp h proj allowed ok solve

end Knowing.Packing.Local
