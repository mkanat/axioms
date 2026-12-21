import ReasonSpace.Consequences.Geometry.Straight
import ReasonProblem.Differences.Recovery
import ReasonSpace.Foundations.Encoding

/-! Lemma 2. Turn weak agreement at the ends into strict agreement
on a permissible question by giving the second alternative more say. -/
noncomputable section
open ReasonSpace ReasonSpace.Paper
namespace ReasonProblem.Differences
variable {I : Type*} [Fintype I] {s : Laws I} {a b d : I} {t x y u v : W I}

/-- Every individual on the triple participates, and nobody else does. -/
structure Three (a b d : I) (x : W I) : Prop where
  valid : Valid x
  first : 0 < x a
  middle : 0 < x b
  last : 0 < x d
  only : ∀ i, 0 < x i → i = a ∨ i = b ∨ i = d

structure Edge (a d : I) (x : W I) : Prop where
  valid : Valid x
  first : 0 < x a
  last : 0 < x d
  only : ∀ i, 0 < x i → i = a ∨ i = d

/-- ReasonSpace Betweenness on three distinct individuals. -/
structure Stick (s : Laws I) (a b d : I) : Prop where
  ab : a ≠ b
  ad : a ≠ d
  bd : b ≠ d
  between : s.between a b d

theorem Stick.rev (h : Stick s a b d) : Stick s d b a := by
  have flip {x} (p : Restricted d b a x) : Restricted a b d x :=
    ⟨p.1,fun i g => by have e := p.2 i g; tauto⟩
  exact ⟨h.bd.symm,h.ad.symm,h.ab.symm,
    fun _ _ p q l r k f g => h.between _ _ (flip p) (flip q) r l k g f⟩

omit [Fintype I] in
theorem atomNe {i j : I} (ij : i ≠ j) (g : 0 < x j) : atom i ≠ x := by
  classical
  rintro rfl
  simp [ij] at g

theorem askAt {i j k : I} (ij : i ≠ j) (ik : i ≠ k) (jk : j ≠ k)
    (p : Valid u) (q : Valid v) (l : 0 < u j) (r : 0 < v k) (e : u ≠ v) :
    Ask (atom i) u v :=
  ⟨atom_valid _,p,q,atomNe ij l,atomNe ik r,e,⟨i,j,k,pos_atom _,l,r,ij,ik,jk⟩⟩

/-- Every subcollection made only from the ends can answer this question. -/
private theorem askEdge (h : Stick s a b d) (p : Three a b d u) (q : Three a b d v)
    (e : u ≠ v) (g : Valid x) (r : ∀ i, 0 < x i → i = a ∨ i = d) : Ask x u v := by
  have no : ¬ 0 < x b := fun z => (r b z).elim h.ab.symm h.bd
  refine ⟨g,p.valid,q.valid,fun eq => no (eq.symm ▸ p.middle),
    fun eq => no (eq.symm ▸ q.middle),e,?_⟩
  obtain ⟨i,hi⟩ := g.some
  rcases r i hi with rfl|rfl
  · exact ⟨i,b,d,hi,p.middle,q.last,h.ab,h.ad,h.bd⟩
  · exact ⟨i,b,a,hi,p.middle,q.first,h.bd.symm,h.ad.symm,h.ab.symm⟩

private theorem edgeAgrees (h : Stick s a b d) (p : Three a b d u) (q : Three a b d v)
    (f : s.favors (atom a) u v) (g : s.favors (atom d) u v) (l : Edge a d x) :
    s.favors x u v := by
  obtain ⟨w,hw⟩ := l.valid.finite
  have e := (s.domain f.1).xy
  suffices ∀ z : Term I, (∀ i, 0 < weights z i → i = a ∨ i = d) →
      s.favors (weights z) u v by
    rw [← hw]
    exact this w (by rw [hw]; exact l.only)
  intro z
  induction z with
  | point i =>
    intro j
    rcases j i (pos_atom i) with rfl|rfl
    · exact f
    · exact g
  | joint m n ih jh =>
    intro j
    rw [weights_joint] at j ⊢
    have l := ih fun i r => j i ((valid_weights n).onLeft r)
    have r := jh fun i b => j i ((valid_weights m).onRight b)
    have k := s.agree l.1 r.1 (askEdge h p q e ((valid_weights m).pairing (valid_weights n)) j)
    exact ⟨k.1,k.2 l.2⟩

variable (c : Base s)

theorem favorsRank (h : Ask t x y) : s.favors t x y ↔ R c t x < R c t y := by
  rw [Laws.favors,recover c h,recover c h.rev,lt_iff_le_not_ge]

