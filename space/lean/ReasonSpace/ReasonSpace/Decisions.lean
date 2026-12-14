import ReasonSpace.Core

namespace ReasonSpace

/-- Strict decisions on the objects being ranked, e.g. unordered distinct
pairs. Ties on the bookkeeping diagonal are supplied by definition. -/
structure Table (A : Type*) where
  before : A → A → Prop
  asymm : ∀ {x y}, before x y → ¬ before y x
  chain : ∀ {x y z}, x ≠ y → y ≠ z → x ≠ z → before x y → before y z → before x z
  ties : ∀ {x y z}, x ≠ y → y ≠ z → x ≠ z →
    ¬ before x y → ¬ before y x → ¬ before y z → ¬ before z y → ¬ before x z

namespace Table
variable {A : Type*} (t : Table A) {x y z : A}

def Tie (a b : A) := ¬ t.before a b ∧ ¬ t.before b a

theorem irrefl (a : A) : ¬ t.before a a := fun h => t.asymm h h
theorem neq (h : t.before x y) : x ≠ y := by rintro rfl; exact t.irrefl _ h

theorem chain' (a : t.before x y) (b : t.before y z) : t.before x z :=
  t.chain (t.neq a) (t.neq b) (by rintro rfl; exact t.asymm a b) a b

theorem tie_chain (a : t.Tie x y) (b : t.Tie y z) : t.Tie x z := by
  by_cases e : x = y
  · exact e.symm ▸ b
  by_cases f : y = z
  · exact f ▸ a
  by_cases g : x = z
  · subst z; exact ⟨t.irrefl x,t.irrefl x⟩
  exact ⟨t.ties e f g a.1 a.2 b.1 b.2,t.ties (Ne.symm f) (Ne.symm e) (Ne.symm g) b.2 b.1 a.2 a.1⟩

def degrees : Setoid A where
  r := t.Tie
  iseqv := ⟨fun a => ⟨t.irrefl a,t.irrefl a⟩,fun h => ⟨h.2,h.1⟩,fun h k => t.tie_chain h k⟩

theorem mixed_left (a : t.Tie x y) (b : t.before y z) : t.before x z := by
  by_contra h
  exact (t.tie_chain (x := y) (y := x) ⟨a.2,a.1⟩
    ⟨h,fun hz => a.2 (t.chain' b hz)⟩).1 b

theorem mixed_right (a : t.before x y) (b : t.Tie y z) : t.before x z := by
  by_contra h
  exact (t.tie_chain (y := z) (z := y) ⟨h,fun hz => b.2 (t.chain' hz a)⟩
    ⟨b.2,b.1⟩).1 a

theorem weak (a : ¬ t.before y x) (b : ¬ t.before z y) : ¬ t.before z x := by
  intro e
  by_cases f : t.before x y
  · exact b (t.chain' e f)
  · exact b (t.mixed_right e ⟨f,a⟩)

@[instance_reducible] def ranking : PartialOrder (Quotient t.degrees) where
  le := Quotient.lift₂ (fun a b => ¬ t.before b a) (by
    intro x y z w h k
    have hx : t.Tie x z := h
    have hy : t.Tie y w := k
    apply propext
    exact not_congr ⟨fun u => t.mixed_right (t.mixed_left ⟨hy.2,hy.1⟩ u) hx,
      fun u => t.mixed_right (t.mixed_left hy u) ⟨hx.2,hx.1⟩⟩)
  le_refl := by rintro ⟨a⟩; exact t.irrefl a
  le_trans := by rintro ⟨a⟩ ⟨b⟩ ⟨c⟩ h k; exact t.weak h k
  le_antisymm := by rintro ⟨a⟩ ⟨b⟩ h k; exact Quotient.sound (show t.Tie a b from ⟨k,h⟩)

theorem total (a b : Quotient t.degrees) : t.ranking.le a b ∨ t.ranking.le b a := by
  induction a using Quotient.inductionOn with
  | _ a =>
    induction b using Quotient.inductionOn with
    | _ b =>
      by_cases h : t.before b a
      · exact Or.inr (t.asymm h)
      · exact Or.inl h

end Table

/- Possible completions can themselves be indexed by any type. -/
namespace Record
variable {M : Type*}
def Forced (R A : Set M) := R.Nonempty ∧ R ⊆ A
def Blocked (R A : Set M) := Disjoint R A
def Undecided (R A : Set M) := (R ∩ A).Nonempty ∧ (R \ A).Nonempty

theorem persists {R S A : Set M} (h : Forced R A) (sub : S ⊆ R) (ok : S.Nonempty) :
    Forced S A := ⟨ok,sub.trans h.2⟩

theorem blocked {R S A : Set M} (h : Blocked R A) (sub : S ⊆ R) :
    Blocked S A := Disjoint.mono_left sub h

theorem choice {R A : Set M} (h : Undecided R A) :
    Forced (R ∩ A) A ∧ Forced (R \ A) Aᶜ :=
  ⟨⟨h.1,fun _ k => k.2⟩,⟨h.2,fun _ k => k.2⟩⟩

end Record
end ReasonSpace
