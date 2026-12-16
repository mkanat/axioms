import Knowing.SignedTests

/-! # A bounded monotone counter for a shared circuit

The successive inputs to negations form a binary word. Appending the
output bit gives a monotone integer whose parity is the answer. Conversely
a bounded integer can be read this way, one fewer negation than bits.
The size depends on the number of levels and the cost of its thresholds.
-/

noncomputable section
namespace Knowing.Inversions
open scoped Classical

variable {X : Type} {src A B : Set (Signal X)} {f g : Signal X} {s b : ℕ}

theorem Code.includes (c : Code src s b A) : src ⊆ A := by
  induction c with
  | start => exact Set.Subset.rfl
  | join _ _ _ _ ih | inv _ _ ih => exact ih.trans (Set.subset_insert _ _)

theorem Code.follow {u d : ℕ} (c : Code src s b A) (p : Code A u d B) :
    Code src (s+u) (b+d) B := by
  induction p with
  | start => exact c
  | join op _ h k ih => exact .join op ih h k
  | inv _ h ih => exact .inv ih h

section
variable [Preorder X]

def Ordered (h : X → ℕ) (A : Set (Signal X)) :=
  ∀ x y, x ≤ y → h x ≤ h y ∧ (h x = h y → ∀ g ∈ A, g x → g y)

/-- Appending a bit only needs the previous signals to be monotone
on comparable inputs with identical earlier words. -/
theorem ordered (c : Code src s b A) (base : ∀ g ∈ src, Monotone g) :
    ∃ h : X → ℕ, (∀ x, h x < 2^b) ∧ Ordered h A := by
  induction c with
  | start => exact ⟨fun _ => 0, by simp, fun _ _ h => ⟨le_rfl,fun _ g hg => base g hg h⟩⟩
  | @join s b A a d op _ ha hd ih =>
    obtain ⟨h,l,o⟩ := ih
    refine ⟨h,l,fun x y xy => ⟨(o x y xy).1,?_⟩⟩
    intro e g hg
    have keep := (o x y xy).2 e
    rcases Set.mem_insert_iff.mp hg with rfl | hg
    · cases op
      · exact Or.imp (keep a ha) (keep d hd)
      · exact And.imp (keep a ha) (keep d hd)
    exact keep _ hg
  | @inv s b A g _ hg ih =>
    obtain ⟨h,l,o⟩ := ih
    refine ⟨fun x => 2 * h x + bit (g x),?_,?_⟩
    · intro x
      dsimp only
      rw [pow_succ]
      have := l x
      have := bit_le (g x)
      omega
    intro x y xy
    dsimp only
    obtain ⟨le,keep⟩ := o x y xy
    have up : h x = h y → g x → g y := fun e => keep e g hg
    have small := bit_le (g x)
    have tiny := bit_le (g y)
    constructor
    · by_cases p : g x
      · by_cases q : g y
        · simp only [bit,p,q,ite_true]
          omega
        have : h x ≠ h y := fun e => q (up e p)
        omega
      simp only [bit,p,ite_false]
      split <;> omega
    intro e f hf
    have eq : h x = h y := by omega
    rcases Set.mem_insert_iff.mp hf with rfl | hf
    · intro a d
      simp [bit,a,d] at e
      omega
    exact keep eq f hf

def Counter (b : ℕ) (f : Signal X) (p : X → ℕ) :=
  Monotone p ∧ (∀ x, p x < 2^(b+1)) ∧ ∀ x, p x % 2 = bit (f x)

theorem outputCounter (c : Code src s b A) (out : f ∈ A) (base : ∀ g ∈ src, Monotone g) :
    ∃ p, Counter b f p := by
  obtain ⟨z,q,k⟩ := ordered c base
  refine ⟨fun x => 2 * z x + bit (f x),?_,?_,?_⟩
  · intro x y xy
    dsimp only
    obtain ⟨le,keep⟩ := k x y xy
    have := bit_le (f x)
    by_cases e : z x = z y
    · have up := keep e f out
      by_cases a : f x
      · simp [bit,a,up a,e]
      simp only [bit,a,ite_false,e]
      split <;> omega
    omega
  · intro x
    dsimp only
    rw [pow_succ]
    have := q x
    have := bit_le (f x)
    omega
  · intro x
    dsimp only
    have := bit_le (f x)
    omega

end

def Free (src : Set (Signal X)) (f : Signal X) := ∃ s A, Code src s 0 A ∧ f ∈ A

theorem Free.wire (h : f ∈ src) : Free src f := ⟨0,src,.start,h⟩

theorem Free.after (h : Free src f) (sub : src ⊆ A) :
    ∃ s B, Code A s 0 B ∧ f ∈ B := by
  obtain ⟨s,D,c,d⟩ := h
  obtain ⟨B,p,_,k⟩ := restrict (src := A) c id (fun _ hg => sub hg)
  exact ⟨_,_,p,k _ d⟩

theorem Free.join (a : Free src f) (d : Free src g) (op : Bool) :
    Free src (binaryGate op f g) := by
  obtain ⟨_,A,u,hf⟩ := a
  obtain ⟨_,_,v,hg⟩ := d.after u.includes
  exact ⟨_,_,.join op (u.follow v) (v.includes hf) hg,Set.mem_insert _ _⟩

theorem toCode (c : Gates src s A) : Code src s 0 A := by
  induction c with
  | start => exact .start
  | join op _ a d ih => exact .join op ih a d

open Dual

