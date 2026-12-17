import ReasonProblem.Freedom.Mix

/-! An interval of possible ratios. Along this particular family,
each question is the sign of an affine function of the squared ratio. -/
namespace ReasonProblem.Freedom
open ReasonSpace.Paper Completions FiniteRecord
noncomputable section
variable {J : Type} [Fintype J] {s t u : Laws J} {d : Triple J} {r : ℝ}
  {C : Laws J → Prop}

def Multiple (C : Laws J → Prop) := ∃ s t, C s ∧ C t ∧ s ≠ t

def part (d : Triple J) (s t : Laws J) (r : ℝ) :=
  (r^2-(rel d s)^2) / ((rel d t)^2-(rel d s)^2)

theorem bounds (a : rel d s < r) (b : r < rel d t) :
    0 < part d s t r ∧ part d s t r < 1 := by
  have l := pow_lt_pow_left₀ a (rel_pos d s).le (by decide : 2 ≠ 0)
  have k := pow_lt_pow_left₀ b ((rel_pos d s).trans a).le (by decide : 2 ≠ 0)
  have g := sub_pos.mpr (l.trans k)
  exact ⟨div_pos (sub_pos.mpr l) g,(div_lt_one g).mpr (by linarith)⟩

theorem exact_ratio (a : rel d s < r) (b : r < rel d t)
    (e : u.r = bits (blend d s t (part d s t r))) : rel d u = r := by
  obtain ⟨p,h⟩ := bounds a b
  obtain ⟨f,inj,m⟩ := drawing d s t p h
  have info (i j : J) :
      dist (f i) (f j)^2 = quad (blend d s t (part d s t r)) (atom i) (atom j) := by
    rw [m,gram_quad,mark_atom,mark_atom]
  have draw : RepresentsAll f u := ⟨inj,e.trans (by rw [m,gram_bits])⟩
  have ab : dist (f d.a) (f d.b) = 1 := by
    have z := info d.a d.b
    rw [quad_blend,in_unit,in_unit,div_self (edge s d.ab).ne',
      div_self (edge t d.ab).ne'] at z
    nlinarith [dist_nonneg (x := f d.a) (y := f d.b)]
  have ax : dist (f d.a) (f d.x)^2 = r^2 := by
    rw [info]
    rw [quad_blend,in_unit,in_unit]
    change (1-part d s t r)*(rel d s)^2 + part d s t r*(rel d t)^2 = _
    have g := sub_pos.mpr (pow_lt_pow_left₀ (a.trans b) (rel_pos d s).le (by decide : 2 ≠ 0))
    unfold part
    field_simp
    ring
  rw [rel,ratio,(u.shape d.ab f draw).1,ab,div_one]
  exact (sq_eq_sq₀ dist_nonneg ((rel_pos d s).trans a).le).mp ax

def sign (x : ℝ) := (0 ≤ x,x ≤ 0)

def score (q : Question J) (G : Sq J) := quad G q.p q.y - quad G q.p q.x

theorem readings (q : Question J) (e : u.r = bits (blend d s t (part d s t r))) :
    answer u q = sign ((1-part d s t r)*score q (unit s d.a d.b) +
      part d s t r*score q (unit t d.a d.b)) := by
  rw [show _ + _ = score q (blend d s t (part d s t r)) by
    unfold score
    rw [quad_blend,quad_blend]
    ring]
  simp [answer,e,bits,q.ok,q.ok.rev,score,sign]

structure Path (C : Laws J → Prop) where
  d : Triple J
  lo : ℝ
  hi : ℝ
  pos : 0 < lo
  gap : lo < hi
  top : hi ≤ 1
  f : ℝ → Laws J
  valid : ∀ r ∈ Set.Ioo lo hi, C (f r)
  reads : ∀ r ∈ Set.Ioo lo hi, rel d (f r) = r
  affine : ∀ q, ∃ a b : ℝ, ∀ r ∈ Set.Ioo lo hi, answer (f r) q = sign (a + b*r^2)

theorem between (h : Prescribed C) (p : C s) (q : C t)
    (l : rel d s < rel d t) (k : rel d s < 1) : Nonempty (Path C) := by
  let z := min (rel d t) 1
  have get (r : ℝ) : ∃ u : Laws J, r ∈ Set.Ioo (rel d s) z →
      u.r = bits (blend d s t (part d s t r)) := by
    by_cases m : r ∈ Set.Ioo (rel d s) z
    · obtain ⟨a,b⟩ := bounds m.1 (m.2.trans_le (min_le_left _ _))
      obtain ⟨u,e⟩ := lawful d s t a b
      exact ⟨u,fun _ => e⟩
    exact ⟨s,fun w => (m w).elim⟩
  choose f e using get
  refine ⟨⟨d,rel d s,z,rel_pos _ _,lt_min l k,min_le_right _ _,f,?_,?_,?_⟩⟩
  · intro r m
    obtain ⟨a,b⟩ := bounds m.1 (m.2.trans_le (min_le_left _ _))
    exact h _ _ _ p q (same a b (e r m))
  · exact fun r m => exact_ratio m.1 (m.2.trans_le (min_le_left _ _)) (e r m)
  intro w
  let x := score w (unit s d.a d.b)
  let y := score w (unit t d.a d.b)
  let b := (y-x) / ((rel d t)^2-(rel d s)^2)
  refine ⟨x-b*(rel d s)^2,b,fun r m => ?_⟩
  rw [readings w (e _ m)]
  congr 1
  unfold b x y part
  ring

theorem path (h : Prescribed C) (v : Multiple C) : Nonempty (Path C) := by
  obtain ⟨s,t,a,b,n⟩ := v
  obtain ⟨d,k|k⟩ := three n
  · exact between h a b k.1 k.2
  exact between h b a k.1 k.2

end
end ReasonProblem.Freedom