/-- After clearing four shares the new changes are 2(x+y) and 2(x+y)+(y-x). -/
private theorem adjust (p : Valid t) (l : Valid x) (r : Valid y)
    (e : c.proj (delta x y) ≠ 0) (g : R c t x ≤ R c t y) :
    R c t (pair x y) < R c t (pair (pair x y) y) := by
  have z := (signAt c p l r).mp g
  have b := c.model.move e (c.model.add z z)
  rw [← map_add, ← map_add] at b
  let w := delta t x + delta t y
  have i : (4:ℕ) • delta t (pair x y) = w+w := by
    unfold w
    rw [deltaEq p (l.pairing r),deltaEq p l,deltaEq p r]
    ext1
    simp only [AddSubgroup.coe_nsmul,AddSubgroup.coe_add,diff_eq,pair]
    module
  have j : (4:ℕ) • delta t (pair (pair x y) y) = w+w+delta x y := by
    unfold w
    rw [deltaEq p ((l.pairing r).pairing r),deltaEq p l,deltaEq p r,deltaEq l r]
    ext1
    simp only [AddSubgroup.coe_nsmul,AddSubgroup.coe_add,diff_eq,pair]
    module
  unfold R
  rw [← multLt c _ _ (show 0 < 4 by decide),i,j]
  exact b

private theorem loser (l : Valid x) (r : Valid y) (e : c.proj (delta x y) ≠ 0) :
    R c y (pair (pair x y) y) < R c y (pair x y) := by
  have a : delta y (pair x y) = -cut 1 (delta x y) := by
    rw [deltaEq r (l.pairing r),deltaEq l r]
    ext1
    simp only [diff_eq,AddSubgroup.coe_neg,cut_val,pair,share,pow_one]
    module
  have b : delta y (pair (pair x y) y) = cut 1 (delta y (pair x y)) := by
    rw [deltaEq r ((l.pairing r).pairing r),deltaEq r (l.pairing r)]
    ext1
    simp only [diff_eq,cut_val,pair,share,pow_one]
    module
  unfold R
  rw [b,a,cut_neg,even,even]
  have g := ray c (cutActive c (cutActive c e 1) 1) (show 1 < 2^1 by decide)
  simpa only [one_smul,cut_double] using g

private theorem together (p : Edge a d t) : Three a b d (pair (atom b) t) := by
  classical
  exact ⟨(atom_valid b).pairing p.valid, (atom_valid b).onRight p.first,
    p.valid.onLeft (pos_atom b), (atom_valid b).onRight p.last, fun i g => by
      by_cases e : b = i
      · exact .inr (.inl e.symm)
      have z : 0 < t i := by simpa [e] using g
      exact (p.only i z).imp_right Or.inr⟩

private theorem noAgreement (h : Stick s a b d) (p : Edge a d t)
    (o : (x = atom b ∧ y = t) ∨ (x = t ∧ y = atom b))
    (f : R c (atom a) x < R c (atom a) y) (g : R c (atom d) x ≤ R c (atom d) y) :
    False := by
  have l : Valid x := o.elim (fun z => z.1.symm ▸ atom_valid b) (fun z => z.1.symm ▸ p.valid)
  have r : Valid y := o.elim (fun z => z.2.symm ▸ p.valid) (fun z => z.2.symm ▸ atom_valid b)
  have e : c.proj (delta x y) ≠ 0 := fun eq => f.ne (nullAt c (atom_valid _) l r eq)
  let u := pair x y
  let v := pair u y
  have i : Three a b d u := by
    unfold u
    rcases o with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
    · exact together p
    · rw [pair_comm]; exact together p
  have j : Three a b d v := by
    refine ⟨i.valid.pairing r, r.onLeft i.first, r.onLeft i.middle, r.onLeft i.last, ?_⟩
    intro k wk
    apply i.only
    have pos : 0 ≤ x k := l.nn k
    simp only [v,u,pair_apply] at wk ⊢
    linarith
  have z := adjust c (atom_valid _) l r e f.le
  have ne : u ≠ v := fun eq => z.ne (congrArg (R c (atom a)) eq)
  have m := askAt h.ab h.ad h.bd i.valid j.valid i.middle j.last ne
  have n := askAt h.bd.symm h.ad.symm h.ab.symm i.valid j.valid i.middle j.first ne
  have k := askAt h.ab.symm h.bd h.ad i.valid j.valid i.first j.last ne
  have w := (favorsRank c m).mpr z
  have q := (favorsRank c n).mpr (adjust c (atom_valid _) l r e g)
  have yy : s.favors y u v := by
    rcases o with o|o
    · rw [o.2]; exact edgeAgrees h i j w q p
    · rw [o.2]; exact h.between u v ⟨i.valid,i.only⟩ ⟨j.valid,j.only⟩ m n k w q
  exact (loser c l r e).not_ge ((recover c (s.domain yy.1)).mp yy.1)

/-- The first and last rows of the table. The remaining possibility is a tie
at both ends. -/
theorem opposite (h : Stick s a b d) (p : Edge a d t) :
    (R c (atom a) (atom b) < R c (atom a) t → R c (atom d) t < R c (atom d) (atom b)) ∧
    (R c (atom a) t < R c (atom a) (atom b) → R c (atom d) (atom b) < R c (atom d) t) :=
  ⟨fun g => strictOf c (noAgreement c h p (.inl ⟨rfl,rfl⟩) g),
   fun g => strictOf c (noAgreement c h p (.inr ⟨rfl,rfl⟩) g)⟩

end ReasonProblem.Differences