theorem available (a : Small src s f) (sub : src ⊆ A) : Small A s f := by
  obtain ⟨t,le,B,c,h⟩ := a
  obtain ⟨_,p,_,k⟩ := restrict (src := A) (toCode c) id (fun _ hg => sub hg)
  exact ⟨_,le,_,zero p,k _ h⟩

theorem composed {t : ℕ} (a : Small src s f) (d : Small src t g) (op : Bool) :
    Small src (s+t+1) (binaryGate op f g) := by
  obtain ⟨_,le,c⟩ := a
  obtain ⟨_,lt,k⟩ := d
  exact ⟨_,by omega,combine c k op⟩

/-- Split at the middle threshold. The negated high bit and positive
thresholds give all the thresholds of the remainder. -/
theorem parity_size (p : X → ℕ) (l : ∀ x, p x < 2^(b+1))
    (ready : ∀ j, 0 < j → j < 2^(b+1) → Small src s (fun x => j ≤ p x)) :
    ∃ t A, t+(s+2) ≤ 2^(b+1)*(s+2) ∧ Code src t b A ∧ (fun x => p x % 2 = 1) ∈ A := by
  induction b generalizing src p s with
  | zero =>
    have e : (fun x => p x % 2 = 1) = (fun x => 1 ≤ p x) := by
      funext x
      have := l x
      apply propext
      omega
    rw [e]
    obtain ⟨_,le,_,c,v⟩ := ready 1 (by decide) (by decide)
    exact ⟨_,_,by norm_num; omega,toCode c,v⟩
  | succ b ih =>
    let m := 2^(b+1)
    have pos : 0 < m := Nat.pow_pos (by decide)
    have twice : 2^(b+1+1) = m*2 := pow_succ _ _
    rw [twice] at l ready
    obtain ⟨t,tc,A,c₀,h⟩ := ready m pos (by omega)
    let B := insert (fun x => ¬ m ≤ p x) A
    have inv : Code src (t+1) 1 B := .inv (toCode c₀) h
    let r := fun x => p x % m
    have low (x : X) : r x < m := Nat.mod_lt _ pos
    have rem (x : X) : p x = r x ∨ p x = m + r x := by
      have div : p x / m < 2 := (Nat.div_lt_iff_lt_mul pos).mpr (by rw [mul_comm]; exact l x)
      have decomp := Nat.mod_add_div (p x) m
      change r x + m * (p x / m) = p x at decomp
      rcases Nat.le_one_iff_eq_zero_or_eq_one.mp (by omega : p x / m ≤ 1) with e|e <;>
        rw [e] at decomp <;> simp at decomp <;> omega
    have next (j : ℕ) (hj : 0 < j) (small : j < m) : Small B (s+s+2) (fun x => j ≤ r x) := by
      let bottom := fun x => j ≤ p x
      let top := fun x => m + j ≤ p x
      have a : Small B s bottom := available (ready j hj (by omega)) inv.includes
      have d : Small B s top := available (ready (m+j) (by omega) (by omega)) inv.includes
      have neg : Small B 0 (fun x => ¬ m ≤ p x) := ⟨0,le_rfl,_,.start,Set.mem_insert _ _⟩
      have e : (fun x => j ≤ r x) = binaryGate false top (binaryGate true bottom
          (fun x => ¬ m ≤ p x)) := by
        funext x
        simp only [binaryGate,top,bottom,ite_true,Bool.false_eq_true,ite_false]
        have := low x
        have := rem x
        apply propext
        omega
      rw [e]
      exact (composed d (composed a neg true) false).weaken (by omega)
    obtain ⟨u,C,uc,d,out⟩ := ih (src := B) r low next
    have same : (fun x => p x % 2 = 1) = (fun x => r x % 2 = 1) := by
      funext x
      have even : m = 2^b * 2 := pow_succ _ _
      have := rem x
      apply propext
      omega
    rw [same, Nat.add_comm b 1]
    refine ⟨_,C,?_,inv.follow d,out⟩
    rw [Nat.add_comm 1 b,twice,show m*2*(s+2) = m*(s+s+2+2) by ring]
    change u+(s+s+2+2) ≤ m*(s+s+2+2) at uc
    omega

theorem parity (p : X → ℕ) (l : ∀ x, p x < 2^(b+1))
    (ready : ∀ j, 0 < j → j < 2^(b+1) → Free src (fun x => j ≤ p x)) :
    ∃ s A, Code src s b A ∧ (fun x => p x % 2 = 1) ∈ A := by
  have bounded (n : ℕ) (le : n ≤ 2^(b+1)) :
      ∃ s, ∀ j, 0 < j → j < n → Small src s (fun x => j ≤ p x) := by
    induction n with
    | zero => exact ⟨0,fun _ _ h => False.elim (by omega)⟩
    | succ n ih =>
      by_cases pos : 0 < n
      · obtain ⟨t,A,c,h⟩ := ready n pos le
        obtain ⟨u,k⟩ := ih (by omega)
        refine ⟨u+t,fun j a d => ?_⟩
        rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ d) with lt|rfl
        · exact (k _ a lt).weaken (by omega)
        exact ⟨_,by omega,A,zero c,h⟩
      exact ⟨0,fun _ a h => False.elim (by omega)⟩
  obtain ⟨_,h⟩ := bounded _ le_rfl
  obtain ⟨_,_,_,c,v⟩ := parity_size p l h
  exact ⟨_,_,c,v⟩

end Knowing.Inversions
