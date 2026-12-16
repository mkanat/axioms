import ReasonSpace.Representation.Comparison.Move

noncomputable section
namespace ReasonSpace.Paper
open Filter
variable {I : Type*} [Fintype I] {p q : W I} {z u w : G I}
theorem half_ne (h : z ≠ 0) : half z ≠ 0 := cut_ne 1 h
theorem at_back (p : W I) (z : G I) : atShift (atShift p (-z)) z = p := by
  rw [at_add,neg_add_cancel,at_zero]
theorem pair_sum (p : W I) (z w : G I) :
    pair (atShift p (-z)) (atShift p (-w)) = atShift p (-half (z+w)) := by
  simp only [pair,atShift,AddSubgroup.coe_neg,AddSubgroup.coe_add,half_val];module

namespace Laws
variable (s : Laws I)

theorem test_at (N : 3 ≤ Fintype.card I) (hp : Full p) (hq : Full q)
    (a : Box q z u) (g : Guard z u) (e : atShift q z = p) :
    s.B p z u ↔ s.r q (atShift p (-u)) (atShift p u) := by
  rw [← s.move N hq hp e,s.local_read N hq a g]
  unfold slot
  rw [← e,at_add,at_add,sub_eq_add_neg]

theorem test_ask (N : 3 ≤ Fintype.card I) (hq : Full q)
    (a : Box q z u) (g : Guard z u) (e : atShift q z = p) :
    Ask q (atShift p (-u)) (atShift p u) := by
  rw [← e,at_add,at_add,← sub_eq_add_neg]
  exact a.ask N hq g

theorem add_small (N : 3 ≤ Fintype.card I) (hp : Full p)
    (hz : Guard z u) (hw : Guard w u) (hv : Guard (half (z+w)) u)
    (a : s.B p z u) (b : s.B p w u) : s.B p (z+w) u := by
  have good (v : G I) : ∀ᶠ i in atTop, Full (atShift p (-cut i v)) ∧
      Box (atShift p (-cut i v)) (cut i v) (cut i u) := by
    filter_upwards [hp.shift (-v),hp.shift (-v+(v-u)),hp.shift (-v+(v+u)),
      hp.shift (-v+ -(v-u)),hp.shift (-v+ -(v+u))] with i t c d e f
    simp only [cut_neg,cut_add,cut_sub] at *
    refine ⟨t,?_⟩
    constructor <;> rw [at_add] <;> assumption
  obtain ⟨i,⟨l,c⟩,⟨m,d⟩,r,f⟩ := ((good z).and ((good w).and (good (half (z+w))))).exists
  have read (v : G I) (g : Guard v u) (hl : Full (atShift p (-cut i v)))
      (box : Box (atShift p (-cut i v)) (cut i v) (cut i u)) :
      s.B p v u ↔ s.r (atShift p (-cut i v)) (atShift p (-cut i u)) (atShift p (cut i u)) := by
    rw [← s.B_cut i,← s.B_cut₂ N hp i]
    exact s.test_at N hp hl box (g.both i) (at_back ..)
  have e : pair (atShift p (-cut i z)) (atShift p (-cut i w)) = atShift p (-cut i (half (z+w))) := by
    rw [pair_sum,← cut_add,← cut_succ,cut_more i 1]
    rfl
  have h := (s.agree ((read _ hz l c).mp a) ((read _ hw m d).mp b)
    (by rw [e];exact test_ask N r f (hv.both i) (at_back ..))).1
  rw [e] at h
  exact (s.B_cut 1).mp ((read _ hv r f).mpr h)

theorem B_add (N : 3 ≤ Fintype.card I) (hp : Full p)
    (a : s.B p z u) (b : s.B p w u) : s.B p (z+w) u := by
  by_cases hz : z = 0
  · simpa [hz]
  by_cases hw : w = 0
  · simpa [hw]
  by_cases hu : u = 0
  · exact .inr (.inl hu)
  by_cases hv : z+w = 0
  · exact .inl hv
  obtain ⟨i,g,h,k⟩ := ((Guard.small hu hz).and
    ((Guard.small hu hw).and (Guard.small hu (half_ne hv)))).exists
  rw [← s.B_cut₂ N hp i] at a b ⊢
  exact s.add_small N hp g.sym h.sym k.sym a b

