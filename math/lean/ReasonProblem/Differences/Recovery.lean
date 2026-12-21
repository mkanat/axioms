import ReasonProblem.Differences.Boundary

/-! Appendix A.3. Recovery at arbitrary subjects and alternatives. -/
noncomputable section
open ReasonSpace ReasonSpace.Paper Filter
namespace ReasonProblem.Differences
variable {I : Type*} [Fintype I] {s : Laws I} (c : Base s) {v w : G I} {t x y : W I}

private theorem perturb {a : G I} {n : ℕ} (hn : 0 < n)
    (h : c.L ((n+1) • v) < c.L (n • w)) (g : c.L ((n+1) • a) < c.L w) :
    c.L (v+a) < c.L w := by
  have r := c.model.no_peak (c.proj (n • (v+a))) (c.proj (n • a - v)) 1 n
    (by decide) hn.ne'
  rw [← map_nsmul, ← map_sub, ← map_nsmul, ← map_add, one_smul,
    show n • (v+a) - (n • a-v) = (n+1) • v by rw [smul_add, succ_nsmul]; abel,
    show n • (v+a) + n • (n • a-v) = n • ((n+1) • a) by
      rw [← smul_add, succ_nsmul]; congr 1; abel] at r
  apply (multLt c _ _ hn).mp
  exact r.elim (fun l => lt_of_le_of_lt l h) (fun l =>
    lt_of_le_of_lt l ((multLt c _ _ hn).mpr g))

theorem smallAdd (h : c.L v < c.L w) (z : G I) :
    ∀ᶠ k in atTop, c.L (v + cut k z) < c.L w ∧ c.L v < c.L (w + cut k z) := by
  have hw := activeOf c h
  have ex : ∃ n : ℕ, 0 < n ∧ c.L ((n+1) • v) < c.L (n • w) := by
    by_cases hv : c.proj v = 0
    · refine ⟨1,by decide,?_⟩
      rw [one_smul]
      change c.model.L (c.proj _) < _
      rw [map_nsmul, hv, smul_zero]
      exact c.model.positive hw
    obtain ⟨n,hn,g⟩ := c.stable_raw hv (mt (c.L_le ..).mpr h.not_ge)
    exact ⟨n,hn,strictOf c (mt (c.L_le ..).mp g)⟩
  obtain ⟨n,hn,d⟩ := ex
  filter_upwards [tiny c hw ((n+1) • z)] with k hk
  rw [cut_nat] at hk
  refine ⟨perturb c hn d hk,strictOf c (fun bad => ?_)⟩
  have a := ((mult c _ _ (Nat.succ_pos n)).mpr bad).trans_lt d
  have b := perturb c (a := -cut k z) hn a (by rw [smul_neg, even]; exact hk)
  rw [add_neg_cancel_right] at b
  exact lt_irrefl _ b

theorem deltaMix (a : Valid t) (b : Valid x) (k : ℕ) :
    delta t (mix t x k) = delta t x - cut k (delta t x) := by
  rw [deltaEq a (a.mixed b k),deltaEq a b]
  ext1
  simp only [diff_eq,AddSubgroup.coe_sub,cut_val,mix]
  module

private theorem betweenFull (h : Ask t x y) (k : R c t x < R c t y) :
    ∃ u, Full u ∧ R c t x < R c t u ∧ R c t u < R c t y := by
  obtain ⟨j,_,a⟩ := shrink c k
  have b := trimLt c (activeOf c k) j
  rw [← deltaMix h.subject h.second] at a b
  let z := mix t y j
  have hz := h.subject.mixed h.second j
  let d := delta z c.p
  obtain ⟨n,⟨_,l⟩,r,_⟩ := ((smallAdd c a d).and (smallAdd c b d)).exists
  have e : delta t (mix c.p z n) = delta t z + cut n d := by
    unfold d
    rw [deltaEq h.subject (c.hp.toValid.mixed hz n),deltaEq h.subject hz,deltaEq hz c.hp.toValid]
    ext1
    simp only [diff_eq,AddSubgroup.coe_add,cut_val,mix]
    module
  refine ⟨_, c.hp.mixed hz n, ?_⟩
  unfold R
  rw [e]
  exact ⟨l,r⟩

