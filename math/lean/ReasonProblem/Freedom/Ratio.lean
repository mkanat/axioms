import ReasonProblem.FiniteRecord.Comparison
import ReasonProblem.Possibility.Records
import ReasonSpace.Consequences.Decisions.Model

/-! Two different complete answer systems must already differ
in a ratio on three individuals. These lengths and all choices
of drawings are in the surrounding proof. -/
namespace ReasonProblem.Freedom
open ReasonSpace.Paper Completions FiniteRecord
open scoped RealInnerProductSpace
noncomputable section
variable {J : Type} [Fintype J] {a b x : J} {s t : Laws J}

def ratio (s : Laws J) (a b x : J) := s.length a x / s.length a b

theorem edge (s : Laws J) (ab : a ≠ b) : 0 < s.length a b := (s.distances.2.1 _ _).mpr ab

theorem from_vertex (s : Laws J) (ia : x ≠ a) (b j : J) :
    s.length x j / s.length a b = ratio s x a j * ratio s a b x := by
  unfold ratio
  rw [s.distances.1 a x,← mul_div_assoc,div_mul_cancel₀ _ (edge s ia).ne']

theorem scale (e : ∀ a b x, a ≠ b → ratio s a b x = ratio t a b x)
    (ab : a ≠ b) (i j : J) :
    s.length i j / s.length a b = t.length i j / t.length a b := by
  by_cases ia : i = a
  · subst i
    exact e _ _ _ ab
  rw [from_vertex s ia,from_vertex t ia,e _ _ _ ia,e _ _ _ ab]

def unit (s : Laws J) (a b : J) : Sq J := Matrix.gram ℝ (s.atUnit a b)

theorem unit_bits (s : Laws J) (ab : a ≠ b) : bits (unit s a b) = s.r := by
  rw [unit,gram_bits,← (s.unitDrawing ab).1.2]

theorem unit_dist (s : Laws J) (a b i j : J) :
    dist (s.atUnit a b i) (s.atUnit a b j) = s.length i j / s.length a b :=
  RepresentsAll.unit_dist _ _ _ _ _

theorem fixed (e : ∀ a b x, a ≠ b → ratio s a b x = ratio t a b x)
    (ab : a ≠ b) : s = t := by
  have d (i j : J) : dist (s.atUnit a b i) (s.atUnit a b j) =
      dist (t.atUnit a b i) (t.atUnit a b j) := by
    rw [unit_dist,unit_dist,scale e ab]
  have k (i) : ‖s.atUnit a b i‖ = ‖t.atUnit a b i‖ := by
    simpa only [(s.unitDrawing ab).2.1,(t.unitDrawing ab).2.1,dist_zero_right] using d i a
  have g : unit s a b = unit t a b := by
    ext i j
    rw [unit,unit,Matrix.gram_apply,Matrix.gram_apply]
    have z := congrArg (fun r : ℝ => r^2) (d i j)
    simp only [dist_eq_norm,norm_sub_sq_real,k] at z
    linarith
  have h : s.r = t.r := by rw [← unit_bits s ab,← unit_bits t ab,g]
  exact separate fun q => by simp only [answer,h]

theorem changes (ne : s ≠ t) : ∃ a b x, a ≠ b ∧ ratio s a b x ≠ ratio t a b x := by
  obtain ⟨q,_⟩ := not_forall.mp (mt separate ne)
  obtain ⟨i,j,_,_,_,_,ij,_⟩ := q.ok.reps
  by_contra! h
  exact ne (fixed h ij)

structure Triple (J : Type) where
  a : J
  b : J
  x : J
  ab : a ≠ b
  ax : a ≠ x
  bx : b ≠ x

def rel (d : Triple J) (s : Laws J) := ratio s d.a d.b d.x

theorem rel_pos (d : Triple J) (s : Laws J) : 0 < rel d s :=
  div_pos (edge s d.ax) (edge s d.ab)

def reversed (d : Triple J) : Triple J := ⟨d.a,d.x,d.b,d.ax,d.ab,d.bx.symm⟩

theorem reverse_rel (d : Triple J) (s : Laws J) : rel (reversed d) s = (rel d s)⁻¹ := by
  simp [reversed,rel,ratio]

theorem orient (d : Triple J) (e : rel d s < rel d t) :
    ∃ c : Triple J, (rel c s < rel c t ∧ rel c s < 1) ∨ (rel c t < rel c s ∧ rel c t < 1) := by
  by_cases m : rel d s < 1
  · exact ⟨d,.inl ⟨e,m⟩⟩
  refine ⟨reversed d,.inr ?_⟩
  rw [reverse_rel,reverse_rel]
  exact ⟨(inv_lt_inv₀ (rel_pos _ _) (rel_pos _ _)).mpr e,
    inv_lt_one_of_one_lt₀ ((le_of_not_gt m).trans_lt e)⟩

theorem three (ne : s ≠ t) :
    ∃ c : Triple J, (rel c s < rel c t ∧ rel c s < 1) ∨ (rel c t < rel c s ∧ rel c t < 1) := by
  obtain ⟨a,b,x,h,k⟩ := changes ne
  have u : a ≠ x := by
    rintro rfl
    exact k (by simp [ratio,Laws.length])
  have v : b ≠ x := by
    rintro rfl
    exact k (by rw [ratio,ratio,div_self (edge s h).ne',div_self (edge t h).ne'])
  let d := Triple.mk a b x h u v
  rcases k.lt_or_gt with l|l
  · exact orient d (s := s) (t := t) l
  obtain ⟨c,z⟩ := orient d (s := t) (t := s) l
  exact ⟨c,z.symm⟩

end
end ReasonProblem.Freedom
