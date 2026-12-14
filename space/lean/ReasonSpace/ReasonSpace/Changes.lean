import ReasonSpace.Grouping

/-! The linear operations below are on lists of participations only.
None is an operation on ordinal degrees. -/
noncomputable section
namespace ReasonSpace
variable {P E D : Type*} [LinearOrder D] [OrderBot D]

/-- Complete stage on the given labels, with only the generated effects. -/
structure Stage (P E D : Type*) [LinearOrder D] [OrderBot D] extends System E D where
  p : P → E
  distinct : Function.Injective p
  generated_by : Function.Surjective (Term.eval j p)

theorem Stage.grouping (s : Stage P E D) (a b : Term P) (h : weights a = weights b) :
    a.eval s.j s.p = b.eval s.j s.p := s.toGrouping.lists s.p a b h

def Represents (v : P → ℝ) (n : ℕ) (a b : Term P) :=
  (2:ℝ)^n • (weights a - weights b) = v

/-- Changes representable at every sufficiently fine reduction. -/
def changes (P : Type*) [Nonempty P] : AddSubgroup (P → ℝ) where
  carrier := {v | ∃ k : ℕ, ∀ n ≥ k, ∃ a b, Represents v n a b}
  zero_mem' := by
    obtain ⟨p⟩ := ‹Nonempty P›
    exact ⟨0,fun n _ => ⟨.point p,.point p,by simp [Represents]⟩⟩
  add_mem' := by
    rintro v w ⟨k,h⟩ ⟨l,g⟩
    refine ⟨max k l+1,?_⟩
    rintro (_|n) hn
    · omega
    obtain ⟨a,b,e⟩ := h n (by omega)
    obtain ⟨c,d,f⟩ := g n (by omega)
    refine ⟨.joint a c,.joint b d,?_⟩
    unfold Represents at *
    rw [← e, ← f, fork, fork, pow_succ]
    module
  neg_mem' := by
    rintro v ⟨k,h⟩
    refine ⟨k,fun n hn => ?_⟩
    obtain ⟨a,b,e⟩ := h n hn
    exact ⟨b,a,by unfold Represents at *; rw [← e, ← smul_neg, neg_sub]⟩

variable [Nonempty P]
abbrev Change (P : Type*) [Nonempty P] := ↥(changes P)

omit [Nonempty P] in
theorem reduce {v : P → ℝ} {n : ℕ} {a b : Term P} (h : Represents v n a b) (c : Term P) :
    Represents v (n+1) (.joint a c) (.joint b c) := by
  unfold Represents at *
  rw [← h, fork, fork, pow_succ]
  module

def delta (a b : Term P) : Change P :=
  ⟨weights a - weights b,0,fun n _ => by
    induction n with
    | zero => exact ⟨a,b,by simp [Represents]⟩
    | succ k ih =>
      obtain ⟨c,d,h⟩ := ih (Nat.zero_le k)
      exact ⟨_,_,reduce h a⟩⟩

namespace Stage
variable (s : Stage P E D)
abbrev val := Term.eval s.j s.p
abbrev size (a b : Term P) := s.d (s.val a) (s.val b)

omit [Nonempty P] in
theorem base_independent {v : P → ℝ} {n : ℕ} {a b c d : Term P}
    (h : Represents v n a b) (k : Represents v n c d) : s.size a b = s.size c d := by
  have e := smul_right_injective (P → ℝ) (by positivity : (2:ℝ)^n ≠ 0) (h.trans k.symm)
  have eq := s.grouping (.joint a d) (.joint c b) (by
    rw [fork,fork,(sub_eq_sub_iff_add_eq_add.mp e)])
  change s.j (s.val a) (s.val d) = s.j (s.val c) (s.val b) at eq
  apply s.mono.injective
  unfold size
  rw [← s.halve _ _ (s.val d), ← s.halve (s.val c) _ (s.val b), eq, s.comm (s.val b)]

