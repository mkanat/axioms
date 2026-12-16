import ReasonProblem.Counting
import ReasonProblem.Requirements

/-! Equality and operations relative to a family of questions. -/
namespace ReasonProblem.Objects
universe u v w t
variable {X : Type u} {Y : Type v} {Z : Type w} {I : Type t}

/-- Only realized answers are objects. In the application Y is a whole row. -/
abbrev Obj (ask : X → Y) := Set.range ask
def name (ask : X → Y) (x : X) : Obj ask := ⟨ask x, x, rfl⟩

theorem covers (ask : X → Y) : Function.Surjective (name ask) := by
  rintro ⟨_, x, rfl⟩
  exact ⟨x, rfl⟩

theorem same (ask : X → Y) (x y : X) : name ask x = name ask y ↔ ask x = ask y :=
  ⟨congrArg Subtype.val, fun eq => Subtype.ext eq⟩

/-- A formula for an operation must be independent of the descriptions of
all its inputs. The output can itself be a row of answers. -/
theorem factor (p : X → Y) (onto : Function.Surjective p) (f : X → Z) :
    (∃! g : Y → Z, ∀ x, g (p x) = f x) ↔ ∀ a b, p a = p b → f a = f b := by
  constructor
  · rintro ⟨g, h, _⟩ a b e
    rw [← h a, ← h b, e]
  intro h
  choose rep hr using onto
  refine ⟨fun y => f (rep y), fun x => h _ _ (hr _), ?_⟩
  intro g hg
  funext y
  exact (congrArg g (hr y)).symm.trans (hg _)

theorem operation (ask : X → Y) (f : (I → X) → Z) :
    (∃! g : (I → Obj ask) → Z, ∀ x, g (name ask ∘ x) = f x) ↔
      ∀ a b, (∀ i, ask (a i) = ask (b i)) → f a = f b := by
  have onto : Function.Surjective (fun x : I → X => name ask ∘ x) := by
    intro y
    choose x hx using fun i => covers ask (y i)
    exact ⟨x, funext hx⟩
  rw [factor _ onto]
  simp only [funext_iff, Function.comp_apply, same]

/-- The correspondence is unique on realized states. -/
theorem canonical (ask : X → Y) (code : X → Z)
    (h : ∀ a b, code a = code b ↔ ask a = ask b) :
    ∃! e : Obj code ≃ Obj ask, ∀ x, e (name code x) = name ask x := by
  obtain ⟨f, hf, _⟩ := (factor _ (covers code) (name ask)).mpr (by simp [same, h])
  obtain ⟨g, hg, _⟩ := (factor _ (covers ask) (name code)).mpr (by simp [same, h])
  have l : Function.LeftInverse g f := by
    intro z
    obtain ⟨x, rfl⟩ := covers code z
    rw [hf, hg]
  have r : Function.RightInverse g f := by
    intro z
    obtain ⟨x, rfl⟩ := covers ask z
    rw [hg, hf]
  refine ⟨⟨f, g, l, r⟩, hf, ?_⟩
  intro e he
  apply Equiv.ext
  intro z
  obtain ⟨x, rfl⟩ := covers code z
  exact (he x).trans (hf x).symm

theorem least {A Q B M : Type} [Nonempty B] (ask : A → Q → B) (keep : A → M) :
    Enough (exactGoal ask) keep ↔
      ∃! g : Obj keep → Obj ask, ∀ x, g (name keep x) = name ask x := by
  rw [row, factor _ (covers keep)]
  simp only [same]

/-- Two overlapping admissible mergers need not allow the third. -/
def offer : Problem (Fin 3) Unit Bool := fun x _ y =>
  (x = 0 → y = false) ∧ (x = 2 → y = true)

theorem overlap : Joint offer {0, 1} ∧ Joint offer {1, 2} ∧ ¬ Joint offer {0, 2} := by
  refine ⟨fun _ => ⟨false, ?_⟩, fun _ => ⟨true, ?_⟩, ?_⟩
  · intro x hx
    simp at hx
    rcases hx with rfl | rfl <;> simp [offer]
  · intro x hx
    simp at hx
    rcases hx with rfl | rfl <;> simp [offer]
  intro h
  obtain ⟨y, hy⟩ := h ()
  exact Bool.false_ne_true (((hy 0 (by simp)).1 rfl).symm.trans ((hy 2 (by simp)).2 rfl))

open Counting
abbrev Past := Σ A : Type, History A
structure Test where
  state : Type
  finite : Fintype state
  start : state
  update : state → state
  target : state

def askRegister (h : Past) (q : Test) := h.2.run q.start q.update = q.target

theorem count_object : ∃! e : Obj (fun h : Past => count h.2) ≃ Obj askRegister,
    ∀ h, e (name (fun h : Past => count h.2) h) = name askRegister h := by
  apply canonical
  intro a b
  rw [count_eq, matching_iff]
  constructor
  · intro eq
    funext q
    exact congrArg (· = q.target) (@eq _ q.finite q.start q.update)
  intro eq X inst z f
  exact Eq.mp (congrFun eq ⟨X, inst, z, f, b.2.run z f⟩).symm rfl

end ReasonProblem.Objects
