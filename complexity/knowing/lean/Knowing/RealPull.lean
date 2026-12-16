import Knowing.SplitCost

/-! # Substituting constants and input bits without adding any real gates -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
namespace Rewire
variable {q n s t g : ℕ}

abbrev Tap (q : ℕ) := Prop ⊕ Fin q

def read (x : Subsets q) : Tap q → Prop
  | .inl a => a
  | .inr i => i ∈ x

def data (f : Fin n → Tap q) (x : Subsets q) : Subsets n :=
  univ.filter fun i => read x (f i)

def wire (f : Fin n → Tap q) : Wire n g → Wire q g
  | .const c => .const c
  | .input i => match f i with
    | .inl a => .const (if a then 1 else 0)
    | .inr j => .input j
  | .gate i => .gate i

def pull (C : MonotoneRealCircuit t n s) (f : Fin n → Tap q) :
    MonotoneRealCircuit t q s where
  gateFn := C.gateFn
  gateMono := C.gateMono
  gateIn := fun i j => wire f (C.gateIn i j)
  out := wire f C.out

theorem equal (C : MonotoneRealCircuit t n s) (f : Fin n → Tap q) (x : Subsets q) :
    (pull C f).eval x = C.eval (data f x) := by
  have prior : ∀ (m : ℕ) (h : m ≤ s),
      (pull C f).evalPrefix x m h = C.evalPrefix (data f x) m h := by
    intro m
    induction m with
    | zero => intro; funext i; exact Fin.elim0 i
    | succ m ih =>
      intro h
      funext i
      unfold MonotoneRealCircuit.evalPrefix
      rw [ih]
      split
      · rfl
      apply congrArg (C.gateFn ⟨m,h⟩)
      funext j
      simp only [pull]
      cases C.gateIn ⟨m,h⟩ j with
      | const => rfl
      | gate => rfl
      | input u =>
        have cell : u ∈ data f x ↔ read x (f u) := by simp [data]
        cases r : f u with
        | inl p => by_cases hp : p <;> simp [wire,cell,r,read,hp]
        | inr b => by_cases hb : b ∈ x <;> simp [wire,cell,r,read,hb]
  unfold MonotoneRealCircuit.eval
  change (pull C f).evalWire x le_rfl (wire f C.out) = _
  generalize C.out = w
  cases w with
  | const => rfl
  | gate i => exact congrFun (prior s le_rfl) i
  | input i =>
    have cell : i ∈ data f x ↔ read x (f i) := by simp [data]
    cases h : f i with
    | inl p => by_cases hp : p <;> simp [wire,cell,h,read,hp,MonotoneRealCircuit.evalWire]
    | inr j => by_cases hj : j ∈ x <;> simp [wire,cell,h,read,hj,MonotoneRealCircuit.evalWire]

theorem realize (a : Fin n → Signal (Subsets q)) (ok : ∀ i, a i ∈ bits q) :
    ∃ f : Fin n → Tap q, ∀ x, data f x = univ.filter (fun i => a i x) := by
  have pick (i : Fin n) : ∃ f : Tap q, ∀ x, read x f ↔ a i x := by
    rcases ok i with ⟨b,h⟩|⟨j,h⟩
    · exact ⟨.inl b,fun x => by rw [h]; rfl⟩
    exact ⟨.inr j,fun x => by rw [h]; rfl⟩
  choose f hf using pick
  exact ⟨f,fun x => filter_congr fun i _ => hf i x⟩

end Rewire

end Knowing.Packing.Split