private theorem strict (h : Ask t x y) (k : R c t x < R c t y) : ¬ s.r t y x := by
  obtain ⟨u,g,l,r⟩ := betweenFull c h k
  have tu : t ≠ u := fun e => l.not_ge (by rw [← e]; unfold R; rw [deltaSelf]; exact bottom c _)
  have xu : x ≠ u := fun e => l.ne (by rw [e])
  have uy : u ≠ y := fun e => r.ne (by rw [e])
  have a := (g.ask h.three h.subject h.first tu.symm xu.symm h.px).turn
  have b := (g.ask h.three h.second h.subject uy tu.symm h.py.symm).turn.turn
  intro d
  exact l.not_ge ((left c a.rev g).mp (s.trans ((left c b g).mpr r.le) d a.rev))

theorem sameRank (e : c.proj v = c.proj w) : c.L v = c.L w :=
  congrArg c.rank e

theorem trimLe (v : G I) (n : ℕ) : c.L (v - cut n v) ≤ c.L v := by
  by_cases hv : c.proj v = 0
  · have b := (c.null v).mpr ((c.vanishes v).mp hv)
    have g := (c.scale v 0 n).mpr b
    rw [show cut n (0 : G I) = 0 by ext1; simp] at g
    rw [sameRank c (show c.proj (v - cut n v) = c.proj v by
      rw [map_sub,(c.vanishes _).mpr ((c.null _).mp g),sub_zero])]
  exact (trimLt c hv n).le

theorem nullAt (a : Valid t) (b : Valid x) (d : Valid y)
    (h : c.proj (delta x y) = 0) : R c t x = R c t y := by
  apply sameRank
  rw [← deltaSub a b d,map_sub,sub_eq_zero] at h
  exact h.symm

/-- The last two cases adapt the tie argument of ReasonSpace's Recovery.
No question is asked of a participant about itself. -/
theorem recover (h : Ask t x y) : s.r t x y ↔ R c t x ≤ R c t y := by
  by_cases hx : Full x
  · exact left c h hx
  by_cases hy : Full y
  · exact right c h hy
  refine ⟨fun r => of_not_not (fun l => strict c h.rev (strictOf c l) r),fun k => ?_⟩
  by_contra ne
  obtain ⟨n,_,a,d⟩ := s.stable h.rev ne
  have mx : c.proj (delta t x) = 0 := by
    by_contra g
    apply strict c a.rev _ ((s.total a).resolve_right d)
    unfold R
    rw [deltaMix h.subject h.first]
    exact (trimLt c g n).trans_le k
  have my : c.proj (delta t y) = 0 := by
    by_contra g
    apply strict c a.rev _ ((s.total a).resolve_right d)
    unfold R
    rw [deltaMix h.subject h.first]
    exact ((trimLe c _ _).trans (sameRank c (mx.trans (map_zero c.proj).symm)).le).trans_lt (pos c g)
  have every {u a b : W I} (f : Full u) (w : Ask u a b) (ma : c.proj (delta t a) = 0)
      (mb : c.proj (delta t b) = 0) : s.r u a b := by
    by_contra j
    obtain ⟨l,_,v,e⟩ := s.stable w.rev j
    apply e
    apply (left c v.rev (f.mixed w.first _)).mpr
    have eq := nullAt c w.subject w.first w.second (by
      rw [← deltaSub h.subject w.first w.second, map_sub,ma,mb,sub_self])
    rw [← eq]
    unfold R
    rw [deltaMix w.subject w.first]
    exact trimLe c _ _
  have ask {u : W I} (f : Full u) : Ask u x y :=
    f.ask h.three h.first h.second (fun e => hx (e ▸ f)) (fun e => hy (e ▸ f)) h.xy
  have f := c.hp.right h.subject
  exact (s.agree ((s.total h).resolve_left ne) (every c.hp (ask c.hp).rev my mx)
    (ask f).rev).2 ne (every f (ask f) mx my)

theorem flipRank (a : Valid t) (b : Valid x) : R c x t = R c t x := by
  unfold R
  rw [deltaRev a b,even]

theorem distinct {a b : I} (h : a ≠ b) : c.proj (delta (atom a) (atom b)) ≠ 0 := by
  intro e
  apply s.separation c.three h
  intro x y p q
  rw [recover c p,recover c q,flipRank c p.first p.subject,flipRank c p.second p.subject,
    flipRank c q.first q.subject,flipRank c q.second q.subject,
    nullAt c p.first p.subject q.subject e,nullAt c p.second p.subject q.subject e]

end ReasonProblem.Differences
