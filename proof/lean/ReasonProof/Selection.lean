import ReasonProof.Reuse

/-! A list supplied by saying which entry to include next. Finiteness and
induction by proper restrictions from the formation argument alone. -/
namespace ReasonProof.Reuse
open ReasonProblem.Structural
universe v
variable {C : Type v}

def all (C : Type v) (_ : C) := True
def add (i : C) (S : C → Prop) (d : C) := S d ∨ d = i

def listRule (L : (C → Prop) → Prop) (S : C → Prop) :=
  (∀ d, ¬S d) ∨ ∃ i T, L T ∧ ∀ d, S d ↔ add i T d

theorem list_positive : Positive (@listRule C) :=
  fun {_ _} h _ v => v.elim Or.inl fun ⟨i, T, t, l⟩ => .inr ⟨i, T, h T t, l⟩

abbrev Listed : (C → Prop) → Prop := Forced listRule

theorem empty : Listed (fun _ : C => False) := closed list_positive _ (.inl (fun _ => id))

theorem insert (i : C) {S T : C → Prop} (h : Listed T) (e : ∀ d, S d ↔ add i T d) :
    Listed S := closed list_positive _ (.inr ⟨i, T, h, e⟩)

theorem added (i : C) {S : C → Prop} (h : Listed S) : Listed (add i S) :=
  insert i h (fun _ => Iff.rfl)

theorem check {R N : C → Prop} (point : ∀ d, R d ∨ N d) {S : C → Prop} (h : Listed S) :
    Below S R ∨ ∃ d, S d ∧ N d := by
  apply invariant list_positive (P := fun T => Below T R ∨ ∃ d, T d ∧ N d) _ S h
  intro T t
  rcases t with none|⟨i, U, ih, e⟩
  · exact .inl (fun d hd => (none d hd).elim)
  rcases ih with ok|⟨d, atD, bad⟩
  · rcases point i with a|b
    · exact .inl fun d v => ((e d).mp v).elim (ok d) (fun f => f.symm ▸ a)
    exact .inr ⟨i, (e i).mpr (.inr rfl), b⟩
  exact .inr ⟨d, (e d).mpr (.inl atD), bad⟩

def Smaller (T S : C → Prop) := Below T S ∧ ∃ i, S i ∧ ¬T i

def Descend (S : C → Prop) :=
  ∀ P : (C → Prop) → Prop, (∀ T, Below T S → (∀ U, Smaller U T → P U) → P T) →
    ∀ T, Below T S → P T

/-- A smaller selection either drops the last entry or loses an entry from
the earlier part. This argument works for every order of deletion. -/
theorem descend : Below (@Listed C) Descend := by
  refine invariant list_positive (P := @Descend C) ?_
  intro S hs P next
  rcases hs with none|⟨c, B, b, e⟩
  · exact fun T sub => next T sub (fun _ ⟨_, i, h, _⟩ => (none i (sub i h)).elim)
  have earlier : Below B S := fun i h => (e i).mpr (.inl h)
  have simpler := b P (fun T sub => next T (fun i h => earlier i (sub i h)))
  let Q := fun T => ∀ R, Below R (add c T) → P R
  have cover : ∀ T, Below T B → (∀ U, Smaller U T → Q U) → Q T := by
    intro T sub ih R below
    apply next R (fun i h => (e i).mpr ((below i h).elim
      (fun v => .inl (sub i v)) Or.inr))
    rintro U ⟨k, i, ri, ui⟩
    rcases below i ri with ti|same
    · let V := fun d => T d ∧ U d
      exact ih V ⟨fun _ a => a.1, i, ti, fun h => ui h.2⟩ U
        (fun d h => (below d (k d h)).elim (fun g => .inl ⟨g, h⟩) Or.inr)
    · exact simpler U fun d h =>
        (below d (k d h)).elim (sub d)
          (fun u => (ui ((u.trans same.symm) ▸ h)).elim)
  exact fun T sub => b Q cover B (fun _ => id) T (fun i h => (e i).mp (sub i h))

end ReasonProof.Reuse
