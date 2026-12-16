import ReasonSpace.Consequences.Constructions.Creation

/-! §36.1. One tie for any rational multiple of an existing unit.
The description is computed before any drawing is chosen. -/
namespace ReasonSpace.Paper

structure Portion where
  m : ℕ
  d : ℕ
  pos : 0 < m
  lt : m < d

namespace Portion
variable {I V : Type*} (f : Portion) {a t b : I}

def leaves (a t b : I) :=
  List.replicate (f.d - f.m) a ++ List.replicate f.m b ++
    List.replicate (2 ^ Nat.clog 2 f.d - f.d) t

theorem length (a t b : I) : (f.leaves a t b).length = 2 ^ Nat.clog 2 f.d := by
  simp only [leaves,List.length_append,List.length_replicate]
  have := f.lt
  have := Nat.le_pow_clog (by decide : 1 < 2) f.d
  omega

def description (a t b : I) : Term I :=
  balanced _ _ (f.length a t b)

def question (a t b : I) : Term I × Term I := (.point t, f.description a t b)

noncomputable section
abbrev shares (a t b : I) := weights (f.description a t b)

private theorem counts (a t b : I) :
    (2:ℝ)^Nat.clog 2 f.d • f.shares a t b =
      ((f.d:ℝ)-f.m) • atom a + (f.m:ℝ) • atom b +
      ((2:ℝ)^Nat.clog 2 f.d - f.d) • atom t := by
  classical
  funext i
  rw [Pi.smul_apply,smul_eq_mul,shares,description,← balanced_count]
  simp [leaves,List.count_replicate,Nat.cast_sub f.lt.le,
    Nat.cast_sub (Nat.le_pow_clog (by decide : 1 < 2) f.d),mul_ite,add_assoc]

variable [Fintype I] {s : Laws I}

