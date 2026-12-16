import ReasonProblem.Numerals
import ReasonSpace.Consequences.Decisions.Comparisons

/-! A fixed wrapper for comparing any two numerals. All three labels
are supplied, distinct and already present. No point is added. -/
namespace ReasonProblem.Numerals
open ReasonSpace ReasonSpace.Paper
noncomputable section

variable {I : Type} {a b c : I} {x y : Term I}

def leftArm (a : I) (u : W I) := pair (pair u (atom a)) (atom a)
def rightArm (a b : I) (v : W I) := pair (pair v (atom a)) (atom b)
def subject (a b c : I) (v : W I) := pair (pair (atom a) (rightArm a b v)) (atom c)
def first (a b c : I) (u v : W I) := pair (pair (leftArm a u) (rightArm a b v)) (atom c)
def second (a b c : I) := pair (pair (atom a) (pair (atom a) (atom b))) (atom c)

theorem apart {p q : W I} (i : I) (h : p i ≠ q i) : p ≠ q := fun e => h (congrFun e i)

theorem make_formed (ab : a ≠ b) (_ac : a ≠ c) (bc : b ≠ c)
    (hx : Formed (weights x)) (hy : Formed (weights y))
    (X : 0 < weights x b ∧ weights x b ≤ 1) (Y : 0 < weights y b ∧ weights y b ≤ 1) :
    Formed (subject a b c (weights y)) ∧ Formed (first a b c (weights x) (weights y)) ∧
      Formed (second a b c) := by
  classical
  have A := Formed.individual a
  have B := Formed.individual b
  have C := Formed.individual c
  have L : Formed (leftArm a (weights x)) := by
    refine .collect (.collect hx A (apart b ?_)) A (apart b ?_)
    all_goals simp only [pair_apply, atom_apply, ite_eq_right ab]; linarith
  have R : Formed (rightArm a b (weights y)) := by
    refine .collect (.collect hy A (apart b ?_)) B (apart b ?_)
    all_goals simp [ab]; linarith
  refine ⟨.collect (.collect A R (apart b ?_)) C (apart b ?_),
    .collect (.collect L R (apart b ?_)) C (apart b ?_),
    .collect (.collect A (.collect A B (atom_inj.ne ab)) (apart b ?_)) C (apart b ?_)⟩
  all_goals simp [leftArm, rightArm, ab, bc.symm]
  all_goals linarith

theorem make (ab : a ≠ b) (_ac : a ≠ c) (bc : b ≠ c)
    (hx : Numeral a b x) (hy : Numeral a b y) :
    Formed (subject a b c (weights y)) ∧ Formed (first a b c (weights x) (weights y)) ∧
      Formed (second a b c) :=
  make_formed ab _ac bc (legal ab hx) (legal ab hy) (contribution ab hx) (contribution ab hy)

variable [Fintype I]

