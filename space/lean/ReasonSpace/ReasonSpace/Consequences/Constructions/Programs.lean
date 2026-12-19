import ReasonSpace.Consequences.Constructions.Steps

/-! §§34–35, 41. Compile the ruler and grid directly from labels and integer
instructions. Drawing coordinates occur only in the correctness proofs. -/
namespace ReasonSpace.Paper.FiniteSearch
variable {I D V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- Bound the number of questions on every branch. Charge each scan its
worst case and each creation the two decisions in its request. -/
def Within : {J : Type} → Plan J → [DecidableEq J] → ℕ → Prop
  | _,.done _,_,_ => True
  | J,.step o a b reuse fresh,_,limit =>
    ∀ xs : List J, xs.Nodup → (∀ i, i ∈ xs) →
      let cost := (choose o a b xs).bound
      cost + 2 ≤ limit ∧
      (∀ j, Within (reuse j) (limit - cost)) ∧ Within fresh (limit - cost - 2)

/-- After j operations there are at most k+j labels. Charge two questions
per non-endpoint and two for creation. Sum over j from 0 to n-1. -/
def budget (k n : ℕ) := 2 * n * (k - 2) + n * (n + 1)

theorem Steps.within [Fintype I] [DecidableEq I] {plan : Plan I} {n limit : ℕ}
    (steps : Steps plan n) (enough : budget (Fintype.card I) n ≤ limit) :
    Within plan limit := by
  induction n generalizing I limit with
  | zero =>
    cases plan with
    | done => trivial
    | step => obtain ⟨m,e,_⟩ := steps; omega
  | succ n ih =>
    cases plan with
    | done => cases (show n+1 = 0 from steps)
    | step o a b reuse fresh =>
      obtain ⟨m,e,r,f⟩ := steps
      cases Nat.succ.inj e
      intro xs nodup full
      have h := bound o a b xs nodup full
      have k : (choose o a b xs).bound + 2 + budget (Fintype.card I + 1) n ≤ limit := by
        apply le_trans _ enough
        unfold budget
        have inc : Fintype.card I + 1 - 2 ≤ Fintype.card I - 2 + 1 := by omega
        nlinarith [Nat.mul_le_mul_left (2*n) inc]
      have mono : budget (Fintype.card I) n ≤ budget (Fintype.card I + 1) n :=
        Nat.add_le_add_right (Nat.mul_le_mul_left _ (by omega)) _
      refine ⟨by omega,fun j => ih (r j) ?_,ih f ?_⟩
      · omega
      · rw [Fintype.card_option]
        omega

def program (r : Recipe I) : Plan I := compile r id (fun _ _ i => .done i)

/-- Run a certified plan from the current stage, scanning each label once.
The history records every fresh label and the legal decisions that placed it. -/
theorem Good.history [Fintype I] [DecidableEq I] {s : Laws I} {p : I → V} {x : V}
    {plan : Plan I} {n : ℕ} (good : Good x plan p) (steps : Steps plan n)
    (h : RepresentsAll p s) :
    let start : Display.{0} V := ⟨I,inferInstance,s,p,h⟩
    ∃ e, start.History e ∧ e.Has x := by
  classical
  induction n generalizing I with
  | zero =>
    cases plan with
    | done i => exact ⟨_,.start,i,good⟩
    | step => obtain ⟨_,e,_⟩ := steps; omega
  | succ n ih =>
    cases plan with
    | done => cases (show n+1 = 0 from steps)
    | step op a b reuse fresh =>
      obtain ⟨m,e,old,new⟩ := steps
      cases Nat.succ.inj e
      let bits (q : Test I) :=
        (decide (s.tie (atom q.t) (atom q.a) (atom q.b)),
         decide (s.tie (atom q.a) (atom q.t) (two q.a q.b)))
      have ok : Agrees s bits := by intro q; simp [bits]
      let xs := (Finset.univ : Finset I).toList
      have k := good s h bits ok xs (by simp [xs])
      cases result : (choose op a b xs).run bits <;> rw [result] at k
      · obtain ⟨⟨next,ext,rep,test⟩,rest⟩ := k
        obtain ⟨e,hist,hit⟩ := ih rest new rep
        refine ⟨e,Display.History.thenDo (.step .start ext rep a b ?_) hist,hit⟩
        cases op
        · exact Or.inl test
        exact Or.inr test
      exact ih k (old _) h

def Certified [Fintype I] [DecidableEq I] (p : I → V) (r : Recipe I) (x : V) :=
  Good x (program r) p ∧ Steps (program r) (size r) ∧
  Within (program r) (budget (Fintype.card I) (size r)) ∧
  ∀ s : Laws I, ∀ h : RepresentsAll p s,
    let start : Display.{0} V := ⟨I,inferInstance,s,p,h⟩
    ∃ e, start.History e ∧ e.Has x

theorem certify [Fintype I] [DecidableEq I] (p : I → V) (r : Recipe I) :
    Certified p r (value p r) :=
  ⟨recipe_correct r p,recipe_steps r,(recipe_steps r).within le_rfl,
    fun _ h => (recipe_correct r p).history (recipe_steps r) h⟩

/-- Every reachable target admits a bounded plan using the current
origin and the named endpoints, even if some intermediate marks coincide. -/
theorem reachable [Fintype I] [DecidableEq I] (s : Laws I) {b u : I} (bu : b ≠ u)
    (hi : D → I) {x : s.model.space} (g : Reach (s.atUnit b u ∘ hi) x) :
    ∃ r : Recipe I, Certified (s.atUnit b u) r x := by
  let p := s.atUnit b u
  have o : p b = 0 := (s.unitDrawing bu).2.1
  suffices ∃ r : Recipe I, value p r = x by
    obtain ⟨r,rfl⟩ := this
    exact ⟨r,certify ..⟩
  induction g with
  | origin => exact ⟨.leaf b,o⟩
  | unit i => exact ⟨.leaf (hi i),rfl⟩
  | mean _ _ l r =>
    obtain ⟨a,rfl⟩ := l
    obtain ⟨b,rfl⟩ := r
    exact ⟨.pair .bisect a b,rfl⟩
  | extend _ _ l r =>
    obtain ⟨a,rfl⟩ := l
    obtain ⟨b,rfl⟩ := r
    exact ⟨.pair .extend a b,rfl⟩

namespace Recipe
/-- Reflect the origin across the midpoint of the two inputs. -/
def add (b : I) (x y : Recipe I) : Recipe I :=
  .pair .extend (.leaf b) (.pair .bisect x y)

theorem add_size (b : I) (x y : Recipe I) :
    size (add b x y) = size x + size y + 2 := by simp [add,size]

/-- Append one binary digit. Reflection of zero gives 2q, reflection
of the negative unit gives 2q+1. The quotient recipe occurs only once. -/
def whole (b u : I) (n : ℕ) : Recipe I :=
  if n < 2 then .leaf (if n = 0 then b else u)
  else .pair .extend
    (if n % 2 = 0 then .leaf b else .pair .extend (.leaf u) (.leaf b))
    (whole b u (n / 2))
termination_by n
decreasing_by omega

theorem whole_size (b u : I) (n : ℕ) : size (whole b u n) ≤ 2 * Nat.log 2 n := by
  induction n using Nat.strong_induction_on with
  | ind n ih =>
    rw [whole]
    split
    · simp [size]
    next hn =>
      have k := ih (n / 2) (by omega)
      rw [Nat.log_div_base] at k
      have := Nat.log_pos (by decide : 1 < 2) (Nat.le_of_not_lt hn)
      split <;> simp only [size] <;> omega

def ruler (b u : I) (m : ℤ) : ℕ → Recipe I
  | 0 => match m with
    | .ofNat n => whole b u n
    | .negSucc n => .pair .extend (whole b u (n+1)) (.leaf b)
  | n+1 => .pair .bisect (.leaf b) (ruler b u m n)

theorem ruler_size (b u : I) (m : ℤ) (n : ℕ) :
    size (ruler b u m n) ≤ 2 * Nat.log 2 m.natAbs + 1 + n := by
  induction n with
  | zero =>
    cases m with
    | ofNat k => simpa [ruler] using (whole_size b u k).trans (Nat.le_succ _)
    | negSucc k => simpa [ruler,size] using whole_size b u (k+1)
  | succ n ih => rw [ruler,size,size]; omega

def lattice (b : I) (hi : D → I) (n : ℕ) (m : D → ℤ) : List D → Recipe I
  | [] => .leaf b
  | i :: rest => add b (ruler b (hi i) (m i) n) (lattice b hi n m rest)

/-- Use only bisections to materialize any finite description. -/
def materialize (t : Term I) : Recipe I := t.eval (.pair .bisect) .leaf

variable {p : I → V} {b : I} (o : p b = 0)
include o

theorem value_add (x y : Recipe I) :
    value p (add b x y) = value p x + value p y := by
  rw [add,value,target,value,o,sub_zero,value,target,midpoint_eq_smul_add,invOf_eq_inv,
    smul_inv_smul₀ (by norm_num : (2:ℝ) ≠ 0)]

theorem value_whole (u : I) (n : ℕ) : value p (whole b u n) = (n:ℝ) • p u := by
  induction n using Nat.strong_induction_on with
  | ind n ih =>
    rw [whole]
    split
    next h =>
      interval_cases n <;> simp [value,o]
    next h =>
      rw [value,target,ih (n / 2) (by omega),smul_smul]
      split
      next e =>
        have k : (2:ℝ) * (n / 2 : ℕ) = n := by exact_mod_cast (show 2 * (n / 2) = n by omega)
        rw [value,o,sub_zero,k]
      next e =>
        have k : (2:ℝ) * (n / 2 : ℕ) + 1 = n := by
          exact_mod_cast (show 2 * (n / 2) + 1 = n by omega)
        rw [value,target,value,o,smul_zero,zero_sub,sub_neg_eq_add,value,← k,add_smul,one_smul]

theorem value_ruler (u : I) (m : ℤ) (n : ℕ) :
    value p (ruler b u m n) = (share n * m) • p u := by
  induction n with
  | zero =>
    cases m <;> simp [ruler,value,target,value_whole o,o,share]
    module
  | succ n ih =>
    rw [ruler,value,target,value,o,ih,midpoint_eq_smul_add,invOf_eq_inv,zero_add,smul_smul,
      ← mul_assoc,share,share,pow_succ']

theorem value_lattice (hi : D → I) (n : ℕ) (m : D → ℤ) (axes : List D) :
    value p (lattice b hi n m axes) =
      (axes.map fun i => (share n * m i) • p (hi i)).sum := by
  induction axes with
  | nil => simp [lattice,value,o]
  | cons i rest ih => rw [lattice,value_add o,value_ruler o,ih,List.map_cons,List.sum_cons]

end Recipe

variable [Fintype I] [DecidableEq I]

theorem description (s : Laws I) (t : Term I) :
    Certified s.point (Recipe.materialize t) (mark s.point (weights t)) := by
  have e : mark s.point (weights t) = value s.point (Recipe.materialize t) := by
    induction t with
    | point i => exact mark_atom _ i
    | joint x y hx hy =>
      change mark s.point (pair (weights x) (weights y)) =
        midpoint ℝ (value s.point (Recipe.materialize x)) (value s.point (Recipe.materialize y))
      rw [mark_pair,hx,hy]
  rw [e]
  exact certify ..

theorem ruler_program (s : Laws I) {b u : I} (bu : b ≠ u) (m : ℤ) (n : ℕ) :
    Certified (s.atUnit b u) (Recipe.ruler b u m n) ((share n * m) • s.atUnit b u u) := by
  rw [← Recipe.value_ruler (s.unitDrawing bu).2.1]
  exact certify ..

/-- Bisect CD and reflect B across that midpoint. This realizes the corner even when
the intermediate points are already occupied. -/
theorem square_program {s : Laws I} {a b c d : I} (f : Cross s a b c d) :
    let p := s.atUnit b c
    Certified p (Recipe.add b (.leaf c) (.leaf d)) (p c + p d) := by
  have e := Recipe.value_add (s.unitDrawing f.arms.1).2.1 (.leaf c) (.leaf d)
  have h := certify (s.atUnit b c) (Recipe.add b (.leaf c) (.leaf d))
  rw [e] at h
  exact h

variable [Fintype D] {s : Laws I} {b u : I} {lo hi : D → I}

theorem grid_program (f : Frame s b u lo hi) (axes : List D)
    (nodup : axes.Nodup) (full : ∀ i, i ∈ axes) (n : ℕ) (m : D → ℤ) :
    Certified (s.atUnit b u) (Recipe.lattice b hi n m axes)
      (grid (s.atUnit b u ∘ hi) fun i => share n * m i) := by
  classical
  have e : axes.toFinset = Finset.univ := by ext i; simp [full]
  rw [grid,← e,List.sum_toFinset _ nodup]
  simp only [Function.comp_apply]
  rw [← Recipe.value_lattice (s.unitDrawing f.unit).2.1]
  exact certify ..

/-- The desired precision selects a single finite set of instructions.
It works in every completion of the frame decisions. -/
theorem precision_program (b u : I) (lo hi : D → I) (axes : List D)
    (nodup : axes.Nodup) (full : ∀ i, i ∈ axes) (r : D → ℝ) {ε : ℝ} (pos : 0 < ε) :
    ∃ (n : ℕ) (m : D → ℤ), ∀ s : Laws I, Frame s b u lo hi →
      ∃ x, Certified (s.atUnit b u) (Recipe.lattice b hi n m axes) x ∧
        dist (grid (s.atUnit b u ∘ hi) r) x < ε := by
  obtain ⟨n,m,k⟩ := dyadic_precision r pos
  refine ⟨n,m,fun s f => ⟨_,grid_program f axes nodup full n m,?_⟩⟩
  rwa [← sq_lt_sq₀ dist_nonneg pos.le,grid_distance f.orthonormal]

end ReasonSpace.Paper.FiniteSearch
