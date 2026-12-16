import Knowing.Fast

/-! # Registers, guards and restriction of a promise -/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

variable {I J : Type} {e : I → Word} {d : J → Word}

def Reg (e : I → Word) {A Γ : Type} (u : A → List Γ) (a : I → A) : Prop :=
  ∃ f, ComputableInPolyTime raw u f ∧ ∀ i, f (e i) = a i

def Test (e : I → Word) (p : I → Prop) :=
  ∃ f, ComputableInPolyTime raw encodeBool f ∧ ∀ i, f (e i) = true ↔ p i

variable {A B C X Y Z : Type} {u : A → List X} {v : B → List Y} {w : C → List Z}
  {a : I → A} {b : I → B} {p q : I → Prop}

theorem Reg.map {g : A → B} (h : Reg e u a) (hg : ComputableInPolyTime u v g) :
    Reg e v (fun x => g (a x)) := by
  obtain ⟨_,hf,ef⟩ := h
  exact ⟨_,hf.comp hg,fun i => by rw [Function.comp_apply,ef]⟩

theorem Reg.prod [Finite X] [Finite Y] (h : Reg e u a) (k : Reg e v b) :
    Reg e (encodeProdList u v) (fun i => (a i,b i)) := by
  obtain ⟨_,hf,ef⟩ := h
  obtain ⟨_,hg,eg⟩ := k
  exact ⟨_,hf.prodMk hg,fun i => by rw [ef,eg]⟩

theorem Reg.binary [Finite X] [Finite Y] {g : A × B → C} (h : Reg e u a) (k : Reg e v b)
    (hg : ComputableInPolyTime (encodeProdList u v) w g) :
    Reg e w (fun x => g (a x,b x)) := (h.prod k).map hg

theorem E.raw {a : I → Word} (h : E e a) : Reg e Blocks.raw a := h

theorem E.nat {n : I → ℕ} (h : E e n) : Reg e unaryUnit n := by
  obtain ⟨f,hf,ef⟩ := h
  refine ⟨_,hf.comp lengthP,fun i => ?_⟩
  rw [Function.comp_apply,ef]
  exact length_unary _

theorem E.bool {c : I → Bool} (h : E e c) : Reg e encodeBool c := by
  obtain ⟨f,hf,ef⟩ := h
  exact ⟨_,hf.comp computableInPolyTime_list_headD,fun i => by rw [Function.comp_apply,ef]; rfl⟩

theorem Reg.word {a : I → Word} (h : Reg e raw a) : E e a := h

theorem Reg.number {n : I → ℕ} (h : Reg e unaryUnit n) : E e n := by
  obtain ⟨g,hg,eg⟩ := h
  exact ⟨_,(hg.prodMk (constP false)).comp computableInPolyTime_list_replicate,
    fun i => by rw [Function.comp_apply,eg]; rfl⟩

theorem Reg.bit {c : I → Bool} (h : Reg e encodeBool c) : E e c :=
  (h.map computableInPolyTime_list_encodeBool_to_list).word

theorem Reg.test {c : I → Bool} (h : Reg e encodeBool c) :
    Test e (fun i => c i = true) := by
  obtain ⟨_,g,k⟩ := h
  exact ⟨_,g,fun i => by rw [k]⟩

theorem E.test {c : I → Bool} (h : E e c) : Test e (fun i => c i = true) := h.bool.test

theorem Test.decide (h : Test e p) [DecidablePred p] : E e (fun i => Decidable.decide (p i)) := by
  obtain ⟨_,hf,ef⟩ := h
  exact Reg.bit ⟨_,hf,fun i => Bool.eq_iff_iff.mpr (by rw [ef,decide_eq_true_eq])⟩

theorem Test.iff (h : Test e p) (k : ∀ i, p i ↔ q i) : Test e q := by
  rwa [← funext (fun i => propext (k i))]

theorem Test.pull (h : Test e p) (f : J → I) (u : E d (fun x => e (f x))) :
    Test d (fun x => p (f x)) := by
  obtain ⟨_,hf,ef⟩ := h
  obtain ⟨_,hg,eg⟩ := u
  exact ⟨_,hg.comp hf,fun i => by rw [Function.comp_apply,eg]; exact ef _⟩

theorem Test.not (h : Test e p) : Test e (fun x => ¬ p x) := by
  obtain ⟨_,hf,ef⟩ := h
  exact ⟨_,hf.not,fun i => by simp [Bool.eq_false_iff,ef]⟩

theorem Test.and (h : Test e p) (k : Test e q) : Test e (fun x => p x ∧ q x) := by
  obtain ⟨_,hf,ef⟩ := h
  obtain ⟨_,hg,eg⟩ := k
  exact ⟨_,hf.and hg,fun i => by simp [ef,eg]⟩

theorem Test.or (h : Test e p) (k : Test e q) : Test e (fun x => p x ∨ q x) := by
  obtain ⟨_,hf,ef⟩ := h
  obtain ⟨_,hg,eg⟩ := k
  exact ⟨_,hf.or hg,fun i => by simp [ef,eg]⟩

theorem Test.imp (h : Test e p) (k : Test e q) : Test e (fun x => p x → q x) :=
  (h.not.or k).iff fun _ => or_iff_not_imp_left.trans (by simp)

theorem Test.equiv (h : Test e p) (k : Test e q) : Test e (fun x => p x ↔ q x) :=
  ((h.imp k).and (k.imp h)).iff fun _ => iff_iff_implies_and_implies.symm

variable {T : I → Type} [∀ i, Code (T i)] {f g : ∀ i, T i}

theorem E.eq (h : E e f) (k : E e g) : Test e (fun i => f i = g i) :=
  (h.write.raw.binary k.write.raw computableInPolyTime_list_eq_bool).test.iff
    fun _ => by simp [Code.inj.eq_iff]

def on (e : I → Word) (p : I → Prop) (i : Subtype p) := e i.val

theorem E.on (h : E e f) (p : I → Prop) : E (Fast.on e p) (fun i => f i.val) :=
  h.pull _ (input _)

theorem Test.on (h : Test e p) (q : I → Prop) : Test (Fast.on e q) (fun i => p i.val) :=
  h.pull _ (input _)

/-- Correctness can be branch-specific. Both machines have a total clock. -/
theorem Test.cases (h : Test e p)
    (yes : E (Fast.on e p) (fun i => f i.val))
    (no : E (Fast.on e (fun x => ¬p x)) (fun i => f i.val)) : E e f := by
  obtain ⟨b,hb,eb⟩ := h
  obtain ⟨u,hu,eu⟩ := yes
  obtain ⟨v,hv,ev⟩ := no
  refine ⟨_,hb.ite hu hv,fun i => ?_⟩
  split
  next hi => exact eu ⟨i,(eb i).mp hi⟩
  next hi => exact ev ⟨i,mt (eb i).mpr hi⟩

theorem Test.choose (h : Test e p) [DecidablePred p] (yes : E e f) (no : E e g) :
    E e (fun i => if p i then f i else g i) := by
  apply h.cases
  · exact (yes.on _).congr fun i => (ite_eq_left i.property).symm
  exact (no.on _).congr fun i => (ite_eq_right i.property).symm

end Knowing.Fast
