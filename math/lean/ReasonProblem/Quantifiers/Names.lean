import ReasonProblem.Quantifiers.Universal

/-! Compare predicates on arbitrary inputs using two kinds of name.
Only the witnesses have to carry all answer sequences. -/
namespace ReasonProblem.Quantifiers
open Possibility
noncomputable section
open Classical

variable {X S : Type} {c : X → Replies} {d r : S → Replies}

def stack (c : X → Replies) (d : S → Replies) (p : X × S) :=
  Higher.join (c p.1) (d p.2)

def Reads (d r : S → Replies) :=
  ∀ x n, ∃ m, ∀ y, Prefix (d x) (d y) m → Prefix (r x) (r y) n

theorem sufficient (a : ∀ s i, ∃ m, ∀ t, Prefix (d s) (d t) m → r s i = r t i) :
    Reads d r := by
  intro s n
  induction n with
  | zero => exact ⟨0,fun _ _ _ u => (Nat.not_lt_zero _ u).elim⟩
  | succ n ih =>
    obtain ⟨k,h⟩ := ih
    obtain ⟨j,g⟩ := a s n
    refine ⟨max k j,fun t u i v => ?_⟩
    rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ v) with l|rfl
    · exact h _ (cut u (le_max_left ..)) _ l
    exact g t (cut u (le_max_right ..))

theorem Reads.extend (a : Reads d r) : ∃ f, Map f ∧ ∀ s, f (d s) = r s := by
  have k (i : ℕ) : Seen d (fun s => r s i = true) := by
    intro s e
    obtain ⟨j,g⟩ := a s (i+1)
    exact ⟨j,fun t h => (g t h i (by omega)).symm.trans e⟩
  choose D u v using fun i => (seen_on_range _).mp (k i)
  refine ⟨fun p i => decide (D i p),fun i => (seen (u i)).change (fun x => by simp),?_⟩
  exact fun s => funext fun i => Bool.eq_iff_iff.mpr (by simp [v i s])

theorem Reads.join (a : Reads d r) (c : X → Replies) :
    Reads (stack c d) (stack c r) := by
  rintro ⟨x,s⟩ n
  obtain ⟨k,h⟩ := Higher.uses n
  obtain ⟨j,g⟩ := a s k
  obtain ⟨l,u⟩ := fst (stack c d (x,s)) k
  obtain ⟨m,v⟩ := snd (stack c d (x,s)) j
  refine ⟨max l m,?_⟩
  rintro ⟨y,t⟩ e
  have p := u _ (cut e (le_max_left ..))
  have q := v _ (cut e (le_max_right ..))
  simp only [stack,take_left,take_right] at p q
  exact h _ _ _ _ p (g t q)

theorem Reads.seen (a : Reads d r) {P : Replies → Prop} (o : Open P) :
    Seen d (fun s => P (r s)) := by
  intro s h
  obtain ⟨n,k⟩ := o _ h
  obtain ⟨m,g⟩ := a s n
  exact ⟨m,fun t e => k (r t) (g t e)⟩

def Valid (d : S → Replies) :=
  Built (fun p => ∃ s, d s = p) ∧ ∃ r, Reads d r ∧ Function.Surjective r

end
end ReasonProblem.Quantifiers