theorem ask_formed (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (hx : Formed (weights x)) (hy : Formed (weights y))
    (X : 0 < weights x b ∧ weights x b ≤ 1) (Y : 0 < weights y b ∧ weights y b ≤ 1)
    (hyc : weights y c = 0) :
    Ask (subject a b c (weights y)) (first a b c (weights x) (weights y)) (second a b c) := by
  classical
  obtain ⟨p,l,r⟩ := make_formed ab ac bc hx hy X Y
  refine ⟨p.valid,l.valid,r.valid,apart b ?_,apart b ?_,apart b ?_,
    c,b,a,?_,?_,?_,bc.symm,ac.symm,ab.symm⟩
  all_goals simp [first,second,subject,leftArm,rightArm,ab,ab.symm,ac,ac.symm,bc,bc.symm,
    hyc]
  all_goals linarith

theorem legal_question (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (hx : Numeral a b x) (hy : Numeral a b y) :
    Ask (subject a b c (weights y)) (first a b c (weights x) (weights y)) (second a b c) :=
  ask_formed ab ac bc (legal ab hx) (legal ab hy) (contribution ab hx) (contribution ab hy)
    (other ac bc hy)

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

theorem size (p : I → V) (hx : Numeral a b x) :
    dist (mark p (weights x)) (p a) = (1/2:ℝ) ^ number x * dist (p b) (p a) := by
  induction hx with
  | base => change dist (mark p (atom b)) (p a) = (1/2:ℝ)^0 * _; simp [mark_atom]
  | @more x _ ih =>
    change dist (mark p (pair (atom a) (weights x))) (p a) =
      (1/2:ℝ)^(number x + 1) * _
    rw [mark_pair, mark_atom, midpoint_comm, pow_succ]
    have half (z : V) : dist (midpoint ℝ z (p a)) (p a) = dist z (p a) / 2 := by
      simpa using mid_dist z (p a) (p a)
    rw [half, ih]
    ring

theorem distances (p : I → V) (a b c : I) (u v : W I) :
    dist (mark p (subject a b c v)) (mark p (first a b c u v)) = dist (mark p u) (p a) / 16 ∧
    dist (mark p (subject a b c v)) (mark p (second a b c)) = dist (mark p v) (p a) / 16 := by
  have half (z : V) : dist (midpoint ℝ z (p a)) (p a) = dist z (p a) / 2 := by
    simpa using mid_dist z (p a) (p a)
  have common (z t : V) :
      dist (midpoint ℝ (p a) z) (midpoint ℝ (p a) t) = dist z t / 2 := by
    rw [midpoint_comm (p a) z,midpoint_comm (p a) t,mid_dist]
  simp only [subject,first,second,leftArm,rightArm,mark_pair,mark_atom]
  constructor
  · rw [mid_dist,mid_dist,dist_comm,half,half]; ring
  rw [mid_dist,common,mid_dist,half]; ring

/-- One weak direction. Reversing the alternatives tests the other
direction and hence a tie records equality. -/
theorem compare (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (hx : Numeral a b x) (hy : Numeral a b y) :
    let t := subject a b c (weights y)
    let l := first a b c (weights x) (weights y)
    let r := second a b c
    (s.r t l r ↔ number y ≤ number x) ∧ (s.r t r l ↔ number x ≤ number y) := by
  obtain ⟨V,_,_,_,_,p,h⟩ := s.representation
  have ask := legal_question ab ac bc hx hy
  obtain ⟨u,v⟩ := distances p a b c (weights x) (weights y)
  have pos := dist_pos.mpr (h.1.ne ab.symm)
  have dec := pow_right_strictAnti₀ (by norm_num : (0:ℝ) < 1/2) (by norm_num)
  dsimp only
  rw [h.weak ask, h.weak ask.rev, u,v,size p hx,size p hy,
    div_le_div_iff_of_pos_right (by norm_num : (0:ℝ) < 16),
    div_le_div_iff_of_pos_right (by norm_num : (0:ℝ) < 16),
    mul_le_mul_iff_left₀ pos,mul_le_mul_iff_left₀ pos,dec.le_iff_ge,dec.le_iff_ge]
  exact ⟨Iff.rfl,Iff.rfl⟩

/-- Search may be used when an input is supplied only as a participant
promised to be a numeral. The index n describes the candidate in the proof. -/
def trial (a b : I) : ℕ → Term I
  | 0 => .point b
  | n+1 => wrap a (trial a b n)

omit [Fintype I] in
theorem trial_ok (a b : I) (n : ℕ) :
    Numeral a b (trial a b n) ∧ number (trial a b n) = n := by
  induction n with
  | zero => exact ⟨.base,rfl⟩
  | succ n ih => exact ⟨.more ih.1,congrArg Nat.succ ih.2⟩

def hit (s : Laws I) (a b c : I) (u : W I) (n : ℕ) :=
  let v := weights (trial a b n)
  s.tie (subject a b c v) (first a b c u v) (second a b c)

theorem search (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    {u : W I} (promise : ∃ t, Numeral a b t ∧ weights t = u) :
    (∀ n, let v := weights (trial a b n)
          Ask (subject a b c v) (first a b c u v) (second a b c)) ∧
    (∃! n, hit s a b c u n) ∧
    ∀ n, hit s a b c u n ↔ weights (trial a b n) = u := by
  obtain ⟨t,h,rfl⟩ := promise
  have test (n : ℕ) : hit s a b c (weights t) n ↔ n = number t := by
    obtain ⟨ok,num⟩ := trial_ok a b n
    obtain ⟨l,r⟩ := compare s ab ac bc h ok
    unfold hit Laws.tie
    dsimp only
    rw [l,r,num,le_antisymm_iff]
  refine ⟨fun n => legal_question ab ac bc h (trial_ok a b n).1,
    ⟨_, (test _).mpr rfl, fun n => (test n).mp⟩, ?_⟩
  intro n
  obtain ⟨ok,num⟩ := trial_ok a b n
  rw [test,unique ab ok h,← same_number ok h,num]

end
end ReasonProblem.Numerals
