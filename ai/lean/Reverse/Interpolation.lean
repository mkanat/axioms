import Reverse.Levels

/-!
# Interpolation with three rank classes

Split the differences into tied classes U, M and W, in increasing order.
Reserve a spanning tree within each class and one edge across each adjacent
pair for the prior answers. A disjoint second set of the same form suffices
for the target answers. Comparisons from U to W can then be included or
omitted one at a time.
-/

namespace Reverse
open Finset Inference

namespace Interpolation

variable {U M W D : Finset V} {K A B C : Finset Q} {r s : V → ℝ} {p q : Q}

/-- A connected set of ties forces every tie inside the class. -/
private theorem tied (conn : Connected U A) (sub : A ⊆ questions U)
    (agree : Agrees r s A) {t : ℝ} (level : ∀ x ∈ U, r x = t)
    ⦃x y : V⦄ (hx : x ∈ U) (hy : y ∈ U) : s x = s y := by
  classical
  let S := U.filter (fun v => s x = s v)
  have closed : Closed (fun _ => 0) A S := by
    intro e he a b j ha _
    obtain ⟨h₁,h₂⟩ := mem_product.mp (mem_filter.mp (sub he)).1
    have eq := (level _ h₁).trans (level _ h₂).symm
    have same := agree e he
    have t := le_antisymm (same.1.mp eq.le) (same.2.mp eq.ge)
    have h := (mem_filter.mp ha).2
    rcases j with rfl | rfl
    · exact mem_filter.mpr ⟨h₂,h.trans t⟩
    · exact mem_filter.mpr ⟨h₁,h.trans t.symm⟩
  exact (mem_filter.mp (conn S closed x hx (mem_filter.mpr ⟨hx,rfl⟩) hy)).2

/-- A single comparison between tied classes determines the order of the classes. -/
private theorem bridge (edge : p ∈ cross U M) (agree : Same r s p.1 p.2)
    {u m : ℝ} (lo : ∀ x ∈ U, r x = u) (hi : ∀ y ∈ M, r y = m) (lt : u < m)
    (left : ∀ ⦃x y⦄, x ∈ U → y ∈ U → s x = s y)
    (right : ∀ ⦃x y⦄, x ∈ M → y ∈ M → s x = s y)
    ⦃x y⦄ (hx : x ∈ U) (hy : y ∈ M) : s x < s y := by
  have step {a b} (ha : a ∈ U) (hb : b ∈ M) (h : Same r s a b) : s x < s y := by
    rw [left hx ha, right hy hb]
    apply lt_of_not_ge
    rw [← h.2, lo _ ha, hi _ hb]
    exact lt.not_ge
  rcases (mem_filter.mp edge).2 with h|h
  · exact step h.1 h.2 agree
  · exact step h.2 h.1 agree.symm

