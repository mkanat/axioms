import Knowing.GameSignals

/-! # Finite width and length thresholds imply a winning position -/

noncomputable section
namespace Knowing.WidthGame
open Finset Knowing.PrefixProof
open scoped Classical

variable {V S X : Type} {G : Game S} {k r q t w : ℕ}

/-- Project each input separately. Any assignment passing that one row's
test must make the projected clause true. The test uses the original game,
independent of any strategy for either player. -/
def Fits (σ : V → Bool ⊕ Signal S X k) (G : Game S) (g : X → Finset X)
    (root : X) (start : S) (c : PrefixProof.Clause V) :=
  ∃ u, ∀ a, Admissible G g root start u a → TrueAt (liftValue σ a) c

variable {root : Grid r q} {start : S} {σ : V → Bool ⊕ Signal S (Grid r q) k}
    {H pool : Finset (PrefixProof.Clause V)}

theorem local_cost [DecidableEq X] [Fintype X] {D : ℕ} {root : X}
    {σ : V → Bool ⊕ Signal S X k} {g : X → Finset X}
    (pos : 0 < D) (degree : ∀ x, (g x).card ≤ D) (away : ∀ x, root ∉ g x)
    (expand : ∀ U : Finset X, U.card ≤ 2*(D*w)+w → 4*U.card ≤ (U.biUnion g).card)
    (wide : 1 ≤ w)
    (project : ∀ c ∈ H, Fits σ G g root start c)
    (lose : ¬ Forced G start) (proof : ByTwo H pool ∅) :
    (∃ c ∈ pool, w ≤ c.card) ∧ 1 ≤ pool.card * (3/4:ℝ)^w := by
  let init : Safe G := ⟨start,lose⟩
  let R := board k D w g root init pos degree expand
  have all (x) : x ∈ R.rows := mem_univ _
  let m := pull σ (experiment (R:=R) root init all) (all root)
  have inputs (f) (c) (hc : c ∈ H) :
      Supported R (fun s => TrueAt (m.value f s) c) := by
    obtain ⟨u,ok⟩ := project c hc
    apply supported_input (S:={u.1}) (singleton_subset_iff.mpr (all _))
      (by rw [card_singleton]; exact wide)
    intro s legal
    exact ok _ (checked (start:=init) away u f s legal)
  let _ : Nonempty X := ⟨root⟩
  refine ⟨?_,length_bound m inputs proof⟩
  by_contra! small
  exact short_width m inputs small proof

theorem losing_cost (degree : 0 < r*q) (positive : 0 < q)
    (room : t*r*5 ≤ q) (budget : 2*(r*q*w)+w < t^r) (wide : 1 ≤ w)
    (project : ∀ c ∈ H, Fits σ G (options root) root start c)
    (lose : ¬ Forced G start) (proof : ByTwo H pool ∅) :
    (∃ c ∈ pool, w ≤ c.card) ∧ 1 ≤ pool.card * (3/4:ℝ)^w := by
  exact local_cost degree (fun x => card_erase_le.trans (moves_size x))
    (fun _ => notMem_erase _ _) (fun _ small => expands root positive room (small.trans_lt budget))
    wide project lose proof

theorem small_proof_wins {a : ℕ} (degree : 0 < r*q) (positive : 0 < q)
    (room : t*r*5 ≤ q) (budget : 2*(r*q*w)+w < t^r) (wide : 1 ≤ w)
    (project : ∀ c ∈ H, Fits σ G (options root) root start c)
    (proof : ByTwo H pool ∅)
    (cheap : (∀ c ∈ pool, c.card < w) ∨ (3*a < w ∧ pool.card ≤ 2^a)) :
    Forced G start := by
  by_contra lose
  obtain ⟨⟨c,hc,big⟩,many⟩ := losing_cost degree positive room budget wide project lose proof
  rcases cheap with narrow|⟨gap,length⟩
  · exact (narrow c hc).not_ge big
  · exact (threshold gap length).not_ge many

/-- An explicit choice of the numerical parameters for any dimension d+2. -/
def side (p d : ℕ) := 5*(d+2)*p

theorem family_wins {p d a : ℕ} (large : 10*(d+2)^2+1 < p)
    {root : Grid (d+2) (side p d)} {σ : V → Bool ⊕ Signal S (Grid (d+2) (side p d)) k}
    (project : ∀ c ∈ H, Fits σ G (options root) root start c)
    (proof : ByTwo H pool ∅)
    (cheap : (∀ c ∈ pool, c.card < p^d) ∨ (3*a < p^d ∧ pool.card ≤ 2^a)) :
    Forced G start := by
  have pos : 0 < p := by omega
  have enough : 2*((d+2)*side p d*p^d)+p^d < p^(d+2) := by
    calc
      _ ≤ ((10*(d+2)^2+1)*p)*p^d := by
        unfold side
        nlinarith [Nat.mul_le_mul_right (p^d) pos]
      _ < (p*p)*p^d := Nat.mul_lt_mul_of_pos_right
        (Nat.mul_lt_mul_of_pos_right large pos) (by positivity)
      _ = _ := by rw [pow_add]; ring
  exact small_proof_wins (by unfold side; positivity) (by unfold side; positivity)
    (by unfold side; exact le_of_eq (by ring)) enough (show 0 < p^d by positivity) project proof cheap

/-- A live root and a live successor with the next age force at least
one distinct row per clock value, independently of the game. -/
theorem clock_space [Fintype X] (age : X → Option (Fin (k+1)))
    (init : ∃ x, age x = some 0)
    (next : ∀ x i, age x = some i → ∃ y, age y = some (tick i)) :
    k+1 ≤ Fintype.card X := by
  have all (n : ℕ) (h : n < k+1) : ∃ x, age x = some (⟨n,h⟩ : Fin (k+1)) := by
    induction n with
    | zero => exact init
    | succ n ih =>
      obtain ⟨x,hx⟩ := ih (by omega)
      obtain ⟨y,hy⟩ := next _ _ hx
      refine ⟨y,hy.trans (congrArg some (Fin.ext ?_))⟩
      exact Nat.mod_eq_of_lt h
  have each (i : Fin (k+1)) : ∃ x, age x = some i := all i.val i.isLt
  choose row hr using each
  have inj : Function.Injective row := by
    intro i j e
    exact Option.some.inj ((hr i).symm.trans ((congrArg age e).trans (hr j)))
  simpa using Fintype.card_le_of_injective _ inj

end Knowing.WidthGame
