import ReasonProblem.Logic.Contribution
import ReasonProblem.Logic.Roles

/-! A terminating recognition test on *supplied descriptions*. Walking down
either branch offers one more candidate. No numerical depth is an argument. -/
namespace ReasonProblem.Recognize
open ReasonSpace ReasonSpace.Paper Numerals Contribution
variable {I : Type} {a b : I}

def trials (a b : I) : Term I → List (Term I)
  | .point _ => [.point b]
  | .joint l r => .point b :: ((trials a b l ++ trials a b r).map (wrap a))

theorem trial_ok {t candidate : Term I} (h : candidate ∈ trials a b t) :
    Numeral a b candidate := by
  induction t generalizing candidate with
  | point =>
    simp only [trials,List.mem_singleton] at h
    exact h.symm ▸ Numeral.base
  | joint _ _ left right =>
    rw [trials] at h
    rcases List.mem_cons.mp h with rfl | h
    · exact .base
    obtain ⟨v,m,rfl⟩ := List.mem_map.mp h
    exact .more ((List.mem_append.mp m).elim left right)

theorem enough [Fintype I] (ab : a ≠ b) (t : Term I) :
    0 < weights t b → ∀ x : Term I, Numeral a b x →
      weights t b ≤ weights x b → x ∈ trials a b t := by
  classical
  induction t with
  | point i =>
    intro pos x h bound
    cases h with
    | base => exact List.mem_singleton.mpr rfl
    | @more x hx =>
      change 0 < atom i b at pos
      have e : i = b := by by_contra ne; simp [ne] at pos
      change atom i b ≤ pair (atom a) (weights x) b at bound
      rw [e,atom_apply,ite_eq_left rfl,pair_apply,atom_apply,ite_eq_right ab] at bound
      linarith [(contribution ab hx).2]
  | joint l r left right =>
    intro pos x h bound
    cases h with
    | base => exact List.mem_cons_self ..
    | @more x hx =>
      refine List.mem_cons_of_mem _ (List.mem_map.mpr ⟨x,List.mem_append.mpr ?_,rfl⟩)
      change 0 < pair (weights l) (weights r) b at pos
      change pair (weights l) (weights r) b ≤ pair (atom a) (weights x) b at bound
      rw [pair_apply,pair_apply,atom_apply,ite_eq_right ab] at bound
      rw [pair_apply] at pos
      have hl := (valid_weights l).nn b
      have hr := (valid_weights r).nn b
      rcases lt_or_ge 0 (weights l b) with h|h
      · exact .inl (left h x hx (by linarith))
      · exact .inr (right (by linarith) x hx (by linarith))

variable [DecidableEq I]

def read (a b : I) (t : Term I) :=
  (trials a b t).find? (fun u => Roles.same u t)

theorem exact_read [Fintype I] (ab : a ≠ b) (t u : Term I) :
    read a b t = some u ↔ Numeral a b u ∧ weights u = weights t := by
  unfold read
  constructor
  · intro h
    have ok := List.find?_some h
    exact ⟨trial_ok (List.mem_of_find?_eq_some h),(Roles.same_iff u t).mp ok⟩
  rintro ⟨h,e⟩
  have p := (contribution ab h).1
  have mem := enough ab t (e ▸ p) u h (congrFun e b).ge
  cases g : (trials a b t).find? (fun v => Roles.same v t) with
  | none =>
    have no := List.find?_eq_none.mp g u mem
    simp [(Roles.same_iff u t).mpr e] at no
  | some v =>
    have hv := trial_ok (List.mem_of_find?_eq_some g)
    have ok := List.find?_some g
    have ev := (Roles.same_iff v t).mp ok
    exact congrArg some ((unique ab hv h).mp (ev.trans e.symm))

theorem reject [Fintype I] (ab : a ≠ b) (t : Term I) :
    read a b t = none ↔ ¬ Named a b (weights t) := by
  constructor
  · rintro h ⟨u,hu,e⟩
    rw [(exact_read ab t u).mpr ⟨hu,e⟩] at h
    contradiction
  intro h
  cases g : read a b t with
  | none => rfl
  | some u => exact (h ⟨_,(exact_read ab t u).mp g⟩).elim

/-- Recover the canonical spelling of two. The last tree is a legal non-numeral. -/
theorem examples :
    let a := Term.point false
    let b := Term.point true
    read false true (.joint (.joint b a) a) = some (.joint a (.joint a b)) ∧
      read false true (.joint b (.joint a b)) = none := by
  constructor <;> rfl

end ReasonProblem.Recognize