omit [Nonempty P] in
theorem lift_pair {v : P → ℝ} {n : ℕ} {a b : Term P}
    (h : Represents v n a b) (k : ℕ) :
    ∃ c d, Represents v (n+k) c d ∧ s.size c d = s.shrink^[k] (s.size a b) := by
  induction k with
  | zero => exact ⟨a,b,h,rfl⟩
  | succ k ih =>
    obtain ⟨c,d,hc,hd⟩ := ih
    refine ⟨_,_,reduce hc a,?_⟩
    rw [Function.iterate_succ_apply', ← hd]
    exact s.halve _ _ _

def LE (v w : Change P) :=
  ∃ (n : ℕ) (a b c d : Term P), Represents v.val n a b ∧ Represents w.val n c d ∧
    s.size a b ≤ s.size c d

theorem transport {v w : Change P} {n m : ℕ} {a b c d i j k l : Term P}
    (h : Represents v.val n a b) (g : Represents w.val n c d)
    (r : Represents v.val m i j) (t : Represents w.val m k l) :
    s.size a b ≤ s.size c d ↔ s.size i j ≤ s.size k l := by
  obtain ⟨_,_,ha,ea⟩ := s.lift_pair h m
  obtain ⟨_,_,hc,ec⟩ := s.lift_pair g m
  obtain ⟨_,_,hi,ei⟩ := s.lift_pair r n
  obtain ⟨_,_,hk,ek⟩ := s.lift_pair t n
  rw [Nat.add_comm m n] at hi hk
  rw [← (s.mono.iterate m).le_iff_le, ← ea, ← ec,
    s.base_independent ha hi, s.base_independent hc hk, ei, ek, (s.mono.iterate n).le_iff_le]

theorem read {v w : Change P} {n : ℕ} {a b c d : Term P}
    (h : Represents v.val n a b) (g : Represents w.val n c d) :
    s.LE v w ↔ s.size a b ≤ s.size c d := by
  constructor
  · rintro ⟨_,_,_,_,_,r,t,k⟩
    exact (s.transport r t h g).mp k
  · exact fun k => ⟨_,_,_,_,_,h,g,k⟩

theorem total (v w : Change P) : s.LE v w ∨ s.LE w v := by
  obtain ⟨k,h⟩ := v.property
  obtain ⟨l,g⟩ := w.property
  obtain ⟨a,b,e⟩ := h (k+l) (by omega)
  obtain ⟨c,d,f⟩ := g (k+l) (by omega)
  rw [s.read e f,s.read f e]
  exact le_total _ _

theorem trans {v w u : Change P} (vw : s.LE v w) (wu : s.LE w u) : s.LE v u := by
  obtain ⟨k,h⟩ := v.property
  obtain ⟨l,g⟩ := w.property
  obtain ⟨m,f⟩ := u.property
  obtain ⟨a,b,e⟩ := h (k+l+m) (by omega)
  obtain ⟨c,d,r⟩ := g (k+l+m) (by omega)
  obtain ⟨i,j,t⟩ := f (k+l+m) (by omega)
  exact (s.read e t).mpr (le_trans ((s.read e r).mp vw) ((s.read r t).mp wu))

/-- The size of a change is its lower set. This encodes the preorder
without identifying zero-size changes with zero participation lists. -/
def L (v : Change P) := {w | s.LE w v}

theorem L_le {v w : Change P} : s.L v ≤ s.L w ↔ s.LE v w :=
  ⟨fun h => h (show v ∈ s.L v from (s.total v v).elim id id),fun h _ k => s.trans k h⟩

theorem original (a b c d : Term P) :
    s.L (delta a b) ≤ s.L (delta c d) ↔ s.size a b ≤ s.size c d :=
  s.L_le.trans (s.read (n := 0) (by simp [Represents,delta]) (by simp [Represents,delta]))

end Stage
end ReasonSpace
