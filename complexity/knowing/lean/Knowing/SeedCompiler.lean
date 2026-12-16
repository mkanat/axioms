import Knowing.ColumnCost

/-! # One polynomial compilation bound before the label length is chosen -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

open Computability ComplexityTheory

def need (n : ℕ) := (n+2)^6
def alphabet (t : ℕ) := Nat.clog 2 (2*(t*t))

variable {V : Type} {e : V → Word} {r t n : V → ℕ}
    {T U : V → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
    [∀ i, Code (U i)] [∀ i, Fintype (U i)]

theorem need_cost (size : E e n) : E e (fun i => need (n i)) :=
  (size.add (fixed 2)).pow_const 6

theorem alpha_cost (len : E e t) :
    E e (fun i => alphabet (t i)) ∧ Sized e (fun i => 2^alphabet (t i)) := by
  have k := (fixed 2).mul (len.mul len)
  exact ⟨k.clog,k.round.bound⟩

theorem alpha_large (t) : 2*(t*t) ≤ 2^alphabet t := Nat.le_pow_clog (by decide) _

abbrev scale (e : V → Word) (x : widthArg V) := (widthInput e x).length
abbrev lengthFor (e : V → Word) (x : widthArg V) := need (scale e x)
abbrev depthFor (e : V → Word) (x : widthArg V) := alphabet (lengthFor e x)

abbrev Bundle (e : V → Word) (T : V → Type) (x : widthArg V) :=
  Data (T x.1) x.2 (lengthFor e x) (depthFor e x)

abbrev Compiled (e : V → Word) (T : V → Type) := Sigma (Bundle e T) → Word

variable {v : ∀ i, Finset (U i) → Bool} {f : ∀ i, Finset (U i) → Finset (T i)}
    {D : Word → Bool}

theorem compile (keys : Small e T) (s : Small e U) (valid : Point e v) (read : Point e f)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    ∃ make : Compiled e T, E (extra (widthInput e) (Bundle e T)) make ∧
      (∀ x : widthArg V, ∀ a : Bundle e T x, D (make ⟨x,a⟩) = true ↔
        ∃ w, v x.1 w = true ∧
          column a.2.1 a.2.2 (Hash.value a.1 (f x.1 w)) = true) ∧
      ∃ b, Sized (widthInput e) b ∧ ∀ x a, (make ⟨x,a⟩).length ≤ b x := by
  let M := fun _ : V => ℕ
  let A := Bundle e T
  have width := inner e M
  have len : E (widthInput e) (lengthFor e) := need_cost (input (widthInput e)).length
  obtain ⟨alpha,round⟩ := alpha_cost len
  have data : Readable (widthInput e) A := all_reader (keys.sets.up M) width len alpha round
  have domain : Small (extra (widthInput e) A) (fun x => U x.1.1) := (s.sets.up M).up A
  have np := single_query domain ((valid.up M).up A) ((read.up M).up A) (width.up A)
    (len.up A) (alpha.up A) (inner _ _)
  obtain ⟨q,cost,eq⟩ := np.compile
  obtain ⟨g,hg,red⟩ := hard
  have fast : E raw g := ⟨g,hg,fun _ => rfl⟩
  have clock := fast.pull _ cost
  obtain ⟨_,sz,le⟩ := data.sizes
  obtain ⟨b,cap,fit⟩ := clock.length_bound.uniform sz le
  exact ⟨fun z => g (q z),clock,fun x a =>
    (red (q ⟨x,a⟩)).symm.trans (eq ⟨x,a⟩),b,cap.bound,fit⟩

theorem unique_label {A B : Type} {v : Finset B → Bool} {f : Finset B → Finset A}
    {r t u : ℕ} (cols : A → Masks r) (c : Maps r t u) (x : Seed r t u) {y : Finset A}
    (unique : ∀ z, (∃ w, v w = true ∧ f w = z) ↔ z=y) {ans : Bool}
    (ok : ans = true ↔ ∃ w, v w = true ∧ column c x (Hash.value cols (f w)) = true) :
    ans = column c x (Hash.value cols y) := by
  rw [Bool.eq_iff_iff,ok]
  constructor
  · rintro ⟨w,h,g⟩
    rwa [(unique _).mp ⟨w,h,rfl⟩] at g
  intro h
  obtain ⟨w,good,e⟩ := (unique _).mpr rfl
  exact ⟨w,good,by rwa [e]⟩

end Knowing.RoundProof
