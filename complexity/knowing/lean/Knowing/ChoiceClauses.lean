import Knowing.PrefixWires

/-! # Activation and the clauses that require a choice -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

variable {V : Type}
theorem truth_insert [DecidableEq V] {v : V → Bool} {x : V} {b : Bool} {C : Clause V} :
    TrueAt v (insert (x,b) C) ↔ v x = b ∨ TrueAt v C := by
  simp [TrueAt]

theorem truth_singleton {v : V → Bool} {x : V} {b : Bool} :
    TrueAt v {(x,b)} ↔ v x = b := by simp [TrueAt]

variable {X : Type} [DecidableEq X] {R : Layout X Bits} {root : ↥R.rows}
    {menu : Finset ℕ} {enabled : ℕ → Bool} {F : ℕ → Clause ℕ}

def Valid (root : ↥R.rows) (e : Rejection menu enabled F) (c : Clause (Wire R)) :=
  ∀ f, Supported R (fun s => TrueAt (readWire root e f s) c)

variable (e : Rejection menu enabled F)

theorem at_site {u : Site R} {c : Clause (Wire R)} (wide : 1 ≤ R.w)
    (h : ∀ f s, Legal R.g R.go {u.1.val} s → TrueAt (readWire root e f s) c) :
    Valid root e c := by
  intro f
  exact supported_input (singleton_subset_iff.mpr u.1.property)
    (by simpa using wide) (h f)

def guard (u : Site R) (k : Kind) : Option (Finset (Item X)) → Wire R
  | none => .active u
  | some S => .data u (.pick k S true)

abbrev Piece (X : Type) := Finset (Item X) × Bool

def ask (u : Site R) (k : Kind) (p : Piece X) : Wire R :=
  .data u (.pick k p.1 p.2)

def demand (u : Site R) (k : Kind) (remaining : Option (Finset (Item X)))
    (T : Finset (Piece X)) : Clause (Wire R) :=
  insert (guard u k remaining,false) (T.image (fun p => (ask u k p,true)))

def Covers (menu : Finset ℕ) (u : Site R) (k : Kind)
    (remaining : Option (Finset (Item X))) (T : Finset (Piece X)) :=
  T.Nonempty ∧ ∀ a ∈ remaining.getD (whole menu u k), ∃ p ∈ T, a ∈ p.1

/-- The first clause has an activation guard. Later guards are suffix
flags. A singleton positive piece is a choice bit, the other a suffix. -/
theorem demand_valid {u : Site R} {k : Kind} {remaining : Option (Finset (Item X))}
    {T : Finset (Piece X)} (wide : 1 ≤ R.w) (h : Covers menu u k remaining T) :
    Valid root e (demand u k remaining T) := by
  apply at_site e (u:=u) wide
  intro f s legal
  rw [demand,truth_insert]
  by_cases off : readWire root e f s (guard u k remaining) = false
  · exact .inl off
  right
  have on : readWire root e f s (guard u k remaining) = true := by
    cases v : readWire root e f s (guard u k remaining) <;> simp_all only [not_true_eq_false]
  have yes : ∃ p ∈ T, readWire root e f s (ask u k p) = true := by
    by_cases active : activeAt root f u = true
    · have member : target e f (s u.1.val) k ∈ remaining.getD (whole menu u k) := by
        cases remaining with
        | none => exact target_in e f legal k
        | some S => simpa [guard,readWire,active,answer] using on
      obtain ⟨p,hp,hit⟩ := h.2 _ member
      exact ⟨p,hp,by simp [ask,readWire,active,answer,hit]⟩
    obtain ⟨p,hp⟩ := h.1
    refine ⟨p,hp,?_⟩
    cases remaining <;> simp [guard,ask,readWire,active] at on ⊢
    exact on
  obtain ⟨p,hp,hp'⟩ := yes
  exact ⟨(ask u k p,true),mem_image.mpr ⟨p,hp,rfl⟩,hp'⟩

theorem root_valid : Valid root e {(.active (root,false),true)} := by
  intro f
  exact supported_input (empty_subset _) (by simp) (fun s _ => by
    simp [truth_singleton,readWire,activeAt])

theorem control_valid (j : ℕ) : Valid root e {(.control j,enabled j)} := by
  intro f
  exact supported_input (empty_subset _) (by simp) (fun s _ => truth_singleton.mpr rfl)

def indicator (u : Site R) (i : ℕ) (b : Bool) : Wire R := .data u (.bit i b)

theorem pair_valid (u : Site R) (i : ℕ) (sign : Bool) (wide : 1 ≤ R.w) :
    Valid root e {(.active u,false),(indicator u i false,sign),(indicator u i true,sign)} := by
  apply at_site e (u:=u) wide
  intro f s _
  simp only [truth_insert,truth_singleton,indicator,readWire]
  cases activeAt root f u <;> cases (s u.1.val).label i <;> cases sign <;> simp [answer]

end Knowing.PrefixProof