private theorem determines (part : D = U ∪ M ∪ W)
    (um : Disjoint U M) (uw : Disjoint U W) (mw : Disjoint M W)
    (a : A ⊆ questions U) (b : B ⊆ questions M) (c : C ⊆ questions W)
    (ua : Connected U A) (mb : Connected M B) (wc : Connected W C)
    (up : p ∈ cross U M) (mq : q ∈ cross M W)
    (ha : A ⊆ K) (hb : B ⊆ K) (hc : C ⊆ K) (hp : p ∈ K) (hq : q ∈ K) :
    Describes (levels U M) K (D ×ˢ D) := by
  intro e he s agree
  have u : ∀ x ∈ U, levels U M x = 0 := fun x hx => by simp [levels,hx]
  have m : ∀ x ∈ M, levels U M x = 1 :=
    fun x hx => by simp [levels,hx,disjoint_left.mp um.symm hx]
  have w : ∀ x ∈ W, levels U M x = 2 :=
    fun x hx => by simp [levels,disjoint_left.mp uw.symm hx,disjoint_left.mp mw.symm hx]
  have tu := tied ua a (fun e he => agree e (ha he)) u
  have tm := tied mb b (fun e he => agree e (hb he)) m
  have tw := tied wc c (fun e he => agree e (hc he)) w
  have lm := bridge up (agree p hp) u m zero_lt_one tu tm
  have mh := bridge mq (agree q hq) m w one_lt_two tm tw
  have mid : M.Nonempty := by
    rcases (mem_filter.mp up).2 with h|h
    · exact ⟨_,h.2⟩
    · exact ⟨_,h.1⟩
  obtain ⟨z,hz⟩ := mid
  have lh : ∀ ⦃x y⦄, x ∈ U → y ∈ W → s x < s y :=
    fun _ _ h k => (lm h hz).trans (mh hz k)
  obtain ⟨hx,hy⟩ := mem_product.mp he
  rw [part] at hx hy
  simp only [mem_union] at hx hy
  unfold Same
  rcases hx with (hx|hx)|hx <;> rcases hy with (hy|hy)|hy
  · simp [u _ hx,u _ hy,tu hx hy]
  · simp [u _ hx,m _ hy,(lm hx hy).le,(lm hx hy).not_ge]
  · simp [u _ hx,w _ hy,(lh hx hy).le,(lh hx hy).not_ge]
  · simp [m _ hx,u _ hy,(lm hy hx).le,(lm hy hx).not_ge]
  · simp [m _ hx,m _ hy,tm hx hy]
  · simp [m _ hx,w _ hy,(mh hx hy).le,(mh hx hy).not_ge]
  · simp [w _ hx,u _ hy,(lh hy hx).le,(lh hy hx).not_ge]
  · simp [w _ hx,m _ hy,(mh hy hx).le,(mh hy hx).not_ge]
  · simp [w _ hx,w _ hy,tw hx hy]

private theorem supporting_size (part : D = U ∪ M ∪ W)
    (um : Disjoint U M) (uw : Disjoint U W) (mw : Disjoint M W)
    (a : A.card + 1 = U.card) (b : B.card + 1 = M.card) (c : C.card + 1 = W.card)
    (prior : K = insert p (insert q (A ∪ B ∪ C)))
    (h : Describes r K (D ×ˢ D)) : K.card + 1 = D.card := by
  have conn : Connected D (D ×ˢ D) := by
    intro S closed x hx hs y hy
    exact closed (x,y) (mem_product.mpr ⟨hx,hy⟩) x y (.inl rfl) hs le_rfl
  have lb := minimum_lower conn h
  have ub : K.card ≤ A.card + B.card + C.card + 2 := by
    rw [prior]
    have := card_insert_le p (insert q (A ∪ B ∪ C))
    have := card_insert_le q (A ∪ B ∪ C)
    have := card_union_le (A ∪ B) C
    have := card_union_le A B
    omega
  rw [part,card_union_of_disjoint (disjoint_union_left.mpr ⟨uw,mw⟩),
      card_union_of_disjoint um] at lb ⊢
  omega

/-- The prior questions and the optional U-W questions are disjoint.
The unused spanning trees and bridges lie outside both sets. -/
private theorem reserve (um : Disjoint U M) (uw : Disjoint U W) (mw : Disjoint M W)
    (a : A ⊆ questions U) (b : B ⊆ questions M) (c : C ⊆ questions W)
    (up : p ∈ cross U M) (mq : q ∈ cross M W)
    (prior : K = insert p (insert q (A ∪ B ∪ C))) {R : Finset Q} (omitSub : R ⊆ cross U W) {e : Q}
    (target : e ∈ questions U \ A ∨ e ∈ questions M \ B ∨ e ∈ questions W \ C ∨
      e ∈ cross U M ∧ e ≠ p ∨ e ∈ cross M W ∧ e ≠ q ∨ e ∈ cross U W ∧ e ∉ R) :
    e ∉ K ∧ e ∉ R := by
  subst K
  have ab := (disjoint_left.mp um) (a := e.1)
  have ac := (disjoint_left.mp uw) (a := e.1)
  have bc := (disjoint_left.mp mw) (a := e.1)
  have ab' := (disjoint_left.mp um) (a := e.2)
  have ac' := (disjoint_left.mp uw) (a := e.2)
  have bc' := (disjoint_left.mp mw) (a := e.2)
  have ae : e ∈ A → e ∈ questions U := fun h => a h
  have be : e ∈ B → e ∈ questions M := fun h => b h
  have ce : e ∈ C → e ∈ questions W := fun h => c h
  have re : e ∈ R → e ∈ cross U W := fun h => omitSub h
  simp only [mem_sdiff,mem_insert,mem_union] at *
  simp only [questions,cross,mem_filter,mem_product,mem_union] at *
  grind


