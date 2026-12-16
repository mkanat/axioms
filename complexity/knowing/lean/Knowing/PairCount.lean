import Knowing.CenterCap
import Knowing.LocalSample

/-! # Counting accepted pairs before and after masking -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {I J N X : Type} [Fintype J] [Fintype N] [Nonempty J]
    {σ : Equiv.Perm N} {a : J → Equiv.Perm N} {V : Test N} {u : ℕ} {γ : ℝ}
    {C : Finset (I → Bool)} {E : (I → Bool) → N → Bool}

def pairs (V : Test N) := (univ : Finset ((N → Bool) × (N → Bool))).filter
  fun e => V e.1 e.2

def good (C : Finset (I → Bool)) (V : Test I) :=
  C.filter (fun z => V z z)

def errors (C : Finset (I → Bool)) (V : Test I) :=
  (C ×ˢ C).filter fun e => e.1 ≠ e.2 ∧ V e.1 e.2

def embedded (V : Test N) (σ : Equiv.Perm N)
    (E : (I → Bool) → N → Bool) : Test I :=
  fun x y => V (E x) (move σ (E y))

def UniquelySpaced (C : Finset (I → Bool)) (E : (I → Bool) → N → Bool)
    (γ : ℝ) (u : ℕ) := ∀ x ∈ C, ∀ y ∈ C,
      (mismatch (E x) (E y) : ℝ) * (1-2*γ) ≤ 2*u → x = y

omit [Nonempty J] in
theorem count_correct [DecidableEq J] [Fintype X] [Nonempty N] {x y : X → N → Bool}
    (C : Finset (I → Bool)) (E : (I → Bool) → N → Bool)
    (compat : Compatible σ a) (inj : Function.Injective x)
    (ok : ∀ t, V (x t) (y t))
    (close : ∀ t, rate (move σ (x t)) (y t) ≤ γ)
    (bal : Fintype.card (J → X) ≤ 2 * (univ.filter (Balanced σ x y a u)).card) :
    C.card * Fintype.card (J → X) ≤
      2 * ∑ b, (good C (embedded (capped V σ a b γ u) σ E)).card := by
  let P z b := capped V σ a b γ u (E z) (move σ (E z))
  have each z : Fintype.card (J → X) ≤ 2 * (univ.filter (P z)).card := by
    refine bal.trans (Nat.mul_le_mul_left _ (card_le_card_of_injOn
      (fun r => setting a (x ∘ r) (E z)) ?_ (settings_inj inj a (E z)).injOn))
    intro r hr
    exact mem_filter.mpr ⟨mem_univ _,
      centered_yes (x ∘ r) (y ∘ r) (E z) compat (fun j => ok (r j))
        (fun j => close (r j)) (mem_filter.mp hr).2⟩
  have t := sum_le_sum (s:=C) fun z _ => each z
  rw [sum_const,smul_eq_mul,← mul_sum] at t
  simp only [good,card_filter] at t ⊢
  rw [sum_comm]
  exact t

omit [Fintype J] [Fintype N] [Nonempty J] in
private theorem recover_run (a : Equiv.Perm N) (b x : N → Bool) (i) :
    run a b x (a i) = xor (b i) (x i) := by simp [run,move,toggle]

omit [Fintype J] [Fintype N] [Nonempty J] in
private theorem undo_run (a : Equiv.Perm N) (x : N → Bool) :
    Function.Injective (fun b => run a b x) := by
  intro b c h
  funext i
  have z := congrFun h (a i)
  simpa [recover_run] using z

omit [Fintype J] [Fintype N] [Nonempty J] in
private theorem undo_second (a : Equiv.Perm N) (b : N → Bool) :
    Function.Injective (run a b) := by
  intro x y h
  funext i
  have z := congrFun h (a i)
  simpa [recover_run] using z

/-- Each bad edge together with its masks injects into a codeword
and J original admitted pairs. No bound on the size of a single list
is needed. -/
theorem count_incorrect [DecidableEq J] (V : Test N) (σ : Equiv.Perm N) (a : J → Equiv.Perm N)
    (sep : UniquelySpaced C E γ u) :
    ∑ b, (errors C (embedded (capped V σ a b γ u) σ E)).card ≤
       C.card * (pairs V).card^Fintype.card J := by
  let S b := errors C (embedded (capped V σ a b γ u) σ E)
  let A := (b : J → N → Bool) × ↥(S b)
  let z (t : A) := t.2.val.1
  let y (t : A) := t.2.val.2
  have pair (t : A) : z t ∈ C ∧ y t ∈ C := mem_product.mp (mem_filter.mp t.2.property).1
  have base (t : A) :
      ∃ w : J → N → Bool, Centered w (move σ (E (y t))) γ u ∧
        ∀ j, V (run (a j) (t.1 j) (E (z t))) (run (a j) (move σ (t.1 j)) (w j)) :=
    (mem_filter.mp t.2.property).2.2
  choose w center accept using base
  let f (t : A) : ↥C × (J → ↥(pairs V)) :=
    (⟨z t,(pair t).1⟩,fun j =>
      ⟨(run (a j) (t.1 j) (E (z t)),run (a j) (move σ (t.1 j)) (w t j)),
        mem_filter.mpr ⟨mem_univ _,accept t j⟩⟩)
  have inj : Function.Injective f := by
    intro t v h
    have xeq : z t = z v := congrArg (fun q => q.1.val) h
    have beq : t.1 = v.1 := by
      funext j
      have e : run (a j) (t.1 j) (E (z t)) = run (a j) (v.1 j) (E (z v)) :=
        congrArg (fun q => (q.2 j).val.1) h
      rw [xeq] at e
      exact undo_run _ _ e
    have weq : w t = w v := by
      funext j
      have e : run (a j) (move σ (t.1 j)) (w t j) = run (a j) (move σ (v.1 j)) (w v j) :=
        congrArg (fun q => (q.2 j).val.2) h
      rw [beq] at e
      exact undo_second _ _ e
    have first := center t
    rw [weq] at first
    have close := centers_close first (center v)
    have eq : mismatch (move σ (E (y t))) (move σ (E (y v))) =
        mismatch (E (y t)) (E (y v)) := by
      have zero (x : N → Bool) : toggle (fun _ => false) x = x := by funext i; simp [toggle]
      simpa only [zero] using same_distance σ (fun _ => false) (E (y t)) (E (y v))
    rw [eq] at close
    have yeq := sep _ (pair t).2 _ (pair v).2 close
    have same : t.2.val = v.2.val := Prod.ext xeq yeq
    cases t
    cases v
    simp only at beq same
    subst_vars
    congr 1
    exact Subtype.ext same
  simpa only [A,S,Fintype.card_sigma,Fintype.card_prod,Fintype.card_fun,Fintype.card_coe] using
    Fintype.card_le_of_injective f inj


theorem mem_errors {U : Test I} {e : (I → Bool) × (I → Bool)} :
    e ∈ errors C U ↔ (e.1 ∈ C ∧ e.2 ∈ C) ∧ e.1 ≠ e.2 ∧ U e.1 e.2 :=
  mem_filter.trans (and_congr_left fun _ => mem_product)

end Knowing.Routing
