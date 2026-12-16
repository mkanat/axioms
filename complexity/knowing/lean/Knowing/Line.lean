import Knowing.Selectors

/-!
# Reading a single row or column in the matching family

The bit after a position reports whether the chosen edge has occurred.
The initial and final bits are constants. Only the interior flags occupy
targets, and any of them may be pinned later.
-/

namespace Knowing.Matching

variable {n k : ℕ}

def holds (v : Fin n → Bool) (c : Clause n) :=
  v c.1.1 = c.1.2 ∨ v c.2.1.1 = c.2.1.2 ∨ v c.2.2.1 = c.2.2.2

private def two (a b : Lit n) : Clause n := (a, b, b)

/-- Endpoints remove the occurrences of constant true and false. -/
def steps (x : Fin n) : Option (Fin n) → Option (Fin n) → Formula n
  | none, none => [two (x,true) (x,true)]
  | none, some z => [two (x,false) (z,true), two (x,true) (z,false)]
  | some y, none => [two (y,true) (x,true), two (y,false) (x,false)]
  | some y, some z =>
    [two (y,false) (z,true), two (x,false) (z,true), ((z,false), (y,true), (x,true)),
      two (y,false) (x,false)]

def transition (a x b : Bool) :=
  (b = true ↔ a = true ∨ x = true) ∧ ¬ (a = true ∧ x = true)

theorem steps_iff (v : Fin n → Bool) (x : Fin n) (a b : Option (Fin n)) :
    (∀ c ∈ steps x a b, holds v c) ↔
      transition ((a.map v).getD false) (v x) ((b.map v).getD true) := by
  cases a <;> cases b <;> cases ex : v x <;>
    simp [steps, holds, two, transition, ex, ← Bool.not_eq_true] <;> try tauto
  apply Iff.trans _ Bool.eq_iff_iff.symm
  tauto

/-- A rising flag has a unique transition and determines every other flag. -/
theorem line_iff (e : Fin k → Bool) (p : ℕ → Bool) (start : p 0 = false) (finish : p k = true) :
    (∀ i : Fin k, transition (p i.val) (e i) (p (i.val+1))) ↔
      ∃ j : Fin k, (∀ i, e i = true ↔ i = j) ∧
        (∀ t ≤ k, p t = true ↔ j.val < t) := by
  constructor
  · intro law
    have seen (t : ℕ) (ht : t ≤ k) :
        p t = true ↔ ∃ i : Fin k, i.val < t ∧ e i = true := by
      induction t with
      | zero => simp [start]
      | succ t ih =>
        let i : Fin k := ⟨t, ht⟩
        rw [(law i).1, ih (by omega)]
        constructor
        · rintro (⟨u, hu, ok⟩ | ok)
          · exact ⟨u, by omega, ok⟩
          · exact ⟨i, by simp [i], ok⟩
        · rintro ⟨u, hu, ok⟩
          by_cases h : u.val < t
          · exact .inl ⟨u, h, ok⟩
          · have eq : u = i := Fin.ext (by dsimp [i]; omega)
            exact .inr (eq ▸ ok)
    have later {i j : Fin k} (hi : e i = true) (hj : e j = true) (lt : i.val < j.val) :
        False :=
      (law j).2 ⟨(seen j.val j.isLt.le).mpr ⟨i, lt, hi⟩, hj⟩
    obtain ⟨j, _, yes⟩ := (seen k le_rfl).mp finish
    have unique (i) : e i = true ↔ i = j := by
      refine ⟨fun hi => ?_, by rintro rfl; exact yes⟩
      have h₁ : ¬ i.val < j.val := later hi yes
      have h₂ : ¬ j.val < i.val := later yes hi
      exact Fin.ext (by omega)
    exact ⟨j, unique, fun t ht => by simp [seen t ht, unique]⟩
  · rintro ⟨j, chosen, flags⟩ i
    rw [transition, chosen, flags _ i.isLt.le, flags _ i.isLt]
    omega

abbrev Line (k : ℕ) := Bool × Fin k
abbrev Site (k : ℕ) := (Fin k × Fin k) ⊕ (Line k × Fin (k-1))
abbrev Labels (k n : ℕ) := Site k ≃ Fin n

theorem sites (k : ℕ) : Fintype.card (Site k) = k*k + 2*k*(k-1) := by
  simp [Site, Line]

def edge (l : Line k) (j : Fin k) : Site k :=
  .inl (if l.1 then (j, l.2) else (l.2, j))

def interior (w : Labels k n) (l : Line k) (t : ℕ) : Option (Fin n) :=
  if h : 0 < t ∧ t < k then some (w (.inr (l, ⟨t-1, by omega⟩))) else none

def flag (w : Labels k n) (l : Line k) (v : Fin n → Bool) (t : ℕ) :=
  ((interior w l t).map v).getD (decide (t = k))

def line (w : Labels k n) (l : Line k) : Formula n :=
  (List.ofFn (id : Fin k → Fin k)).flatMap fun j =>
    steps (w (edge l j)) (interior w l j.val) (interior w l (j.val+1))

def pattern (w : Labels k n) (l : Line k) (v : Fin n → Bool) (j : Fin k) :=
  (∀ i, v (w (edge l i)) = true ↔ i = j) ∧
  (∀ t : Fin (k-1), v (w (.inr (l,t))) = true ↔ j.val ≤ t.val)

private theorem flag_iff (w : Labels k n) (l : Line k) (v : Fin n → Bool) (j : Fin k) :
    (∀ t ≤ k, flag w l v t = true ↔ j.val < t) ↔
    ∀ t : Fin (k-1), v (w (.inr (l,t))) = true ↔ j.val ≤ t.val := by
  constructor
  · intro h t
    have ht : t.val + 1 < k := by omega
    simpa [flag, interior, ht, Nat.lt_succ_iff] using h (t.val + 1) ht.le
  · intro h t ht
    by_cases stop : t = k
    · subst t
      simp [flag, interior]
    by_cases zero : t = 0
    · subst t
      simp [flag, interior, Ne.symm (Nat.ne_of_gt (Nat.zero_le _ |>.trans_lt j.isLt))]
    have m : 0 < t ∧ t < k := by omega
    simp only [flag, interior, m, and_self, ↓reduceDIte, Option.map_some, Option.getD_some, h]
    omega

theorem line_spec (hk : 0 < k) (w : Labels k n) (l : Line k) (v : Fin n → Bool) :
    (∀ c ∈ line w l, holds v c) ↔ ∃ j, pattern w l v j := by
  have start : flag w l v 0 = false := by simp [flag, interior, hk.ne]
  have finish : flag w l v k = true := by simp [flag, interior]
  simp only [line, List.forall_mem_flatMap, List.mem_ofFn, id_eq, exists_eq,
    forall_const, steps_iff, pattern, ← flag_iff]
  rw [← line_iff _ _ start finish]
  apply forall_congr'
  intro i
  have left : ((interior w l i.val).map v).getD false = flag w l v i.val := by
    simp [flag, i.isLt.ne]
  have right : ((interior w l (i.val+1)).map v).getD true = flag w l v (i.val+1) := by
    by_cases h : i.val + 1 = k
    · simp [flag, h]
    · simp [flag, interior, show i.val + 1 < k by omega]
  rw [left, right]

end Knowing.Matching
