import ReasonProblem.Freedom.Ratio

/-! Interpolation preserves every common recorded answer. Nothing here
requires a bound on the number of common answers. -/
namespace ReasonProblem.Freedom
open ReasonSpace.Paper Completions FiniteRecord
noncomputable section
variable {J : Type} [Fintype J] {s t u : Laws J} {d : Triple J} {v : ℝ}

def blend (d : Triple J) (s t : Laws J) (v : ℝ) :=
  FiniteRecord.mix (unit s d.a d.b) (unit t d.a d.b) v

theorem quad_blend (d : Triple J) (s t : Laws J) (v : ℝ) (p x : W J) :
    quad (blend d s t v) p x =
      (1-v)*quad (unit s d.a d.b) p x + v*quad (unit t d.a d.b) p x := by
  simp only [quad_sum,blend,mix_entry,Finset.mul_sum,← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  ring

theorem in_unit (s : Laws J) (a b i j : J) :
    quad (unit s a b) (atom i) (atom j) = (s.length i j / s.length a b)^2 := by
  rw [unit,gram_quad,mark_atom,mark_atom,unit_dist]

theorem unit_gap (d : Triple J) (s : Laws J) (i j : J) (ne : i ≠ j) :
    0 < quad (unit s d.a d.b) (atom i) (atom j) := by
  rw [in_unit]
  exact sq_pos_of_pos (div_pos (edge _ ne) (edge _ d.ab))

theorem drawing (d : Triple J) (s t : Laws J) (p : 0 < v) (h : v < 1) :
    ∃ f : J → EuclideanSpace ℝ J, Function.Injective f ∧ blend d s t v = Matrix.gram ℝ f := by
  have g : (blend d s t v).PosSemidef :=
    ((Matrix.posSemidef_gram ℝ _).smul (sub_nonneg.mpr h.le)).add
      ((Matrix.posSemidef_gram ℝ _).smul p.le)
  obtain ⟨f,e⟩ := ReasonSpace.vectors g
  have inj : Function.Injective f := by
    intro i j eq
    by_contra ne
    have a : 0 < quad (blend d s t v) (atom i) (atom j) := by
      rw [quad_blend]
      exact add_pos (mul_pos (sub_pos.mpr h) (unit_gap _ _ _ _ ne))
        (mul_pos p (unit_gap _ _ _ _ ne))
    simp [e,gram_quad,eq] at a
  exact ⟨f,inj,e⟩

theorem lawful (d : Triple J) (s t : Laws J) (p : 0 < v) (h : v < 1) :
    ∃ u : Laws J, u.r = bits (blend d s t v) := by
  obtain ⟨f,inj,e⟩ := drawing d s t p h
  rw [e,gram_bits]
  exact ⟨ofDrawing f inj,rfl⟩

theorem equal_sign {a b : ℝ} (p : 0 < v) (h : v < 1)
    (e : 0 ≤ a ↔ 0 ≤ b) : (0 ≤ a ↔ 0 ≤ (1-v)*a+v*b) := by
  constructor
  · exact fun x => add_nonneg (mul_nonneg (sub_nonneg.mpr h.le) x)
      (mul_nonneg p.le (e.mp x))
  intro g
  by_contra no
  exact (add_neg (mul_neg_of_pos_of_neg (sub_pos.mpr h) (not_le.mp no))
    (mul_neg_of_pos_of_neg p (not_le.mp (mt e.mpr no)))).not_ge g

theorem same_bit (p : 0 < v) (h : v < 1) (m : u.r = bits (blend d s t v))
    {a x y : W J} (ok : Ask a x y) (e : s.r a x y ↔ t.r a x y) :
    s.r a x y ↔ u.r a x y := by
  rw [← unit_bits s d.ab,← unit_bits t d.ab,bit_iff _ ok,bit_iff _ ok] at e
  rw [← unit_bits s d.ab,m,bit_iff _ ok,bit_iff _ ok,blend,Form.mix_val]
  exact equal_sign p h e

theorem same (p : 0 < v) (h : v < 1) (m : u.r = bits (blend d s t v))
    (e : Entry J) (a : e.holds s.r) (b : e.holds t.r) : e.holds u.r :=
  ⟨a.1.trans (same_bit p h m e.legal (a.1.symm.trans b.1)),
    a.2.trans (same_bit p h m e.legal.rev (a.2.symm.trans b.2))⟩

def Prescribed (C : Laws J → Prop) :=
  ∀ s t u, C s → C t → (∀ e : Entry J, e.holds s.r → e.holds t.r → e.holds u.r) → C u

theorem record (l : List (Entry J)) : Prescribed (Possibility.Matches l) :=
  fun _ _ _ a b h e k => h e (a e k) (b e k)

theorem family {T : Type} (l : T → List (Entry J)) :
    Prescribed (fun s => ∀ i, Possibility.Matches (l i) s) :=
  fun s t u a b h i => record _ s t u (a i) (b i) h

end
end ReasonProblem.Freedom
