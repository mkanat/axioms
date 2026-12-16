import ReasonSpace.Representation.Comparison.Reduction

noncomputable section
namespace ReasonSpace.Paper
open Filter
variable {I : Type*} [Fintype I] {p q : W I} {z u : G I}

theorem Guard.both (a : Guard z u) (n : ℕ) : Guard (cut n z) (cut n u) :=
  ⟨cut_ne n a.nz,cut_ne n a.nu, by rw [← cut_sub];exact cut_ne n a.sub,
    by rw [← cut_add];exact cut_ne n a.add⟩

theorem Box.move (h : Box p z u) (g : Box q z u) : Box (pair p q) z u := by
  have e (x : G I) : atShift (pair p q) x = pair (atShift p x) (atShift q x) := by
    unfold pair atShift; module
  constructor <;> rw [e]
  exact h.lo.left g.lo.toValid
  exact h.hi.left g.hi.toValid
  exact h.nlo.left g.nlo.toValid
  exact h.nhi.left g.nhi.toValid

namespace Laws
variable (s : Laws I)

/-- §16. The extension at the two missing diagonals is a sign of
changes. No participant is ever asked about itself. -/
def B (p : W I) (z u : G I) : Prop :=
  z = 0 ∨ u = 0 ∨ ∃ i j, Box p (cut i z) (cut j u) ∧
    Guard (cut i z) (cut j u) ∧ s.slot p (cut i z) (cut j u)

theorem B_read (N : 3 ≤ Fintype.card I) (hp : Full p)
    {i j : ℕ} (h : Box p (cut i z) (cut j u)) (g : Guard (cut i z) (cut j u)) :
    s.B p z u ↔ s.slot p (cut i z) (cut j u) := by
  refine ⟨?_,fun r => .inr (.inr ⟨i,j,h,g,r⟩)⟩
  rintro (a|b|⟨k,l,t,d,r⟩)
  · exact (g.nz (by rw [a];ext1;simp [cut_val])).elim
  · exact (g.nu (by rw [b];ext1;simp [cut_val])).elim
  obtain ⟨m,f⟩ := (Guard.small (cut_ne k g.nz) (cut_ne l g.nu)).exists
  have e : Guard (cut m (cut i (cut k z))) (cut j (cut l u)) := by
    rwa [← cut_more i k,← cut_more j l,Nat.add_comm i k,Nat.add_comm j l,cut_more k i,cut_more l j]
  have a := s.slot_cuts N hp h g (i := m+k) (j := l) (by rw [cut_more];exact f)
  have b := s.slot_cuts N hp t d (i := m+i) (j := j) (by rw [cut_more];exact e)
  simp only [← cut_more] at a b
  rw [show m+k+i = m+i+k by omega,Nat.add_comm l j] at a
  exact a.mpr (b.mp r)

theorem B_cut (k : ℕ) : s.B p (cut k z) u ↔ s.B p z u := by
  have nz : cut k z = 0 ↔ z = 0 := ⟨fun h => (cut_inj k) (by rw [h];ext1;simp [cut_val]),
    fun h => by rw [h];ext1;simp [cut_val]⟩
  unfold B
  rw [nz]
  apply or_congr_right
  apply or_congr_right
  constructor
  · rintro ⟨i,j,h,g,r⟩
    exact ⟨i+k,j,by rw [cut_more];exact ⟨h,g,r⟩⟩
  rintro ⟨i,j,h,g,r⟩
  have t : Guard (cut k (cut i z)) (cut k (cut j u)) := g.both k
  have q := (h.cutL k).sym.cutL k
  have full : Full p := by
    have f := h.mean.left h.neg.mean.toValid
    rwa [show pair (atShift p (cut i z)) (atShift p (-cut i z)) = p by
      simp only [pair,atShift,AddSubgroup.coe_neg];module] at f
  have n := (s.domain r).three
  have v := (s.slot_cuts n full h g t).mp r
  refine ⟨i,k+j,?_⟩
  rw [← cut_more i k,Nat.add_comm i k,cut_more k i,cut_more k j]
  exact ⟨q.sym,t,v⟩

theorem B_sym (N : 3 ≤ Fintype.card I) (hp : Full p) : s.B p z u ↔ s.B p u z := by
  have imp (a b : G I) : s.B p a b → s.B p b a := by
    rintro (h|h|⟨i,j,t,d,r⟩)
    · exact .inr (.inl h)
    · exact .inl h
    exact .inr (.inr ⟨j,i,t.sym,d.sym,(s.slot_sym N hp t d).mp r⟩)
  exact ⟨imp z u,imp u z⟩

theorem B_cut₂ (N : 3 ≤ Fintype.card I) (hp : Full p) (k : ℕ) :
    s.B p z (cut k u) ↔ s.B p z u := by rw [s.B_sym N hp,s.B_cut,s.B_sym N hp]

theorem local_read (N : 3 ≤ Fintype.card I) (hp : Full p)
    (h : Box p z u) (g : Guard z u) : s.B p z u ↔ s.slot p z u :=
  s.B_read N hp (i := 0) (j := 0) h g

theorem local_neg (N : 3 ≤ Fintype.card I) (hp : Full p)
    (h : Box p z u) (g : Guard z u) :
    s.B p (-z) u ↔ s.r p (atShift p (z+u)) (atShift p (z-u)) :=
  (s.local_read N hp h.neg g.neg).trans (s.slot_neg N hp h g)

theorem B_reverse (N : 3 ≤ Fintype.card I) (hp : Full p) :
    s.B p (-z) u ↔ s.B p z (-u) := by
  by_cases a : z = 0
  · simp [a,B]
  by_cases b : u = 0
  · simp [b,B]
  obtain ⟨i,g⟩ := (Guard.small a b).exists
  obtain ⟨j,h⟩ := (hp.box (cut i z) u).exists
  have d := g.both j
  have r := s.local_neg N hp h d
  have t := s.local_read N hp h.sym.neg.sym d.sym.neg.sym
  unfold slot at t
  simp only [sub_neg_eq_add,← sub_eq_add_neg] at t
  rw [← s.B_cut (z := -z) i,← s.B_cut (z := z) i,← s.B_cut₂ N hp (u := -u) j,
      ← s.B_cut₂ N hp (u := u) j,← s.B_cut (z := cut i (-z)) j,← s.B_cut (z := cut i z) j,
      cut_neg,cut_neg,cut_neg]
  exact r.trans t.symm

theorem B_total (N : 3 ≤ Fintype.card I) (hp : Full p) (z u : G I) :
    s.B p z u ∨ s.B p (-z) u := by
  by_cases a : z = 0
  · exact .inl (.inl a)
  by_cases b : u = 0
  · exact .inl (.inr (.inl b))
  obtain ⟨i,g⟩ := (Guard.small a b).exists
  obtain ⟨j,h⟩ := (hp.box (cut i z) u).exists
  have d := g.both j
  rw [← s.B_cut (z := -z) i,← s.B_cut (z := z) i,← s.B_cut₂ N hp (u := u) j,← s.B_cut₂ N hp (u := u) j,
      ← s.B_cut (z := cut i (-z)) j,← s.B_cut (z := cut i z) j,cut_neg,cut_neg,
      s.local_read N hp h d,s.local_neg N hp h d]
  exact s.total (h.ask N hp d)
end Laws
end ReasonSpace.Paper