theorem legal (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    let x := f.shares a t b
    Ask (atom t) x (pair (atom t) x) := by
  classical
  let x := f.shares a t b
  have v : Valid x := valid_weights _
  have l : 0 < x a := by
    have e := congrFun (f.counts a t b) a
    simp [ab.symm,at'.symm] at e
    exact pos_of_mul_pos_right (e.symm ▸ sub_pos.mpr (Nat.cast_lt.mpr f.lt)) (by positivity)
  have r : 0 < x b := by
    have e := congrFun (f.counts a t b) b
    simp [ab,tb] at e
    exact pos_of_mul_pos_right (e.symm ▸ Nat.cast_pos.mpr f.pos) (by positivity)
  have u := (atom_valid t).onRight r
  refine ⟨atom_valid _,v,(atom_valid _).pairing v,apart _ at'.symm l,apart _ tb u,?_,
    t,a,b,pos_atom _,l,u,at'.symm,tb,ab⟩
  intro h
  have e := congrFun h b
  simp only [pair_apply,atom_apply,ite_eq_right tb] at e
  change x b = (0 + x b) / 2 at e
  linarith

def test (s : Laws I) (a t b : I) :=
  s.tie (atom t) (f.shares a t b) (pair (atom t) (f.shares a t b))

variable [NormedAddCommGroup V] [InnerProductSpace ℝ V] {p : I → V}

/-- The alternative halfway to the first is equally near only at distance zero. -/
theorem test_iff (h : RepresentsAll p s) (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    f.test s a t b ↔ (f.d:ℝ) • (p t - p a) = (f.m:ℝ) • (p b - p a) := by
  let x := f.shares a t b
  have half : dist (p t) (midpoint ℝ (p t) (mark p x)) = dist (p t) (mark p x) / 2 := by
    simpa [midpoint_comm] using mid_dist (p t) (mark p x) (p t)
  rw [test,h.tie (f.legal at' ab tb),mark_pair,mark_atom,half]
  have zero (z : ℝ) : z = z / 2 ↔ z = 0 := by constructor <;> intro e <;> linarith
  rw [zero,dist_eq_zero]
  have c := congrArg (mark p) (f.counts a t b)
  simp only [mark,Pi.smul_apply,Pi.add_apply,smul_eq_mul,mul_smul,add_smul,
    Finset.sum_add_distrib,← Finset.smul_sum] at c
  change (2:ℝ)^Nat.clog 2 f.d • mark p x =
    ((f.d:ℝ)-f.m) • mark p (atom a) + (f.m:ℝ) • mark p (atom b) +
    ((2:ℝ)^Nat.clog 2 f.d - f.d) • mark p (atom t) at c
  rw [mark_atom,mark_atom,mark_atom] at c
  rw [← (smul_right_injective V (by positivity : (2:ℝ)^Nat.clog 2 f.d ≠ 0)).eq_iff,c,
    ← sub_eq_zero,← sub_eq_zero (a := (f.d:ℝ) • (p t - p a))]
  apply iff_of_eq
  congr 1
  module


end
end Portion

/-- Non-endpoint position on an oriented ruler. Zero and one already have labels. -/
structure Fraction where
  m : ℤ
  d : ℕ
  pos : 0 < d
  nonzero : m ≠ 0
  ne : m ≠ d

namespace Fraction
variable {I V : Type*} (f : Fraction) {a t b : I}

/-- Put the middle of the three marks in the subject role. For negative
fractions this is A, and beyond the unit it is B. -/
def question (a t b : I) : Term I × Term I :=
  if neg : f.m < 0 then
    let k := (-f.m).toNat
    let g : Portion := ⟨k, f.d + k, by dsimp [k]; omega, by have := f.pos; omega⟩
    g.question t a b
  else if small : f.m < f.d then
    let g : Portion := ⟨f.m.toNat, f.d, by have := f.nonzero; omega, by omega⟩
    g.question a t b
  else
    let g : Portion := ⟨f.d, f.m.toNat, f.pos, by have := f.ne; omega⟩
    g.question a b t

noncomputable section
variable [Fintype I] {s : Laws I}

def test (s : Laws I) (a t b : I) :=
  let q := f.question a t b
  s.tie (weights q.1) (weights q.2) (weights (.joint q.1 q.2))

theorem legal (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    let q := f.question a t b
    Ask (weights q.1) (weights q.2) (weights (.joint q.1 q.2)) := by
  unfold question
  split
  · exact Portion.legal _ at'.symm tb ab
  split
  · exact Portion.legal _ at' ab tb
  · exact Portion.legal _ ab at' tb.symm

variable [NormedAddCommGroup V] [InnerProductSpace ℝ V] {p : I → V}

theorem test_iff (h : RepresentsAll p s) (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    f.test s a t b ↔ (f.d:ℝ) • (p t - p a) = (f.m:ℝ) • (p b - p a) := by
  unfold test question
  split
  · rename_i neg
    let k := (-f.m).toNat
    let g : Portion := ⟨k, f.d + k, by dsimp [k]; omega, by have := f.pos; omega⟩
    change g.test s t a b ↔ _
    rw [g.test_iff h at'.symm tb ab]
    have e : (k:ℝ) = -(f.m:ℝ) := by
      exact_mod_cast (show (k:ℤ) = -f.m by unfold k; omega)
    simp only [g,Nat.cast_add,e]
    rw [← sub_eq_zero,← sub_eq_zero (a := (f.d:ℝ) • (p t - p a)),← neg_eq_zero]
    apply iff_of_eq
    congr 1
    module
  split
  · rename_i neg small
    let g : Portion := ⟨f.m.toNat, f.d, by have := f.nonzero; omega, by omega⟩
    change g.test s a t b ↔ _
    rw [g.test_iff h at' ab tb]
    have e : (f.m.toNat:ℝ) = (f.m:ℝ) := by exact_mod_cast Int.toNat_of_nonneg (le_of_not_gt neg)
    simp only [g,e]
  · rename_i neg small
    let g : Portion := ⟨f.d, f.m.toNat, f.pos, by have := f.ne; omega⟩
    change g.test s a b t ↔ _
    rw [g.test_iff h ab at' tb.symm,eq_comm]
    have e : (f.m.toNat:ℝ) = (f.m:ℝ) := by exact_mod_cast Int.toNat_of_nonneg (le_of_not_gt neg)
    simp only [g,e]

def location (u v : V) := u + ((f.m:ℝ)/f.d) • (v-u)

theorem location_iff (h : RepresentsAll p s) (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    f.test s a t b ↔ p t = f.location (p a) (p b) := by
  have d : (f.d:ℝ) ≠ 0 := by exact_mod_cast f.pos.ne'
  rw [f.test_iff h at' ab tb,location,add_comm,← sub_eq_iff_eq_add,
    ← (smul_right_injective V d).eq_iff (a := p t - p a),smul_smul,mul_div_cancel₀ _ d]

private theorem distinct {u v : V} (ne : u ≠ v) :
    u ≠ f.location u v ∧ f.location u v ≠ v := by
  have m : (f.m:ℝ) ≠ 0 := by exact_mod_cast f.nonzero
  have d : (f.d:ℝ) ≠ 0 := by exact_mod_cast f.pos.ne'
  have neq : (f.m:ℝ) ≠ f.d := by exact_mod_cast f.ne
  have inj := smul_left_injective ℝ (sub_ne_zero.mpr ne.symm)
  constructor
  · intro e
    have k := congrArg (fun w => w - u) e
    simp only [location,sub_self,add_sub_cancel_left] at k
    exact (div_ne_zero m d).symm (inj (by simpa only [zero_smul] using k))
  intro e
  have k := congrArg (fun w => w - u) e
  simp only [location,add_sub_cancel_left] at k
  exact (mt (div_eq_one_iff_eq d).mp neq) (inj (by simpa only [one_smul] using k))

/-- A missed search licenses a single fresh label with the one required tie. -/
theorem create (s : Laws I) (ab : a ≠ b)
    (miss : ∀ t, a ≠ t → t ≠ b → ¬ f.test s a t b) :
    ∃ next : Laws (Option I), Extends s next ∧ f.test next (some a) none (some b) := by
  obtain ⟨E,grp,ip,_,_,p,h⟩ := s.representation
  have free : f.location (p a) (p b) ∉ Set.range p := by
    rintro ⟨i,hi⟩
    have e := f.distinct (h.1.ne ab)
    rw [← hi] at e
    have ai := mt (congrArg p) e.1
    have ib := mt (congrArg p) e.2
    exact miss i ai ib ((f.location_iff h ai ab ib).mpr hi)
  obtain ⟨next,ext,r⟩ := h.create free
  exact ⟨next,ext,(f.location_iff r (by simp) (by simp [ab]) (by simp)).mpr rfl⟩

/-- The Observer needs only the two endpoints. The predicate identifying the
result uses one tie, whether a label is reused or newly created. -/
theorem possible (s : Laws I) (ab : a ≠ b) :
    (∃! t, a ≠ t ∧ t ≠ b ∧ f.test s a t b) ∨
    ∃ next : Laws (Option I), Extends s next ∧ f.test next (some a) none (some b) := by
  by_cases used : ∃ t, a ≠ t ∧ t ≠ b ∧ f.test s a t b
  · obtain ⟨t,at',tb,g⟩ := used
    obtain ⟨E,grp,ip,_,_,p,h⟩ := s.representation
    refine Or.inl ⟨t,⟨at',tb,g⟩,?_⟩
    rintro i ⟨ai,ib,k⟩
    exact h.1 (((f.location_iff h ai ab ib).mp k).trans ((f.location_iff h at' ab tb).mp g).symm)
  exact Or.inr (f.create s ab fun i ai ib k => used ⟨i,ai,ib,k⟩)

end

variable [DecidableEq I]

def candidates (a b : I) (xs : List I) : List I :=
  xs.filter fun t => decide (a ≠ t ∧ t ≠ b)

/-- One question per remaining label in the worst case. The single decision
on creation is separate. -/
theorem candidate_count [Fintype I] (ab : a ≠ b) (xs : List I)
    (nodup : xs.Nodup) (full : ∀ i, i ∈ xs) :
    (candidates a b xs).length = Fintype.card I - 2 := by
  have e : (candidates a b xs).toFinset = Finset.univ \ {a,b} := by
    ext i
    simp [candidates,full,ne_comm (a := a)]
  rw [← List.toFinset_card_of_nodup (show (candidates a b xs).Nodup from nodup.filter _),
    e,Finset.card_sdiff_of_subset (Finset.subset_univ _),Finset.card_univ,Finset.card_pair ab]

/-- Stop at the first tie. Endpoints are never queried. -/
def search (a b : I) (xs : List I) (tie : Term I → Term I → Term I → Bool) : Option I :=
  (candidates a b xs).find? fun t =>
    let q := f.question a t b
    tie q.1 q.2 (.joint q.1 q.2)

theorem search_correct [Fintype I] (s : Laws I) (ab : a ≠ b) (xs : List I) (full : ∀ i, i ∈ xs)
    (tie : Term I → Term I → Term I → Bool)
    (ok : ∀ z x y, Ask (weights z) (weights x) (weights y) →
      (tie z x y = true ↔ s.tie (weights z) (weights x) (weights y))) :
    match f.search a b xs tie with
    | some t => a ≠ t ∧ t ≠ b ∧ f.test s a t b
    | none => (∀ t, a ≠ t → t ≠ b → ¬ f.test s a t b) ∧
      ∃ next : Laws (Option I), Extends s next ∧ f.test next (some a) none (some b) := by
  have right (t : I) (ai : a ≠ t) (ib : t ≠ b) :
      let q := f.question a t b
      tie q.1 q.2 (.joint q.1 q.2) = true ↔ f.test s a t b := by
    let q := f.question a t b
    exact ok q.1 q.2 (.joint q.1 q.2) (f.legal ai ab ib)
  have mem (t : I) : t ∈ candidates a b xs ↔ a ≠ t ∧ t ≠ b := by
    simp [candidates,full]
  unfold search
  split
  · rename_i t hit
    obtain ⟨ai,ib⟩ := (mem t).mp (List.mem_of_find?_eq_some hit)
    have answer := List.find?_some hit
    exact ⟨ai,ib,(right t ai ib).mp answer⟩
  rename_i miss
  suffices h : ∀ t, a ≠ t → t ≠ b → ¬ f.test s a t b from ⟨h,f.create s ab h⟩
  intro t ai ib g
  exact List.find?_eq_none.mp miss t ((mem t).mpr ⟨ai,ib⟩) ((right t ai ib).mpr g)

end Fraction
end ReasonSpace.Paper
