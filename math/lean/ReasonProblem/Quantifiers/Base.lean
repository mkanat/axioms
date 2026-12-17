import ReasonProblem.Quantifiers.Local

/-! Countable reasoning in the proof. Start with evidence, then
allow negation and disjunction over a list indexed by the numerals. -/
namespace ReasonProblem.Quantifiers
open Possibility
variable {X : Type} {c : X → Replies} {P R : X → Prop}

def Seen (c : X → Replies) (P : X → Prop) :=
  ∀ x, P x → ∃ n, ∀ y, Prefix (c x) (c y) n → P y

inductive Generated (c : X → Replies) : (X → Prop) → Prop
  | evidence (P : X → Prop) : Seen c P → Generated c P
  | deny {P : X → Prop} : Generated c P → Generated c (fun x => ¬P x)
  | any (D : ℕ → X → Prop) : (∀ n, Generated c (D n)) → Generated c (fun x => ∃ n, D n x)

abbrev Built := Generated (id : Replies → Replies)

theorem Generated.change (h : Generated c P) (e : ∀ x, P x ↔ R x) : Generated c R :=
  (show P = R from funext fun x => propext (e x)) ▸ h

theorem Generated.choices {T : Type} [Countable T] (D : T → X → Prop)
    (h : ∀ t, Generated c (D t)) : Generated c (fun x => ∃ i, D i x) := by
  cases isEmpty_or_nonempty T with
  | inl t =>
    exact .evidence _ fun _ ⟨i,_⟩ => (t.false i).elim
  | inr t =>
    obtain ⟨f,g⟩ := exists_surjective_nat T
    exact (Generated.any (fun n => D (f n)) (fun _ => h _)).change
      (fun _ => ⟨fun ⟨n,k⟩ => ⟨f n,k⟩,by
        rintro ⟨i,k⟩
        obtain ⟨n,rfl⟩ := g i
        exact ⟨n,k⟩⟩)

theorem Generated.every {T : Type} [Countable T] (D : T → X → Prop)
    (h : ∀ t, Generated c (D t)) : Generated c (fun x => ∀ i, D i x) :=
  (Generated.choices (fun t x => ¬D t x) (fun _ => (h _).deny)).deny.change
    (fun _ => by simp)

theorem Generated.either (h : Generated c P) (k : Generated c R) :
    Generated c (fun x => P x ∨ R x) := by
  let D : Bool → X → Prop := fun b => if b then R else P
  have d : ∀ b, Generated c (D b) := by
    intro b
    cases b
    · exact h
    exact k
  exact (Generated.choices D d).change (fun _ => by simp [D])

theorem Generated.both (h : Generated c P) (k : Generated c R) :
    Generated c (fun x => P x ∧ R x) :=
  (h.deny.either k.deny).deny.change (fun _ => by simp)

theorem seen {P : Replies → Prop} (e : Open P) : Built P := .evidence _ e

theorem seen_on_range {c : X → Replies} (P : X → Prop) :
    Seen c P ↔ ∃ R, Open R ∧ ∀ x, P x ↔ R (c x) := by
  constructor
  · intro h
    let R : Replies → Prop := fun p => ∃ n, ∀ y, Prefix p (c y) n → P y
    refine ⟨R,?_,fun x => ⟨h x,fun ⟨_,e⟩ => e x (fun _ _ => rfl)⟩⟩
    rintro p ⟨n,e⟩
    exact ⟨n,fun r k => ⟨n,fun y t => e y (link k t)⟩⟩
  rintro ⟨R,k,g⟩ x h
  obtain ⟨n,t⟩ := k _ ((g _).mp h)
  exact ⟨n,fun y u => (g y).mpr (t _ u)⟩

theorem restrict (c : X → Replies) {R : Replies → Prop} (h : Built R) :
    Generated c (fun x => R (c x)) := by
  induction h with
  | evidence P e => exact .evidence _ ((seen_on_range _).mpr ⟨P,e,fun _ => Iff.rfl⟩)
  | deny _ ih => exact ih.deny
  | any D _ ih => exact .any _ ih

theorem extension (c : X → Replies) (P : X → Prop) :
    Generated c P ↔ ∃ R, Built R ∧ ∀ x, P x ↔ R (c x) := by
  constructor
  · intro h
    induction h with
    | evidence P e =>
      obtain ⟨R,h,d⟩ := (seen_on_range P).mp e
      exact ⟨R,seen h,d⟩
    | deny _ ih =>
      obtain ⟨R,h,d⟩ := ih
      exact ⟨_,h.deny,fun x => not_congr (d x)⟩
    | any D _ ih =>
      choose R h d using ih
      exact ⟨_,.any R h,fun x => exists_congr fun n => d n x⟩
  rintro ⟨R,h,d⟩
  exact (restrict c h).change fun x => (d x).symm

end ReasonProblem.Quantifiers
