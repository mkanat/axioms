import ReasonProblem.Quantifiers.Evidence
import ReasonProblem.Quantifiers.Levels

/-! One joint interpretation for each positive level. Each table is
fixed across all inputs, including the variable witnesses. -/
namespace ReasonProblem.Quantifiers
open Possibility
noncomputable section

theorem level_one (P : Replies → Prop) : Level 1 P ↔ Witness P := by
  constructor
  · rintro ⟨R,h,e⟩
    exact (both_sides (P := R) h).2.project.change fun x => (e x).symm
  rintro ⟨O,k,t⟩
  exact ⟨_,(Generated.every O (fun i => seen (k i))).deny,fun x => by
    simp only [not_not,t]⟩

def U : ℕ → Replies → Replies → Prop
  | 0,t,x => ∃ y, ∀ i, Meets t i (Higher.join x y)
  | n+1,t,x => ∃ y, ¬U n t (Higher.join x y)

theorem joint (n : ℕ) : Level (n+1) (fun v => U n (left v) (right v)) := by
  induction n with
  | zero =>
    apply (level_one _).mpr
    let O (i : ℕ) (z : Replies) :=
      Meets (left (left z)) i (Higher.join (right (left z)) (right z))
    refine ⟨O,fun i => joint_meet (fst.comp fst) ((snd.comp fst).pair snd) i,fun z => ?_⟩
    simp only [O,U,take_left,take_right]
  | succ n ih =>
    let f (z : Replies) := Higher.join (left (left z)) (Higher.join (right (left z)) (right z))
    have a : Continuous f := (fst.comp fst).pair ((snd.comp fst).pair snd)
    refine ⟨_,ih.pull a.map,fun v => ?_⟩
    simp only [U,f,take_left,take_right]

theorem section_of (n : ℕ) (t : Replies) : Level (n+1) (U n t) := by
  have h := (joint n).pull ((constant t).pair unchanged).map
  simpa only [take_left,take_right] using h

theorem universal (n : ℕ) (P : Replies → Prop) :
    Level (n+1) P ↔ ∃ t, ∀ x, P x ↔ U n t x := by
  refine ⟨?_,fun ⟨t,g⟩ => (section_of n t).change fun x => (g x).symm⟩
  induction n generalizing P with
  | zero =>
    intro h
    obtain ⟨O,k,r⟩ := (level_one P).mp h
    obtain ⟨t,e⟩ := listable k
    exact ⟨t,fun x => by simp only [U,e,r]⟩
  | succ n ih =>
    rintro ⟨R,g,r⟩
    obtain ⟨t,e⟩ := ih R g
    exact ⟨t,fun x => by simp only [r,e,U]⟩

def self (n : ℕ) (x : Replies) := U n x x

theorem included (n : ℕ) : Level (n+1) (self n) := by
  have h := (joint n).pull (unchanged.pair unchanged).map
  unfold self
  simpa only [take_left,take_right] using h

theorem outside (n : ℕ) : ¬Level (n+1) (fun x => ¬self n x) := by
  intro h
  obtain ⟨t,k⟩ := (universal n _).mp h
  have a : ¬self n t ↔ self n t := k t
  have b := fun y => a.mpr y y
  exact b (a.mp b)

theorem separates (n : ℕ) : ¬Level n (self n) := fun h => outside n h.complement

theorem strict (n : ℕ) :
    (∀ P, Level n P → Level (n+1) P) ∧
    ∃ P, Level (n+1) P ∧ ¬Level n P ∧ ¬Level (n+1) (fun x => ¬P x) :=
  ⟨fun _ h => h.weaken,self n,included n,separates n,outside n⟩

end
end ReasonProblem.Quantifiers
