import ReasonProblem.Diagrams.Inclusion

/-! Eliminate the quantifier over relations in Sub. At a fixed finite height
the only inputs to recursive comparisons are listed subdescriptions and child
labels of the old diagrams. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Quantity CollectionOrderSyntax

def Next (P : Value → Prop) (a : Value) :=
  (∀ u, Point u a → P u) ∧ ∀ g, Arg g a → P g

def Below := Attach.iterate (fun x : Value => ¬x.fresh) Next

variable {n m : Count} {x y z a b : Value}

theorem plain_below (q : ¬x.fresh) (n : Count) : Below n x := by
  rcases Arithmetic.split n with rfl|⟨k,rfl⟩
  · exact q
  exact ⟨fun _ p => (q (point_data p).2).elim,fun _ p => (q (arg_data p).2.1).elim⟩

theorem higher (le : n ≤ₙ m) (a : Below n x) : Below m x := by
  revert m x
  apply Attach.every (fun n => ∀ m x, n ≤ₙ m → Below n x → Below m x)
  · exact fun m _ _ h => plain_below h m
  intro k ih m x p t
  rcases Arithmetic.split m with rfl|⟨j,rfl⟩
  · exact (not_lt_zero _ p).elim
  have s : Next (Below k) x := t
  exact ⟨fun u h => ih _ _ p.lower (s.1 u h),fun u h => ih _ _ p.lower (s.2 u h)⟩

theorem join_height (p : Below n a) (q : Below n b) : Below n (combine a b) := by
  rcases Arithmetic.split n with rfl|⟨i,rfl⟩
  · exact fun (h : a.fresh ∨ b.fresh) => h.elim p q
  have h : Next (Below i) a := p
  have k : Next (Below i) b := q
  exact ⟨fun u t => (point_combine.mp t).elim (h.1 _) (k.1 _),
    fun u t => (arg_combine.mp t).elim (h.2 _) (k.2 _)⟩

theorem height (a : Value) : ∃ n, Below n a := by
  apply build (fun a => ∃ n, Below n a) _ _ _ _ a
  · exact fun _ => ⟨zero,id⟩
  · rintro u h ⟨n,p⟩
    exact ⟨next n,fun _ e => ((point_entry h).mp e).symm ▸ p,fun _ e => e.elim⟩
  · rintro u h ⟨n,p⟩
    exact ⟨next n,fun _ e => e.elim,fun _ e => ((arg_power h).mp e).symm ▸ p⟩
  rintro u v ⟨n,p⟩ ⟨m,q⟩
  exact ⟨plus n m,join_height (higher (le_sum _ _) p) (higher (le_sum_right _ _) q)⟩

def Local (R : Rel) (a b : Value) :=
  (∀ i, a.body.child i → Pass R (old (a.body.node i)) b) ∧
  (∀ u, Point u a → Pass R u b) ∧
  (∀ g, Arg g a → ∃ h, Arg h b ∧ R g h)

theorem local_sub : Local Sub a b ↔ Sub a b := by
  constructor
  · rintro ⟨h,p,q⟩
    apply close
    refine ⟨?_,q⟩
    rintro x (⟨s,i,t,e⟩|k)
    · have j := (from_body s).trans (eqv_old.mpr e)
      exact j.symm.left (h _ t)
    exact p x k
  intro h
  exact ⟨fun i t => h.direct (.inl ⟨id,child_mem t⟩),fun u t => h.direct (.inr t),h.out.2⟩

def evaluate := Attach.iterate (fun a b : Value => Includes a.body b.body) Local

theorem pass_iff {R S : Rel} (ih : ∀ a b, Below n a → Below n b → (R a b ↔ S a b))
    (p : Below n x) (q : Next (Below n) b) : Pass R x b ↔ Pass S x b :=
  or_congr Iff.rfl (or_congr
    (exists_congr fun v => and_congr_right fun t =>
      and_congr (ih _ _ p (q.1 v t)) (ih _ _ (q.1 v t) p))
    (exists_congr fun v => and_congr_right fun t => ih _ _ p (q.2 v t)))

theorem evaluated : ∀ n a b, Below n a → Below n b → (evaluate n a b ↔ Sub a b) := by
  apply Attach.every (fun n => ∀ a b, Below n a → Below n b → (evaluate n a b ↔ Sub a b))
  · exact fun _ _ p q => ⟨fun h => plain_sub p h,fun h => h.in_body q⟩
  intro k ih a b p q
  have u : Next (Below k) a := p
  have v : Next (Below k) b := q
  refine Iff.trans (a := Local (evaluate k) a b) ?_ local_sub
  refine and_congr (forall_congr' fun i => imp_congr_right fun _ =>
    pass_iff ih (plain_below (x := old (a.body.node i)) id k) v) ?_
  refine and_congr (forall_congr' fun t => imp_congr_right fun h =>
    pass_iff ih (u.1 t h) v) ?_
  exact forall_congr' fun g => imp_congr_right fun h => exists_congr fun z =>
    and_congr_right fun r => ih _ _ (u.2 _ h) (v.2 _ r)

theorem finite_test (x y : Value) :
    ∃ n, (evaluate n x y ↔ Sub x y) ∧ (evaluate n y x ↔ Sub y x) ∧
      (Pass (evaluate n) x y ↔ Inside x y) := by
  obtain ⟨i,p⟩ := height x
  obtain ⟨j,q⟩ := height y
  have a := higher (le_sum i j) p
  have b := higher (le_sum_right i j) q
  exact ⟨_,evaluated _ _ _ a b,evaluated _ _ _ b a,
    pass_iff (evaluated _) a (higher (le_next _) b)⟩

end ReasonProblem.Diagrams.Extended
