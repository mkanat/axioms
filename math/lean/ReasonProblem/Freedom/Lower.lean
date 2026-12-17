import ReasonProblem.Freedom.Half

/-! Even asking for just one specified position, strategies cannot
beat the reader in worst-case number of questions. -/
namespace ReasonProblem.Freedom
open ReasonSpace.Paper Possibility Reader Completions Decision
noncomputable section
variable {J S : Type} [Fintype J] {C : Laws J → Prop}
    {p : Path C} {u : Span} {w : PairOf J} {n : ℕ}
    {rule : Rule J S} {x : S}

def Computes (p : Path C) (w : PairOf J) (u : Span) (n : ℕ) (rule : Rule J S) (x : S) :=
  ∀ r, In u r → Returns answer rule (p.f r) x (digits p.d w (p.f r) n)

theorem cannot_finish (h : Represents p.d w u) (m : Within p u)
    (k : Computes p w u n rule x) {b : Bool} (e : rule x = .inl b) : False := by
  obtain ⟨r,a,v⟩ := all_digits h m (fun _ => !b)
  have t := k r a
  rw [v] at t
  cases t with
  | done g =>
    have f : b = !b := Sum.inl.inj (e.symm.trans g)
    cases b <;> contradiction
  | query g => simp [e] at g

theorem descends (h : Represents p.d w u) (m : Within p u)
    (k : Computes p w u (n+1) rule x) {q : Question J} {f : Prop × Prop → S}
    (e : rule x = .inr (q,f)) {b : Bool} {y : Prop × Prop}
    (side : ∀ r, In (child u b) r → answer (p.f r) q = y) :
    Computes p (Read.keep w b) (child u b) n rule (f y) := by
  intro r a
  have v := (next h.live b).2.2.encloses a
  have z := k r v
  have choice : ask p.d (p.f r) (middle w) = b :=
    choose_side h (by rw [p.reads r (m.contains v)]; exact a)
  rw [after,choice] at z
  cases z with
  | done g => simp [e] at g
  | query g t =>
    obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Sum.inr.inj (e.symm.trans g))
    rwa [← side r a]

theorem lower (h : Represents p.d w u) (m : Within p u) (k : Computes p w u n rule x) :
    ∃ r, In u r ∧ ∀ j, Ends rule (p.f r) x j → n+1 ≤ j := by
  induction n generalizing u w x with
  | zero =>
    refine ⟨mid u,halves h.live,fun j e => ?_⟩
    cases e with
    | out z => exact (cannot_finish h m k z).elim
    | ask => exact Nat.succ_le_succ (Nat.zero_le _)
  | succ n ih =>
    cases e : rule x with
    | inl b => exact (cannot_finish h m k e).elim
    | inr z =>
      obtain ⟨q,f⟩ := z
      obtain ⟨b,y,g⟩ := constant_side m h.live q
      obtain ⟨r,a,t⟩ := ih (h.keep b) (m.more h.live b) (descends h m k e g)
      refine ⟨r,(next h.live b).2.2.encloses a,fun j l => ?_⟩
      cases l with
      | out w => simp [e] at w
      | ask eq rj =>
        obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Sum.inr.inj (e.symm.trans eq))
        rw [g r a] at rj
        exact Nat.succ_le_succ (t _ rj)

/-- All labels and every permitted Collection question are allowed,
including tests absent from the upper-bound program. -/
def Optimal (C : Laws J → Prop) (d : Triple J) (w : PairOf J) :=
  ∀ n {S : Type} (rule : Rule J S) (x : S),
    (∀ s, C s → Returns answer rule s x (digits d w s n)) →
      ∃ s, C s ∧ ∃ k, Ends rule s x k ∧ n+1 ≤ k

theorem optimal (g : Represents p.d w u) (m : Within p u) : Optimal C p.d w := by
  intro n S rule x correct
  have k : Computes p w u n rule x :=
    fun r v => correct _ (p.valid r (m.contains v))
  obtain ⟨r,v,l⟩ := lower g m k
  obtain ⟨j,e⟩ := counts.mp ⟨_,k r v⟩
  exact ⟨_,p.valid _ (m.contains v),j,e,l j e⟩

end
end ReasonProblem.Freedom
