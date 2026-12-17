import ReasonProblem.Higher.Names
import ReasonProblem.Higher.Loop

/-! Combine two streams of answers in the proof. Each reading on
the resulting single system has a finite dependence on both streams. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Completions Evidence Possibility Selection Loop
noncomputable section

def join (t p : Replies) : Replies := fun n =>
  let a := standard.symm n
  if head a then t (standard (rest a)) else p (standard (rest a))

def bundle (t p : Replies) := system (join t p)

theorem ready (t p : Replies) : premise (bundle t p) ∧ coded (bundle t p) :=
  ⟨initial_preference _,_,rfl⟩

theorem at_data (t p : Replies) (i : Count) :
    look (bundle t p) (data i) = p (standard i) := by
  rw [bundle,retrieve]
  simp [join,data,head_front,rest_front]

theorem at_table (t p : Replies) (i : Count) :
    look (bundle t p) (table i) = t (standard i) := by
  rw [bundle,retrieve]
  simp [join,Loop.table,head_front,rest_front]

theorem split (z : Replies) :
    ∃ t p, join t p = z := by
  let part (b : Bool) (i : ℕ) := z (standard (front b (standard.symm i)))
  refine ⟨part true,part false,?_⟩
  funext n
  have k := rebuild (standard.symm n)
  unfold join
  dsimp only [part]
  split <;> rename_i e
  · rw [e] at k
    rw [Equiv.symm_apply_apply,k,Equiv.apply_symm_apply]
  rw [Bool.eq_false_iff.mpr e] at k
  rw [Equiv.symm_apply_apply,k,Equiv.apply_symm_apply]

theorem paired {t p r q : Replies} : join t p = join r q ↔ t = r ∧ p = q := by
  constructor
  · intro h
    have e : bundle t p = bundle r q := congrArg system h
    constructor <;> funext i
    · simpa only [at_table,Equiv.apply_symm_apply] using
        congrArg (fun s => look s (table (standard.symm i))) e
    simpa only [at_data,Equiv.apply_symm_apply] using
      congrArg (fun s => look s (data (standard.symm i))) e
  rintro ⟨rfl,rfl⟩
  rfl

theorem uses (n : ℕ) : ∃ m, ∀ t p r q,
    Prefix t r m → Prefix p q m → Prefix (join t p) (join r q) n := by
  induction n with
  | zero => exact ⟨0,fun _ _ _ _ _ _ _ e => (Nat.not_lt_zero _ e).elim⟩
  | succ n ih =>
    obtain ⟨m,h⟩ := ih
    let k := standard (rest (standard.symm n))
    refine ⟨m+k+1,fun t p r q a b i l => ?_⟩
    rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ l) with v|rfl
    · exact h t p r q (fun j e => a j (by omega)) (fun j e => b j (by omega)) i v
    have u := a k (by omega)
    have w := b k (by omega)
    dsimp only [k] at u w
    simp only [join,u,w]

theorem finite_bundle (l : List (Question I)) :
    ∃ m, ∀ t p r q, Prefix t r m → Prefix p q m →
      Agree answer l (bundle t p) (bundle r q) := by
  obtain ⟨n,e⟩ := finite_record l
  obtain ⟨m,u⟩ := uses n
  exact ⟨m,fun t p r q a b => e _ _ (u t p r q a b)⟩

end
end ReasonProblem.Higher