theorem B_null (N : 3 ≤ Fintype.card I) (hp : Full p) (z : G I)
    (h : s.B p (-z) z) (w : G I) : s.B p z w := by
  by_cases a : z = 0
  · exact .inl a
  by_cases b : w = 0
  · exact .inr (.inl b)
  obtain ⟨i,g⟩ := (Guard.small a b).exists
  have small (v : G I) (hv : v ≠ 0) : Guard (v+half v) (half v) := by
    have h2 : half v + half v = v := by ext1; simp only [AddSubgroup.coe_add,half_val];module
    have hh : v+v ≠ 0 := fun e => hv (by rw [← half_double v,e];ext1;simp)
    refine ⟨?_,half_ne hv,by rw [add_sub_cancel_right];exact hv,by rw [add_assoc,h2];exact hh⟩
    intro e
    have j : (3:ℝ) • v.val = 0 := by
      calc _ = (2:ℝ) • (v+half v).val := by rw [AddSubgroup.coe_add,half_val];module
           _ = 0 := by rw [e];simp
    exact smul_ne_zero (by norm_num : (3:ℝ) ≠ 0) (fun f => hv (Subtype.ext f)) j
  have near : ∀ᶠ n in atTop, Box (atShift p (cut n (cut i z))) (-(cut n (cut i z))) (cut n w) := by
    let v := cut i z
    filter_upwards [hp.shift (v+(-v-w)),hp.shift (v+(-v+w)),
      hp.shift (v+ -(-v-w)),hp.shift (v+ -(-v+w))] with n j k l m
    simp only [cut_neg,cut_add,cut_sub] at *
    constructor <;> rw [at_add] <;> assumption
  obtain ⟨n,c,d,f⟩ := (near.and ((hp.shift (cut i z)).and (hp.box (cut i z + half (cut i z)) (half (cut i z))))).exists
  let v := cut n (cut i z)
  let y := cut n w
  have vn : v ≠ 0 := cut_ne n g.nz
  have gn : Guard v y := g.both n
  have gh := small (half v) (half_ne vn)
  have t : Box p (half v + half (half v)) (half (half v)) := by
    have k : cut n (half (cut i z)) = half v :=
      (cut_more n 1 _).symm.trans (cut_succ ..)
    rw [cut_add,k] at f
    have eq (u : G I) : half (v+u) = half v + half u := by ext1;simp [smul_add]
    have r := (f.halve.sym.halve).sym
    rwa [eq] at r
  have j : s.B p (-(half v + half (half v))) (half (half v)) := by
    have base : s.B p (-v) (half (half v)) := by
      rw [show half (half v) = cut 2 v by rfl,s.B_cut₂ N hp]
      unfold v
      rw [← cut_neg,← cut_neg,s.B_cut,s.B_cut,s.B_cut₂ N hp,s.B_cut₂ N hp]
      exact h
    have aux : s.B p (-half v) (half (half v)) :=
      by rw [show -half v = cut 1 (-v) by rw [cut_neg];rfl,s.B_cut];exact base
    rw [neg_add]
    exact s.B_add N hp aux (by
      rw [show -half (half v) = cut 1 (-half v) by rw [cut_neg];rfl,s.B_cut]; exact aux)
  have ht := (s.local_neg N hp t gh).mp j
  rw [show half v + half (half v) + half (half v) = v by ext1;simp only [AddSubgroup.coe_add,half_val];module,
    add_sub_cancel_right, pair_half, pair_comm] at ht
  have e : SameAnswers s.r p (atShift p v) :=
    of_not_not fun k => s.closer (s.domain ht).rev k ht
  have ap := c.ask N d gn.neg
  change Ask (atShift p v) (atShift (atShift p v) (-v-y)) (atShift (atShift p v) (-v+y)) at ap
  have first : atShift (atShift p v) (-v-y) = atShift p (-y) := by rw [at_add];congr 1;abel
  have last : atShift (atShift p v) (-v+y) = atShift p y := by rw [at_add,add_neg_cancel_left]
  rw [first,last] at ap
  have pl := hp.ask N ap.second ap.first (at_ne _ gn.nu).symm
    (at_ne _ (neg_ne_zero.mpr gn.nu)).symm ap.xy.symm
  have mean : pair (atShift p y) (atShift p (-y)) = p := by
    simp only [pair,atShift,AddSubgroup.coe_neg];module
  have tie := (e.1 _ _ pl ap.rev).mp (by
    have h0 := s.balance (x := atShift p y) (y := atShift p (-y)) (by rw [mean];exact pl)
    rw [mean] at h0;exact h0)
  have k := s.local_neg N d c gn.neg
  change s.B (atShift p v) (- -v) y ↔ s.r (atShift p v) (atShift (atShift p v) (-v+y))
    (atShift (atShift p v) (-v-y)) at k
  rw [first,last,neg_neg,← s.move N hp d rfl] at k
  have t' := k.mpr tie
  unfold v y at t'
  rwa [s.B_cut,s.B_cut,s.B_cut₂ N hp] at t'
end Laws
end ReasonSpace.Paper
