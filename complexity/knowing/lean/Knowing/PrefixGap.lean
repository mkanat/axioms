import Knowing.PointerClauses

/-! # A finite refutation length bound for the prefix formula and its substitutions -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

variable {X V W : Type} [DecidableEq X] {R : Layout X Bits} {root : ↥R.rows}
    {menu : Finset ℕ} {enabled : ℕ → Bool} {F : ℕ → Clause ℕ}

/-- Every allowed input clause is listed here. The lower bound also
applies to any subfamily of these clauses. -/
inductive Template (root : ↥R.rows) (menu : Finset ℕ) (enabled : ℕ → Bool)
    (F : ℕ → Clause ℕ) : Clause (Wire R) → Prop
  | start : Template root menu enabled F {(.active (root,false),true)}
  | switch (j : ℕ) : Template root menu enabled F {(.control j,enabled j)}
  | pair (u : Site R) (i : ℕ) (sign : Bool) :
    Template root menu enabled F
      {(.active u,false),(indicator u i false,sign),(indicator u i true,sign)}
  | choose (u : Site R) (k : Kind) (tail : Option (Finset (Item X))) (T : Finset (Piece X))
    (cover : Covers menu u k tail T) :
    Template root menu enabled F (demand u k tail T)
  | child (u v : Site R) (b : Bool) :
    Template root menu enabled F {(.active u,false),(pointer u b v,false),(.active v,true)}
  | next (u v : Site R) (b : Bool) :
    Template root menu enabled F {(.active u,false),(pointer u b v,false),
      (indicator v (R.rank u.1.val) (!b),false)}
  | inheritBit (u v : Site R) (b c : Bool) (i : ℕ) (lt : i < R.rank u.1.val) :
    Template root menu enabled F
      {(pointer u b v,false),(indicator v i c,false),(indicator u i c,true)}
  | allowed (u : Site R) (j : ℕ) :
    Template root menu enabled F {(.active u,false),(tip u j,false),(.control j,true)}
  | forced (u : Site R) (i j : ℕ) (b : Bool) (mem : (i,b) ∈ F j) :
    Template root menu enabled F {(tip u j,false),(indicator u i (!b),true)}

theorem Template.valid {c} (h : Template root menu enabled F c)
    (wide : 1 ≤ R.w) (writes : Writes R) (e : Rejection menu enabled F) : Valid root e c := by
  cases h with
  | start => exact root_valid e
  | switch j => exact control_valid e j
  | pair u i b => exact pair_valid e u i b wide
  | choose _ _ _ _ cover => exact demand_valid e wide cover
  | child u v b => exact child_valid e u v b wide
  | next u v b => exact append_valid e u v b wide writes
  | inheritBit u v b c _ lt => exact inherit_valid e u v b c lt wide writes
  | allowed u j => exact enabled_valid e u j wide
  | forced u _ _ _ h => exact leaf_valid e u h wide

def liftValue (σ : V → Bool ⊕ W) (a : W → Bool) (v : V) :=
  Sum.elim id a (σ v)

/-- The original variable, all of its occurrence copies and any constants
can be handled before taking the random restriction. -/
def pull {L : Type} {R : Layout X L} (σ : V → Bool ⊕ W) (m : Test R W) (inside : m.root ∈ R.rows) : Test R V where
  root := m.root
  owner x := Sum.elim (fun _ => m.root) m.owner (σ x)
  value f s := liftValue σ (m.value f s)
  inside x := by
    cases σ x with
    | inl => exact inside
    | inr w => exact m.inside w
  reads f s t v h := by
    unfold liftValue
    cases e : σ v with
    | inl => rfl
    | inr w =>
      rw [e] at h
      exact m.reads f s t w h
  hit v ne b := by
    unfold liftValue
    cases e : σ v with
    | inl =>
      rw [e] at ne
      exact (ne rfl).elim
    | inr w =>
      rw [e] at ne
      exact m.hit w ne b

def Projects (σ : V → Bool ⊕ Wire R) (root : ↥R.rows)
    (menu : Finset ℕ) (enabled : ℕ → Bool) (F : ℕ → Clause ℕ) (c : Clause V) :=
  (∀ a, TrueAt (liftValue σ a) c) ∨
  ∃ d, Template root menu enabled F d ∧ ∀ a, TrueAt a d → TrueAt (liftValue σ a) c

theorem projected_inputs {σ : V → Bool ⊕ Wire R} {H : Finset (Clause V)}
    (wide : 1 ≤ R.w) (writes : Writes R)
    (project : ∀ c ∈ H, Projects σ root menu enabled F c)
    (e : Rejection menu enabled F) :
    ∀ f, ∀ c ∈ H, Supported R
      (fun s => TrueAt ((pull σ (wireTest root e) root.property).value f s) c) := by
  intro f c hc
  rcases project c hc with h|⟨d,hd,step⟩
  · exact supported_input (empty_subset _) (by simp) (fun s _ => h (readWire root e f s))
  obtain ⟨C,sub,size,ok⟩ := hd.valid wide writes e f
  exact ⟨C,sub,size,fun s legal => step _ (ok s legal)⟩

/-- Given an arbitrary two-premise semantic proof, count only distinct
derived clauses. No bound on inference computation or reuse is imposed. -/
theorem prefix_length [Fintype X] {σ : V → Bool ⊕ Wire R} {H pool : Finset (Clause V)}
    (wide : 1 ≤ R.w) (writes : Writes R)
    (project : ∀ c ∈ H, Projects σ root menu enabled F c)
    (unsat : ¬ Possible menu enabled F) (proof : ByTwo H pool ∅) :
    1 ≤ pool.card * (3/4:ℝ)^R.w := by
  let e := rejection unsat
  let m := pull σ (wireTest root e) root.property
  let _ : Nonempty X := ⟨root.val⟩
  exact length_bound m (projected_inputs wide writes project e) proof

theorem grid_writes {p r q t w : ℕ} {degree positive room budget} :
    Writes (gridLayout p r q t w degree positive room budget) := fun _ _ _ => rfl

end Knowing.PrefixProof
