import ReasonProblem.FirstSuccess

/-! On the three-individual line family, any permitted comparison
is determined by signs of rational affine expressions. -/
namespace ReasonProblem.LineTests
open ReasonSpace.Paper StabilitySearch FirstSuccess Completions Filter Topology
noncomputable section

abbrev Form := ℚ × ℚ
def eval (p : Form) (r : ℝ) := (p.1:ℝ) + p.2 * r
def codes (p : Form) (u : W I) := (p.1:ℝ) = u 1 ∧ (p.2:ℝ) = -u 2

theorem encode {u : W I} (hu : Valid u) : ∃ p, codes p u := by
  obtain ⟨n,h⟩ := hu.count.exists
  obtain ⟨a,h₁⟩ := h 1
  obtain ⟨b,h₂⟩ := h 2
  refine ⟨((a:ℚ)/2^n,-((b:ℚ)/2^n)),?_⟩
  simp only [codes]
  push_cast
  simp [h₁,h₂,mul_div_cancel_left₀]

theorem coordinate {p : Form} {u : W I} (h : codes p u) (r : Parameter) :
    mark (draw r) u = eval p r.val := by
  simp [mark,Fin.sum_univ_succ,draw,eval,h.1,h.2]

def plus (p x y : Form) := (p-x)+(p-y)
def minus (p x y : Form) := (p-x)-(p-y)

def weak (sign : Form → Prop) (p x y : Form) :=
  (sign (-(plus p x y)) ∧ sign (minus p x y)) ∨
  (sign (plus p x y) ∧ sign (-(minus p x y)))

def signAt (r : ℝ) (p : Form) := eval p r ≤ 0

theorem weak_ok {a b c : W I} {p x y : Form} (ok : Ask a b c)
    (hp : codes p a) (hx : codes x b) (hy : codes y c) (r : Parameter) :
    (world r).r a b c ↔ weak (signAt r.val) p x y := by
  rw [(represents r).weak ok,coordinate hp,coordinate hx,coordinate hy,Real.dist_eq,
    Real.dist_eq,← sq_le_sq,← sub_nonpos, sq_sub_sq,mul_nonpos_iff]
  have neg (v : Form) : eval (-v) r.val = -eval v r.val := by
    simp [eval]; ring
  have plu : eval (plus p x y) r.val =
      (eval p r.val - eval x r.val) + (eval p r.val - eval y r.val) := by
    simp [eval,plus]; ring
  have sub : eval (minus p x y) r.val =
      (eval p r.val - eval x r.val) - (eval p r.val - eval y r.val) := by
    simp [eval,minus]; ring
  simp only [weak,signAt,neg,plu,sub,neg_nonpos]

theorem answers {p x y : Form} {q : Question I}
    (hp : codes p q.p) (hx : codes x q.x) (hy : codes y q.y) (r : Parameter) :
    answer (world r) q = (weak (signAt r.val) p x y,weak (signAt r.val) p y x) :=
  Prod.ext (propext (weak_ok q.ok hp hx hy r)) (propext (weak_ok q.ok.rev hp hy hx r))

/-- Transfer pointwise eventual agreement of signs to a whole question. -/
theorem eventually_answer {f : ℕ → Parameter} {S : Form → Prop}
    (h : ∀ p, ∀ᶠ n in atTop, signAt (f n).val p ↔ S p)
    {p x y : Form} {q : Question I} (hp : codes p q.p) (hx : codes x q.x) (hy : codes y q.y) :
    ∀ᶠ n in atTop, answer (world (f n)) q = (weak S p x y,weak S p y x) := by
  filter_upwards [h (plus p x y), h (minus p x y), h (-(plus p x y)), h (-(minus p x y)),
    h (plus p y x), h (minus p y x), h (-(plus p y x)), h (-(minus p y x))]
    with n a b c d e g i j
  rw [answers hp hx hy]
  simp only [weak,a,b,c,d,e,g,i,j]

def fromLeft (p : Form) := eval p 1 < 0 ∨ (eval p 1 = 0 ∧ 0 ≤ p.2)

theorem tends : Tendsto (fun n => (param n).val) atTop (𝓝 1) := by
  have h : Tendsto share atTop (𝓝 0) :=
    tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)
  simpa only [param,mul_zero,sub_zero] using
    (tendsto_const_nhds (x := (1:ℝ))).sub ((tendsto_const_nhds (x := (3/4:ℝ))).mul h)

theorem left_sign (p : Form) :
    ∀ᶠ n in atTop, signAt (param n).val p ↔ fromLeft p := by
  have t : Tendsto (fun n => eval p (param n).val) atTop (𝓝 (eval p 1)) :=
    tendsto_const_nhds.add (tendsto_const_nhds.mul tends)
  rcases lt_trichotomy (eval p 1) 0 with h|h|h
  · filter_upwards [t.eventually_lt_const h] with n e
    exact iff_of_true e.le (.inl h)
  · filter_upwards with n
    simp only [fromLeft,h,lt_self_iff_false,false_or,true_and,signAt]
    have lt := (param n).property.2
    unfold eval at *
    rw [← Rat.cast_nonneg (K := ℝ)]
    constructor <;> intro z <;> nlinarith
  · filter_upwards [t.eventually_const_lt h] with n e
    exact iff_of_false (not_le.mpr e) (fun u => u.elim (not_lt.mpr h.le) (fun v => h.ne v.1.symm))

theorem settles (q : Question I) :
    ∃ v, ∀ᶠ n in atTop, reads (exampleAt n) q = v := by
  obtain ⟨p,hp⟩ := encode q.ok.subject
  obtain ⟨x,hx⟩ := encode q.ok.first
  obtain ⟨y,hy⟩ := encode q.ok.second
  exact ⟨_, eventually_answer (f := param) left_sign hp hx hy⟩

end
end ReasonProblem.LineTests
