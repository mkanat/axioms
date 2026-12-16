import Knowing.Margin

/-!
# Two strict linear tests per target

For the requested sign, bound the sum in the part of the line that
would make that sign false. This applies to all prefix flags as well
as to individual cells.
-/

noncomputable section
namespace Knowing.Mass
open Finset Matching
open scoped Classical

variable {k n : ℕ}
abbrev MatrixOn (k : ℕ) := Fin k → Fin k → ℝ

def along (x : MatrixOn k) (l : Line k) (i : Fin k) :=
  if l.1 then x i l.2 else x l.2 i

def test (x : MatrixOn k) (s D : ℝ) (l : Line k) (ok : Fin k → Prop) :=
  D * (∑ j ∈ univ.filter (fun j => ¬ok j), along x l j) < s

def asks (w : Labels k n) (ρ : Pins n) (D : ℝ) :=
  ∃ x s, Balanced x s ∧ ∀ l : Line k,
    (∀ i b, ρ (w (edge l i)) = some b → test x s D l (fun j => i = j ↔ b = true)) ∧
    (∀ t : Fin (k-1), ∀ b, ρ (w (.inr (l,t))) = some b →
      test x s D l (fun j => j.val ≤ t.val ↔ b = true))

private theorem allowed {x : MatrixOn k} {s D : ℝ} (mass : Balanced x s)
    (hd : 0 ≤ D) (l : Line k) (j : Fin k) (heavy : s ≤ D * along x l j)
    {ok : Fin k → Prop} (h : test x s D l ok) : ok j := by
  by_contra bad
  have pos (i : Fin k) : 0 ≤ along x l i := by
    unfold along
    split <;> exact (mass.pos ..).le
  have le := single_le_sum (s := univ.filter (fun i => ¬ok i))
    (f := along x l) (fun i _ => pos i) (mem_filter.mpr ⟨mem_univ _, bad⟩)
  exact (not_lt_of_ge (heavy.trans (mul_le_mul_of_nonneg_left le hd))) h

theorem weakened {w : Labels k n} {ρ : Pins n} {D : ℝ} (hd : 0 ≤ D)
    (h : asks w ρ D) : Feasible (visible w ρ) D := by
  obtain ⟨x,s,m,h⟩ := h
  refine ⟨x,s,m,?_⟩
  have accept (l : Line k) (j : Fin k) (big : s ≤ D * along x l j) :
      admits w ρ l j :=
    ⟨fun i b e => allowed m hd l j big ((h l).1 i b e),
     fun t b e => allowed m hd l j big ((h l).2 t b e)⟩
  intro i j miss
  by_contra! big
  exact miss ⟨accept (false,i) j big,accept (true,j) i big⟩

private theorem easy {x : MatrixOn k} {D : ℝ} (hd : 0 ≤ D) (hk : 0 < k)
    (l : Line k) (j : Fin k) (ordinary : ∀ i, i ≠ j → along x l i = 1)
    {ok : Fin k → Prop} (hit : ok j) : test x (D*k+k) D l ok := by
  let A := univ.filter (fun i => ¬ok i)
  have eq : ∑ i ∈ A, along x l i = (A.card:ℝ) := by
    rw [show (A.card:ℝ) = ∑ _i ∈ A, (1:ℝ) by simp]
    apply sum_congr rfl
    intro i hi
    exact ordinary i fun he => (mem_filter.mp hi).2 (he.symm ▸ hit)
  have le : (A.card:ℝ) ≤ k := by
    exact_mod_cast (show A.card ≤ k by simpa using card_le_univ A)
  unfold test
  rw [eq]
  exact lt_of_le_of_lt (mul_le_mul_of_nonneg_left le hd)
    (lt_add_of_pos_right _ (Nat.cast_pos.mpr hk))

theorem possible_test (hk : 0 < k) {w : Labels k n} {ρ : Pins n} {D : ℝ} (hd : 0 ≤ D)
    (h : possible (book w) ρ (some false)) : asks w ρ D := by
  obtain ⟨σ,ok⟩ := (Matching.all_pins hk w ρ).mp h
  let x := fun i j => ((if σ i = j then D*k else 0) + 1 : ℝ)
  refine ⟨x,D*k+k,⟨by positivity,?_,?_,?_⟩,?_⟩
  · intro i j
    unfold x
    split <;> positivity
  · intro i
    simp [x,sum_add_distrib]
  · intro j
    simp [x,sum_add_distrib,← Equiv.eq_symm_apply]
  intro l
  obtain ⟨j,a,norm⟩ : ∃ j, admits w ρ l j ∧ ∀ i, i ≠ j → along x l i = 1 := by
    rcases l with ⟨(_|_),i⟩
    · exact ⟨_,(ok i).1,fun j ne => by simp [along,x,Ne.symm ne]⟩
    refine ⟨σ.symm i,by simpa using (ok (σ.symm i)).2,?_⟩
    intro j ne
    simp [along,x,← Equiv.eq_symm_apply,ne]
  exact ⟨fun i b e => easy hd hk l j norm (a.1 i b e),
    fun t b e => easy hd hk l j norm (a.2 t b e)⟩

theorem for_edges {D : ℝ} (w : Labels k n) (g : Graph (Fin k))
    (h : Feasible g D) : asks w (edgePins w g) D := by
  obtain ⟨x,s,m,h⟩ := h
  refine ⟨x,s,m,fun l => ⟨?_,?_⟩⟩
  · intro i b e
    rcases l with ⟨(_|_),j⟩ <;> simp [edgePins,edge] at e
    · rw [e.2]
      simpa [test,along,sum_filter] using h j i e.1
    · rw [e.2]
      simpa [test,along,sum_filter] using h i j e.1
  · simp [edgePins]

theorem precise (hk : 0 < k) (w : Labels k n) {D : ℝ} (hd : 0 ≤ D) :
    (∀ ρ, possible (book w) ρ (some false) ↔ asks w ρ D) ↔ (threshold k:ℝ) ≤ D := by
  have : NeZero k := ⟨hk.ne'⟩
  constructor
  · intro h
    rw [← Fintype.card_fin k, ← sharp (V:=Fin k) hd]
    exact fun g h' => (edge_slice hk w g).mp ((h _).mpr (for_edges w g h'))
  intro d ρ
  refine ⟨possible_test hk hd, fun h => (Matching.all_pins hk w ρ).mpr ?_⟩
  exact necessary (by simpa using d) (weakened hd h)

end Knowing.Mass
