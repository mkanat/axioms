import ReasonProblem.Quantifiers.First

/-! A concrete question at level one. Some one sequence must
have a marked initial part on every row of the given table. -/
namespace ReasonProblem.Quantifiers
open Current Possibility Higher Higher.Loop
noncomputable section
open Classical

def Satisfiable (t : Replies) := ∃ y, ∀ i, Meets t i y

theorem first_question : Level 1 Satisfiable :=
  (level_one _).mpr ⟨_,fun i => joint_meet fst snd i,fun x => by
    simp only [Satisfiable,take_left,take_right]⟩

namespace Rows

def address (i : ℕ) (y : Replies) (n : ℕ) := standard (slot (standard.symm i) (state y n))

theorem same {i j n m : ℕ} {y z : Replies} (e : address i y n = address j z m) :
    i = j ∧ n = m ∧ Prefix y z n := by
  obtain ⟨a,b⟩ := Loop.unique (standard.injective e)
  exact ⟨standard.symm.injective a,states.mp b⟩

variable (O : ℕ → Replies → Prop)

def Marked (x : Replies) (k : ℕ) :=
  ∀ i y n, address i y n = k → ∀ u, Prefix x u n → O i (Higher.join u y)

def table (x : Replies) : Replies := fun k => decide (Marked O x k)

theorem entry (x y : Replies) (i n : ℕ) :
    table O x (address i y n) = true ↔
      ∀ u v, Prefix x u n → Prefix y v n → O i (Higher.join u v) := by
  rw [table,decide_eq_true_eq]
  unfold Marked
  constructor
  · intro h u v a b
    have e : state y n = state v n := states.mpr ⟨rfl,b⟩
    exact h i v n (by simp [address,e]) u a
  intro h j z m e u a
  obtain ⟨rfl,rfl,b⟩ := same e
  exact h u z a (reverse b)

theorem finite : Continuous (table O) := by
  change Reads id (table O)
  apply sufficient
  intro x k
  by_cases e : ∃ i y n, address i y n = k
  · obtain ⟨i,y,n,rfl⟩ := e
    refine ⟨n,fun z h => Bool.eq_iff_iff.mpr ?_⟩
    rw [entry,entry]
    exact ⟨fun g u v a => g u v (link h a),fun g u v a => g u v (link (reverse h) a)⟩
  have u (z : Replies) : Marked O z k := fun i y n g => (e ⟨i,y,n,g⟩).elim
  exact ⟨0,fun z _ => by simp only [table,u,decide_true]⟩

theorem corresponds (h : ∀ i, Open (O i)) (x y : Replies) (i : ℕ) :
    Meets (table O x) i y ↔ O i (Higher.join x y) := by
  rw [meets_iff]
  constructor
  · rintro ⟨n,t⟩
    exact (entry O x y i n).mp t x y (fun _ _ => rfl) (fun _ _ => rfl)
  intro g
  obtain ⟨n,u⟩ := h i _ g
  obtain ⟨m,k⟩ := Higher.uses n
  exact ⟨m,(entry O x y i m).mpr fun _ _ a b => u _ (k _ _ _ _ a b)⟩

end Rows

theorem reduces (P : Replies → Prop) :
    Level 1 P ↔ ∃ f, Continuous f ∧ ∀ x, P x ↔ Satisfiable (f x) := by
  constructor
  · intro h
    obtain ⟨O,e,g⟩ := (level_one _).mp h
    exact ⟨Rows.table O,Rows.finite O,fun x => by
      simp only [Satisfiable,Rows.corresponds O e,g]⟩
  rintro ⟨f,a,b⟩
  exact (first_question.pull a.map).change fun x => (b x).symm

theorem impossible : ¬Level 1 (fun p => ¬Satisfiable p) := by
  intro k
  obtain ⟨_,a,b⟩ := (reduces _).mp (included 0)
  exact outside 0 ((k.pull a.map).change fun x => not_congr (b x).symm)

end
end ReasonProblem.Quantifiers
