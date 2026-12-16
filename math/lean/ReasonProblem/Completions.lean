import ReasonProblem.Evidence
import ReasonProblem.StabilitySearch
import Mathlib.Analysis.Real.Cardinality

/-! Which completions must a proof consider? A countable family suffices
for finite records and any preassigned countable list of conclusions.
Insisting on every observable conclusion changes the answer. -/
namespace ReasonProblem.Completions
open ReasonSpace.Paper Evidence
noncomputable section

variable {I : Type} [Fintype I]
structure Question (I : Type) [Fintype I] where
  p : W I
  x : W I
  y : W I
  ok : Ask p x y

def answer (s : Laws I) (q : Question I) := (s.r q.p q.x q.y, s.r q.p q.y q.x)

theorem count_participants : Countable {u : W I // Valid u} := by
  let value (c : ℕ × (I → ℤ)) (i : I) : ℝ := (c.2 i : ℝ) / 2 ^ c.1
  have enc (u : {u : W I // Valid u}) : ∃ c, value c = u.val := by
    obtain ⟨n,h⟩ := Filter.Eventually.exists u.property.count
    choose m e using h
    refine ⟨(n,m),?_⟩
    funext i
    change (m i : ℝ) / 2 ^ n = u.val i
    rw [e i,mul_div_cancel_left₀ _ (by positivity)]
  choose f hf using enc
  have inj : Function.Injective f := by
    intro u v e
    exact Subtype.ext ((hf _).symm.trans ((congrArg value e).trans (hf _)))
  exact inj.countable

instance : Countable (Question I) := by
  let P := {u : W I // Valid u}
  let _ : Countable P := count_participants
  let f : Question I → P × P × P := fun q =>
    (⟨q.p,q.ok.subject⟩,⟨q.x,q.ok.first⟩,⟨q.y,q.ok.second⟩)
  have inj : Function.Injective f := by
    rintro ⟨p,x,y,h⟩ ⟨a,b,c,g⟩ eq
    simp [f, P, Subtype.mk.injEq] at eq
    obtain ⟨rfl,rfl,rfl⟩ := eq
    rfl
  exact inj.countable

theorem separate {s t : Laws I} (h : ∀ q, answer s q = answer t q) : s = t := by
  have eq : s.r = t.r := by
    funext a b c
    by_cases ok : Ask a b c
    · exact congrArg Prod.fst (h ⟨a,b,c,ok⟩)
    exact propext (iff_of_false (fun m => ok (s.domain m)) (fun m => ok (t.domain m)))
  cases s
  cases t
  cases eq
  rfl

/-- Even inequality with a particular completion has finite positive
evidence wherever true. Finding the distinguishing question is separate. -/
theorem different_open (t : Laws I) : Observable answer (fun s => s ≠ t) := by
  intro s ne
  obtain ⟨q,h⟩ := not_forall.mp (mt separate ne)
  exact ⟨[q],fun v e eq => h ((e q (by simp)).trans (congrArg (fun w => answer w q) eq))⟩

def Covers (S : Laws I → Prop) :=
  ∀ s qs, ∃ t, Agree answer qs s t ∧ S t

/-- Take one witness per realized list of questions and answers, keeping
the outcome of one extra named test when requested. -/
theorem sample {K : Type} [Countable K] (claim : K → Laws I → Prop) :
    ∃ S : Laws I → Prop, Countable {s // S s} ∧ Covers S ∧
      ∀ k s qs, ∃ t, Agree answer qs s t ∧ S t ∧ (claim k s ↔ claim k t) := by
  let label (s : Laws I) (qs : List (Question I)) (k : Option K) :=
    (qs.map fun q => (q,answer s q), k, k.elim True fun i => claim i s)
  let D := {d // ∃ s qs k, label s qs k = d}
  have chooseWorld (d : D) : ∃ t, ∃ qs k, label t qs k = d.val := d.property
  choose pick hp using chooseWorld
  let S := fun t => ∃ d, pick d = t
  have chooseMatch (s : Laws I) (qs : List (Question I)) (k : Option K) :
      ∃ t, Agree answer qs s t ∧ S t ∧
        (k.elim True fun i => claim i s) = (k.elim True fun i => claim i t) := by
    let d : D := ⟨_,s,qs,k,rfl⟩
    obtain ⟨us,j,e⟩ := hp d
    change label (pick d) us j = label s qs k at e
    have sameList := congrArg (fun z => z.1.map Prod.fst) e
    simp [label, Function.comp_def] at sameList
    subst us
    have sameIndex := congrArg (fun z => z.2.1) e
    change j = k at sameIndex
    subst j
    refine ⟨pick d,?_,⟨d,rfl⟩,(congrArg (fun z => z.2.2) e).symm⟩
    intro q m
    exact congrArg Prod.snd (List.map_inj_left.mp (congrArg Prod.fst e.symm) q m)
  refine ⟨S,(Set.countable_range pick).to_subtype,?_,?_⟩
  · intro s qs
    obtain ⟨t,h,g,_⟩ := chooseMatch s qs none
    exact ⟨t,h,g⟩
  intro k s qs
  obtain ⟨t,h,g,r⟩ := chooseMatch s qs (some k)
  exact ⟨t,h,g,iff_of_eq r⟩

theorem possibility (S : Laws I → Prop) :
    Covers S ↔ ∀ P, Observable answer P → (∃ s, P s) → ∃ s, S s ∧ P s := by
  constructor
  · rintro h P hp ⟨s,yes⟩
    obtain ⟨qs,ok⟩ := hp s yes
    obtain ⟨t,m,mem⟩ := h s qs
    exact ⟨t,mem,ok t m⟩
  intro h s qs
  have obs : Observable answer (Agree answer qs s) := by
    intro t a
    exact ⟨qs,fun u b q m => (a q m).trans (b q m)⟩
  obtain ⟨t,g,m⟩ := h _ obs ⟨s,fun _ _ => rfl⟩
  exact ⟨t,m,g⟩

theorem necessity (S : Laws I → Prop) :
    (∀ P, Observable answer P → (∀ s, S s → P s) → ∀ s, P s) ↔ ∀ s, S s := by
  refine ⟨fun h s => ?_, fun all _ _ yes s => yes s (all s)⟩
  by_contra n
  exact h _ (different_open s) (by rintro t m rfl; exact n m) s rfl

open StabilitySearch

theorem too_many : Uncountable World := by
  have h : Cardinal.mk Parameter = Cardinal.mk ℝ :=
    (Cardinal.mk_Ioo_real (by norm_num : (0:ℝ) < 1)).trans Cardinal.mk_real.symm
  obtain ⟨e⟩ := Cardinal.eq.mp h
  constructor
  intro c
  have : Countable Parameter := different.countable
  exact not_countable (α := ℝ) e.surjective.countable

theorem missing {S : World → Prop} (small : Countable {s // S s}) :
    ∃ s, ¬S s := by
  let _ := too_many
  by_contra! h
  have onto : Function.Surjective (Subtype.val (p := S)) := fun s => ⟨⟨s,h s⟩,rfl⟩
  exact not_countable onto.countable

theorem failure : ∃ P : World → Prop, Observable answer P ∧
    (∀ s, refute answer (refute answer P) s) ∧
    (∃ s, ¬P s ∧ ¬refute answer P s) := by
  obtain ⟨S,small,cover,_⟩ := sample (fun (_ : Unit) (_ : World) => True)
  obtain ⟨s,h⟩ := missing small
  have d : ∀ t, refute answer (refute answer (fun v => v ≠ s)) t := by
    apply (dense _ _).mpr
    intro t qs
    obtain ⟨v,g,m⟩ := cover t qs
    exact ⟨v,g,by rintro rfl; exact h m⟩
  exact ⟨_,different_open s,d,s,not_not.mpr rfl,fun r => (here (d s)) r⟩

end
end ReasonProblem.Completions
