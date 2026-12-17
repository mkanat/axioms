import ReasonProblem.Diagrams.Subsets

/-! The numbers of the first occurrences of different members are
different. If they are unbounded, repeatedly take the next one. The
iteration gives a relation, with no simultaneous selection of values. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax Current Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Least (P : Count → Prop) (i : Count) := P i ∧ ∀ j, P j → i ≤ₙ j

theorem minimum (em : ∀ Q : Prop, Q ∨ ¬Q) {P : Count → Prop}
    (e : ∃ i, P i) : ∃ i, Least P i := by
  obtain ⟨i,t⟩ := e
  revert t
  apply descend (fun j => P j → ∃ i, Least P i) _ i
  intro j ih p
  rcases em (∃ k, k <ₙ j ∧ P k) with ⟨k,h,m⟩|none
  · exact ih k h m
  exact ⟨j,p,fun k m => (split_order k j).resolve_left fun h => none ⟨k,h,m⟩⟩

theorem Least.unique {P : Count → Prop} {i j : Count} (e : Least P i) (h : Least P j) :
    i = j := (e.2 _ h.1).same (h.2 _ e.1)

def First (a : Name) (i : Count) :=
  a.child i ∧ ∀ j, a.child j → a.node j ≈ᵈ a.node i → i ≤ₙ j

theorem First.unique {a : Name} {i j : Count} (h : First a i) (k : First a j)
    (e : a.node i ≈ᵈ a.node j) : i = j :=
  (h.2 j k.1 e.symm).same (k.2 i h.1 e)

theorem first_occurrence (em : ∀ Q : Prop, Q ∨ ¬Q) {a x : Name} (m : x ∈ᵈ a) :
    ∃ i, First a i ∧ x ≈ᵈ a.node i := by
  obtain ⟨i,⟨p,t⟩,least⟩ := minimum em (P := fun i => a.child i ∧ x ≈ᵈ a.node i) m
  exact ⟨i,⟨p,fun j q e => least j ⟨q,t.trans e.symm⟩⟩,t⟩

def Successive (P : Count → Prop) (R : Count → Prop) (i : Count) :=
  ∃ j, R j ∧ Least (fun k => P k ∧ j <ₙ k) i

def Position (P : Count → Prop) := Attach.iterate (Least P) (Successive P)

variable {P : Count → Prop} {i j n m : Count}

theorem at_position (p : Position P n i) : P i := by
  rcases Arithmetic.split n with h|⟨k,h⟩
  · rw [h] at p
    exact (show Least P i from p).1
  rw [h] at p
  obtain ⟨_,_,g⟩ := (show Successive P (Position P k) i from p)
  exact g.1.1

theorem different_positions (p : Position P n i) (q : Position P m i) : n = m := by
  refine Attach.every (fun n => ∀ m i, Position P n i → Position P m i → n = m) ?_ ?_ n m i p q
  · intro m i a b
    rcases Arithmetic.split m with rfl|⟨l,rfl⟩
    · rfl
    obtain ⟨j,t,g⟩ := (show Successive P (Position P l) i from b)
    exact ((show Least P i from a).2 _ (at_position t) |>.not_lt g.1.2).elim
  intro k ih m i a b
  obtain ⟨j,t,g⟩ := (show Successive P (Position P k) i from a)
  rcases Arithmetic.split m with rfl|⟨l,rfl⟩
  · exact ((show Least P i from b).2 _ (at_position t) |>.not_lt g.1.2).elim
  obtain ⟨u,w,h⟩ := (show Successive P (Position P l) i from b)
  have same : j = u := by
    rcases split_order j u with e|e
    · exact ((g.2 u ⟨at_position w,e⟩).not_lt h.1.2).elim
    rcases e.cases with rfl|d
    · rfl
    exact ((h.2 j ⟨at_position t,d⟩).not_lt g.1.2).elim
  exact congrArg next (ih l j t (same.symm ▸ w))

theorem positions (em : ∀ Q : Prop, Q ∨ ¬Q) (many : ∀ j, ∃ k, P k ∧ j <ₙ k) :
    ∀ n, ∃ i, Position P n i := by
  apply Attach.every (fun n => ∃ i, Position P n i)
  · obtain ⟨i,p,_⟩ := many zero
    exact minimum em ⟨i,p⟩
  rintro n ⟨j,t⟩
  obtain ⟨k,q⟩ := minimum em (P := fun i => P i ∧ j <ₙ i) (many j)
  exact ⟨k,j,t,q⟩

theorem infinite_series (em : ∀ Q : Prop, Q ∨ ¬Q) {a : Name} (infinite : ¬Bounded a) :
    ∃ R, Series a R := by
  have many (j : Count) : ∃ i, First a i ∧ j <ₙ i := by
    rcases em (∃ i, First a i ∧ j <ₙ i) with h|h
    · exact h
    apply False.elim
    apply infinite
    refine ⟨next j,fun x m => ?_⟩
    obtain ⟨i,p,t⟩ := first_occurrence em m
    exact ⟨i,lt_next.mpr ((split_order j i).resolve_left fun k => h ⟨i,p,k⟩),p.1,t⟩
  refine ⟨fun n x => ∃ i, Position (First a) n i ∧ x ≈ᵈ a.node i,?_,?_⟩
  · intro n
    obtain ⟨i,t⟩ := positions em many n
    exact ⟨a.node i,⟨i,t,.refl _⟩,child_mem (at_position t).1⟩
  rintro n m x y ⟨i,t,u⟩ ⟨j,w,v⟩ e
  have k := (at_position t).unique (at_position w) (u.symm.trans (e.trans v))
  exact different_positions t (k.symm ▸ w)

theorem power_iff (em : ∀ Q : Prop, Q ∨ ¬Q) (a : Name) :
    (∃ b, Power a b) ↔ Bounded a := by
  refine ⟨?_,fun h => ⟨_,bounded_power em h⟩⟩
  rintro ⟨b,p⟩
  rcases em (Bounded a) with h|h
  · exact h
  obtain ⟨_,s⟩ := infinite_series em h
  exact (unbounded s b fun x => (p x).mpr).elim

end ReasonProblem.Diagrams
