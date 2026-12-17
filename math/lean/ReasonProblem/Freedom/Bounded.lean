import ReasonProblem.Freedom.Upper
import ReasonProblem.Freedom.Size

/-! An interval supplies ratios as close as needed to a fixed legal
threshold. No uniform witness to this one use of Stability survives. -/
namespace ReasonProblem.Freedom
open ReasonSpace ReasonSpace.Paper Completions Possibility Reader
noncomputable section
variable {J : Type} [Fintype J] {C : Laws J → Prop} {p : Path C}
  {w : PairOf J} {u : Span}

/-- A written trial consists of k pairings with the fixed middle.
The index describes how many steps have been taken. -/
def trial (a : J) (y : Term J) : ℕ → Term J
  | 0 => .point a
  | k+1 => .joint (trial a y k) y

omit [Fintype J] in
theorem trial_eq {d : Triple J} {y : Term J} {r : ℝ} (e : At d y r) (p : 0 < r) (k : ℕ) :
    At d (trial d.a y k) ((1-share k)*r) ∧
      weights (trial d.a y k) = mix (atom d.a) (weights y) k := by
  induction k with
  | zero =>
    refine ⟨⟨.single _,?_⟩,(mix_zero _ _).symm⟩
    simp [trial,share,markAt,atom]
  | succ k ih =>
    have lt : (1-share k)*r < r := by
      nlinarith [mul_pos (show 0 < share k by unfold share; positivity) p]
    have eq : (1-share (k+1))*r = ((1-share k)*r+r)/2 := by
      unfold share
      rw [pow_succ]
      ring
    rw [trial,eq,mix_succ]
    exact ⟨ih.1.join e lt,congrArg (fun x => pair x (weights y)) ih.2⟩

theorem legal_trials {d : Triple J} (h : Represents d w u) {k : ℕ} (p : 0 < k) :
    Legal (trial d.a (middle w) k) ∧ Ask (atom d.a) (atom d.x)
      (mix (atom d.a) (weights (middle w)) k) := by
  obtain ⟨a,e⟩ := trial_eq h.center h.positive k
  have t : share k < 1 := pow_lt_one₀ (by norm_num) (by norm_num) p.ne'
  exact ⟨a.made,e ▸ a.ok (mul_pos (sub_pos.mpr t) h.positive)⟩

theorem late (h : Represents p.d w u) (m : Within p u) (n : ℕ) :
    ∃ s, C s ∧ ¬By s.r (query (d := p.d) ⟨w,u,h⟩) n := by
  have e := halves h.live
  have left : p.lo < mid u := m.1.trans e.1
  have right : mid u < p.hi := e.2.trans m.2
  have b : (1-share n)*mid u < mid u := by
    nlinarith [mul_pos (show 0 < share n by unfold share; positivity) h.positive]
  obtain ⟨r,l,z⟩ := exists_between (max_lt left b)
  have g : r ∈ Set.Ioo p.lo p.hi := ⟨(le_max_left _ _).trans_lt l,z.trans right⟩
  let s := p.f r
  let y := weights (middle w)
  have a : rel p.d s = r := p.reads _ g
  have no : ¬s.r (atom p.d.a) y (atom p.d.x) := by
    unfold y
    rw [s.model.represents.weak h.legal.2.2.rev,h.center.distance h.positive,mark_atom,mark_atom]
    exact not_le.mpr ((div_lt_iff₀ (edge s p.d.ab)).mp (a.trans_lt z))
  refine ⟨s,p.valid _ g,fun v => ?_⟩
  obtain ⟨k,t,c,o,yx⟩ := v no
  apply yx
  rw [s.model.represents.weak o.rev]
  change dist (mark s.point (atom p.d.a))
    (mark s.point (mix (atom p.d.a) (weights (middle w)) k)) ≤
      dist (mark s.point (atom p.d.a)) (mark s.point (atom p.d.x))
  rw [distance_mix _ _ _ t,h.center.distance h.positive,mark_atom,mark_atom,← mul_assoc]
  have f : share n ≤ share k := pow_le_pow_of_le_one (by norm_num) (by norm_num) c
  have a' : (1-share k)*mid u ≤ rel p.d s := by
    rw [a]
    exact (mul_le_mul_of_nonneg_right (by linarith : 1-share k ≤ 1-share n)
      h.positive.le).trans ((le_max_right _ _).trans l.le)
  exact (le_div_iff₀ (edge s p.d.ab)).mp a'

theorem unbounded (h : Prescribed C) (v : Multiple C) :
    ∃ q : Question J, ∀ n, ∃ s, C s ∧ ¬By s.r q n := by
  obtain ⟨p⟩ := path h v
  obtain ⟨w,u,g,m⟩ := Freedom.beginAt p
  exact ⟨_,late g m⟩

theorem bounded (h : Prescribed C) : BoundedRuns C ↔ ¬Multiple C := by
  constructor
  · intro b v
    obtain ⟨q,late⟩ := unbounded h v
    obtain ⟨n,g⟩ := b.uniform q
    obtain ⟨s,t,a⟩ := late n
    exact a (g s t)
  intro a S rule x t
  by_cases e : ∃ s, C s
  · obtain ⟨s,c⟩ := e
    obtain ⟨n,f⟩ := counts.mp (t _ c)
    refine ⟨n,fun u k => ?_⟩
    have eq : s = u := Classical.byContradiction fun ne => a ⟨s,u,c,k,ne⟩
    exact ⟨n,le_rfl,eq ▸ f⟩
  exact ⟨0,fun s k => (e ⟨s,k⟩).elim⟩

end
end ReasonProblem.Freedom