/-- Choose a cardinality and leave exactly the needed number of U-W
comparisons out of the target set. -/
theorem construct {k : ℕ} (part : D = U ∪ M ∪ W)
    (um : Disjoint U M) (uw : Disjoint U W) (mw : Disjoint M W)
    (a : DoubleTree U) (b : DoubleTree M) (c : DoubleTree W)
    (e : 2 ≤ (cross U M).card) (f : 2 ≤ (cross M W).card)
    (lo : (questions D).card + 1 ≤ k + D.card + (cross U W).card)
    (hi : k + D.card ≤ (questions D).card + 1) :
    ∃ T K : Finset Q, T ⊆ questions D ∧ T.card = k ∧ K ⊆ questions D ∧
      Disjoint K T ∧ K.card + 1 = D.card ∧
      Describes (levels U M) K (D ×ˢ D) ∧ Describes (levels U M) T (D ×ˢ D) ∧
      (∀ e ∈ questions D \ (K ∪ T),
        (levels U M e.1 = 0 ∧ levels U M e.2 = 2) ∨
        (levels U M e.1 = 2 ∧ levels U M e.2 = 0)) ∧
      ∃ v ∈ D, levels U M v = 1 := by
  obtain ⟨_,A,ha,ca,connA,otherA⟩ := a
  obtain ⟨⟨v,hv⟩,B,hb,cb,connB,otherB⟩ := b
  obtain ⟨_,C,hc,cc,connC,otherC⟩ := c
  obtain ⟨p,hp,p',hp',np⟩ := one_lt_card.mp e
  obtain ⟨q,hq,q',hq',nq⟩ := one_lt_card.mp f
  have du : U ⊆ D := by rw [part]; exact subset_union_left.trans subset_union_left
  have dm : M ⊆ D := by rw [part]; exact subset_union_right.trans subset_union_left
  have dw : W ⊆ D := by rw [part]; exact subset_union_right
  let K := insert p (insert q (A ∪ B ∪ C))
  have prior : K ⊆ questions D := by
    refine insert_subset (questions_mono (union_subset du dm) (mem_filter.mp hp).1)
      (insert_subset (questions_mono (union_subset dm dw) (mem_filter.mp hq).1) ?_)
    exact union_subset (union_subset (ha.trans (questions_mono du))
      (hb.trans (questions_mono dm))) (hc.trans (questions_mono dw))
  have kp : Describes (levels U M) K (D ×ˢ D) :=
    determines part um uw mw ha hb hc connA connB connC hp hq
      (by unfold K; grind) (by unfold K; grind) (by unfold K; grind)
      (by simp [K]) (by simp [K])
  have size := supporting_size part um uw mw ca cb cc (p := p) (q := q) (show K = _ from rfl) kp
  obtain ⟨R,subR,sizeR⟩ := exists_subset_card_eq (show
      (questions D).card + 1 - (k + D.card) ≤ (cross U W).card by omega)
  let T := (questions D \ K) \ R
  have qUW := questions_mono (union_subset du dw)
  have no : R ⊆ questions D \ K := by
    intro e he
    have re := subR he
    apply mem_sdiff.mpr
    refine ⟨qUW (mem_filter.mp re).1,?_⟩
    exact (reserve um uw mw ha hb hc hp hq (show K = _ from rfl)
      (empty_subset _) (e := e) (by simp [re])).1
  have cardT : T.card = k := by
    unfold T
    rw [card_sdiff_of_subset no, card_sdiff_of_subset prior]
    omega
  have dis : Disjoint K T :=
    disjoint_left.mpr fun _ h ht => (mem_sdiff.mp (mem_sdiff.mp ht).1).2 h
  have keep {e : Q} (d : e ∈ questions D) (target :
      e ∈ questions U \ A ∨ e ∈ questions M \ B ∨ e ∈ questions W \ C ∨
      e ∈ cross U M ∧ e ≠ p ∨ e ∈ cross M W ∧ e ≠ q ∨ e ∈ cross U W ∧ e ∉ R) :
      e ∈ T := by
    obtain ⟨h₁,h₂⟩ := reserve um uw mw ha hb hc hp hq (show K = _ from rfl) subR target
    exact mem_sdiff.mpr ⟨mem_sdiff.mpr ⟨d,h₁⟩,h₂⟩
  have tp : Describes (levels U M) T (D ×ˢ D) := by
    refine determines part um uw mw sdiff_subset sdiff_subset sdiff_subset
      otherA otherB otherC hp' hq' ?_ ?_ ?_ ?_ ?_
    · exact fun _ h => keep (questions_mono du (mem_sdiff.mp h).1) (.inl h)
    · exact fun _ h => keep (questions_mono dm (mem_sdiff.mp h).1) (.inr (.inl h))
    · exact fun _ h => keep (questions_mono dw (mem_sdiff.mp h).1) (.inr (.inr (.inl h)))
    · exact keep (questions_mono (union_subset du dm) (mem_filter.mp hp').1)
        (.inr (.inr (.inr (.inl ⟨hp',np.symm⟩))))
    · exact keep (questions_mono (union_subset dm dw) (mem_filter.mp hq').1)
        (.inr (.inr (.inr (.inr (.inl ⟨hq',nq.symm⟩)))))
  refine ⟨T,K,sdiff_subset.trans sdiff_subset,cardT,prior,dis,size,kp,tp,?_,v,dm hv,?_⟩
  · intro e he
    have er : e ∈ R := by
      simp only [T,mem_sdiff,mem_union] at he
      tauto
    have levelW : ∀ x ∈ W, levels U M x = 2 :=
      fun x hx => by simp [levels,disjoint_left.mp uw.symm hx,disjoint_left.mp mw.symm hx]
    rcases (mem_filter.mp (subR er)).2 with h|h
    · exact .inl ⟨by simp [levels,h.1],levelW _ h.2⟩
    · exact .inr ⟨levelW _ h.1,by simp [levels,h.2]⟩
  · simp [levels,hv,disjoint_left.mp um.symm hv]

end Interpolation

/-- All target counts between omitting every bottom-to-top comparison and
omitting none have a unique shortest reconstruction. -/
theorem interpolate {n k : ℕ} {D U M W : Finset V} (sub : D ⊆ diffs n)
    (part : D = U ∪ M ∪ W) (um : Disjoint U M) (uw : Disjoint U W) (mw : Disjoint M W)
    (a : DoubleTree U) (b : DoubleTree M) (c : DoubleTree W)
    (e : 2 ≤ (cross U M).card) (f : 2 ≤ (cross M W).card)
    (lo : (questions D).card + 1 ≤ k + D.card + (cross U W).card)
    (hi : k + D.card ≤ (questions D).card + 1) : RankPossible n k := by
  obtain ⟨T,K,t,card,p,dis,size,kp,tp,skip,mid⟩ :=
    Interpolation.construct part um uw mw a b c e f lo hi
  exact levels_possible sub t card p dis size kp tp skip mid

end Reverse
