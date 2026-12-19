import ReasonSpace.Consequences.Decisions.Comparisons

/-! Independence on the fixed language of §8. Each countermodel assigns
the two weak bits on all finite expressions over the same three labels. -/
noncomputable section
namespace ReasonSpace.Paper.Independence
open Filter Topology

abbrev Label := Fin 3
abbrev Point := W Label
abbrev Relation := Weak Label

inductive Rule where
  | domain | total | trans | agreement | separation | balance | closer | stable

open Rule

/-- The fields of Laws, separated so a single one can be negated. -/
def Holds (r : Relation) : Rule → Prop
  | domain => ∀ {p x y}, r p x y → Ask p x y
  | total => ∀ {p x y}, Ask p x y → r p x y ∨ r p y x
  | Rule.trans => ∀ {p x y z}, r p x y → r p y z → Ask p x z → r p x z
  | agreement => ∀ {p q x y}, p ≠ q → r p x y → r q x y → Ask (pair p q) x y →
      r (pair p q) x y ∧ (¬ r p y x → ¬ r (pair p q) y x)
  | separation => 3 ≤ Fintype.card Label → ∀ {i j : Label}, i ≠ j →
      ¬ SameAnswers r (atom i) (atom j)
  | balance => ∀ {x y}, Ask (pair x y) x y → r (pair x y) x y
  | closer => ∀ {x y}, Ask x (pair x y) y → ¬ SameAnswers r x y → ¬ r x y (pair x y)
  | stable => ∀ {p x y}, Ask p x y → ¬ r p y x →
      ∃ k, 0 < k ∧ Ask p x (mix p y k) ∧ ¬ r p (mix p y k) x

/-- Check both directions of the correspondence with the actual hypotheses. -/
theorem all_iff (r : Relation) : (∀ j, Holds r j) ↔ ∃ s : Laws Label, s.r = r := by
  constructor
  · intro h
    exact ⟨⟨r,h domain,h total,h Rule.trans,h agreement,h separation,h balance,h closer,h stable⟩,rfl⟩
  rintro ⟨s,rfl⟩ j
  cases j
  · exact s.domain
  · exact s.total
  · exact s.trans
  · exact s.agreement
  · exact s.separation
  · exact s.balance
  · exact s.closer
  · exact s.stable

def OmitsOnly (r : Relation) (missing : Rule) := ∀ j, Holds r j ↔ j ≠ missing

/-- One goal per rule in declaration order, with the omitted rule negated. -/
macro "check_omission" : tactic =>
  `(tactic| (
    intro j
    cases j <;> simp only [ne_eq, reduceCtorEq, not_false_eq_true, iff_true,
      not_true_eq_false, iff_false]))

theorem OmitsOnly.no_drawing {r : Relation} {j : Rule} (h : OmitsOnly r j)
    {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V] (p : Label → V)
    (inj : Function.Injective p) : r ≠ read p := by
  intro e
  exact (h j).mp ((all_iff r).mpr ⟨ofDrawing p inj,e.symm⟩ j) rfl

def restrictToQuestions (f : Relation) : Relation := fun p x y => Ask p x y ∧ f p x y

theorem restricted_domain (f : Relation) : Holds (restrictToQuestions f) domain :=
  fun h => h.1

/-- Rank the alternatives by a cost from the subject, on permissible questions. -/
def prefer (c : Point → Point → ℝ) := restrictToQuestions fun p x y => c p x ≤ c p y

theorem byCost (c : Point → Point → ℝ) :
    Holds (prefer c) total ∧ Holds (prefer c) Rule.trans := by
  refine ⟨?_,?_⟩
  · intro p x y h
    exact (le_total _ _).imp (fun e => ⟨h,e⟩) (fun e => ⟨h.rev,e⟩)
  intro p x y z a b h
  exact ⟨h,a.2.trans b.2⟩

theorem mix_limit (p y : Point) : Tendsto (mix p y) atTop (𝓝 y) := by
  have l : Tendsto share atTop (𝓝 0) :=
    tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num : (0:ℝ) ≤ 2⁻¹) (by norm_num)
  unfold mix
  simpa only [zero_smul,add_zero] using
    (tendsto_const_nhds (x := y)).add (l.smul (tendsto_const_nhds (x := p-y)))

theorem eventual_question {p x y : Point} (a : Ask p x y) :
    ∀ᶠ k in atTop, 0 < k ∧ Ask p x (mix p y k) := by
  have l := mix_limit p y
  filter_upwards [eventually_gt_atTop 0,l.eventually_ne a.py.symm,
    l.eventually_ne a.xy.symm] with k hk ne nx
  obtain ⟨i,j,t,u,v,w,o,r,s⟩ := a.reps
  refine ⟨hk,a.subject,a.first,a.subject.mixed a.second k,a.px,ne.symm,nx.symm,
    i,j,t,u,v,?_,o,r,s⟩
  cases k with
  | zero => omega
  | succ n =>
    rw [mix_succ,pair_apply]
    exact half_pos (add_pos_of_nonneg_of_pos ((a.subject.mixed a.second n).nn _) w)

/-- A closed weak comparison in the moving alternative suffices. -/
theorem closed_stable (f : Relation) (closed : ∀ p x, IsClosed {y | f p y x}) :
    Holds (restrictToQuestions f) stable := by
  intro p x y h k
  have ne : y ∈ {z | f p z x}ᶜ := fun e => k ⟨h.rev,e⟩
  obtain ⟨n,⟨pos,a⟩,g⟩ := ((eventual_question h).and
    ((mix_limit p y).eventually ((closed p x).isOpen_compl.eventually_mem ne))).exists
  exact ⟨n,pos,a,fun e => g e.2⟩

theorem cost_stable (c : Point → Point → ℝ) (hc : ∀ p, Continuous (c p)) :
    Holds (prefer c) stable :=
  closed_stable _ fun p _ => isClosed_le (hc p) continuous_const

end ReasonSpace.Paper.Independence
