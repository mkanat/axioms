import ReasonProblem.Freedom.Read
import ReasonProblem.Freedom.Path
import ReasonSpace.Foundations.Regrouping

/-! Translating a dyadic threshold to a finite expression and
checking the meaning of the permitted comparison. -/
namespace ReasonProblem.Freedom
open ReasonSpace ReasonSpace.Paper Completions Classical
noncomputable section
variable {J : Type} [Fintype J] {d : Triple J} {r v : ℝ} {w z : Term J}

def markAt (d : Triple J) (r : ℝ) : W J := atom d.a + r • (atom d.b - atom d.a)

omit [Fintype J] in
theorem component (d : Triple J) (r : ℝ) (i : J) :
    markAt d r i = (1-r)*atom d.a i + r*atom d.b i := by
  simp only [markAt,Pi.add_apply,Pi.smul_apply,Pi.sub_apply,smul_eq_mul]
  ring

theorem used {a b : J} (w : Term J)
    (h : ∀ i, a ≠ i → b ≠ i → weights w i = 0) : Read.Uses a b w := by
  induction w with
  | point i =>
    by_cases p : a = i
    · exact Or.inl p.symm
    by_cases q : b = i
    · exact Or.inr q.symm
    have z : atom i i = 0 := h i p q
    simp at z
  | joint u y l k =>
    have e (i) (p : a ≠ i) (q : b ≠ i) : weights u i + weights y i = 0 := by
      have g : pair (weights u) (weights y) i = 0 := h i p q
      rw [pair_apply] at g
      linarith
    exact ⟨l fun i p q => by linarith [e i p q,(valid_weights u).nn i,(valid_weights y).nn i],
      k fun i p q => by linarith [e i p q,(valid_weights u).nn i,(valid_weights y).nn i]⟩

structure At (d : Triple J) (w : Term J) (r : ℝ) : Prop where
  made : Legal w
  eq : weights w = markAt d r

theorem At.only (h : At d w r) : Read.Uses d.a d.b w := by
  apply used
  intro i p q
  simp [h.eq,component,p,q]

theorem threshold (d : Triple J) (lo : 0 ≤ r) (lt : r < v) (hi : v ≤ 1) :
    ∃ t u, r < u ∧ u < v ∧ At d t u := by
  obtain ⟨n,k,l,h⟩ := dyadic_between lo lt
  let u : ℝ := share n * k
  let x := cut n (k • diff (atom_valid d.b) (atom_valid d.a))
  have good : Valid (markAt d u) := by
    have eq : markAt d u = atom d.a + x.val := by
      simp only [x,u,markAt,cut_val,AddSubgroup.coe_nsmul,diff_eq,
        ← Nat.cast_smul_eq_nsmul ℝ,smul_smul]
    refine ⟨eq.symm ▸ (tally J).add_mem (atom_valid d.a).count x.property.1,?_,?_⟩
    · simp only [eq,Pi.add_apply,Finset.sum_add_distrib,x.property.2,(atom_valid _).mass,add_zero]
    intro i
    rw [component]
    exact add_nonneg (mul_nonneg (sub_nonneg.mpr (h.le.trans hi)) ((atom_valid _).nn _))
      (mul_nonneg (lo.trans l.le) ((atom_valid _).nn _))
  obtain ⟨t,g,m⟩ := (valid_iff_legal _).mp good
  exact ⟨t,u,l,h,g,m⟩

omit [Fintype J] in
theorem At.contribution (h : At d w r) : weights w d.b = r := by
  simp [h.eq,component,d.ab]

omit [Fintype J] in
theorem At.join (a : At d w r) (b : At d z v) (k : r < v) :
    At d (.joint w z) ((r+v)/2) := by
  have ne : ¬Regroup w z := by
    intro q
    exact k.ne (a.contribution.symm.trans
      ((congrFun ((Regroup.iff_weights _ _).mp q) d.b).trans b.contribution))
  refine ⟨.group a.made b.made ne,?_⟩
  change pair (weights w) (weights z) = _
  funext i
  simp only [a.eq,b.eq,pair_apply,component]
  ring

theorem At.ok (a : At d w r) (p : 0 < r) :
    Ask (atom d.a) (atom d.x) (weights w) := by
  have z : 0 < weights w d.b := a.contribution.symm ▸ p
  refine ⟨atom_valid _,atom_valid _,valid_weights _,atom_inj.ne d.ax,?_,?_,
    d.a,d.x,d.b,by simp,by simp,z,d.ax,d.ab,d.bx.symm⟩
  · intro e
    rw [← e] at z
    simp [d.ab] at z
  intro e
  rw [← e] at z
  simp [d.bx.symm] at z

theorem At.distance (a : At d w r) (p : 0 < r) (s : Laws J) :
    dist (mark s.point (atom d.a)) (mark s.point (weights w)) = r * s.length d.a d.b := by
  rw [a.eq,markAt,distance_move _ _ _ p.le,mark_atom,mark_atom]

theorem At.weak (a : At d w r) (p : 0 < r) (s : Laws J) :
    s.r (atom d.a) (atom d.x) (weights w) ↔ rel d s ≤ r := by
  rw [s.model.represents.weak (a.ok p),a.distance p,mark_atom,mark_atom,
    rel,ratio,div_le_iff₀ (edge _ d.ab)]

end
end ReasonProblem.Freedom
