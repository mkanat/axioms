import Knowing.Plug

/-! # Checking an affine combination by a chain of two-bit labels -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

variable {I T K : Type} {v : ℕ}
  (base : K → I) (row : K → T) (coef : K → Fin v → Bit)
  (a : I → Bit) (b : T × Fin v → Bit) (y : K → Bit)

def mix : Net ((I ⊕ T × Fin v) ⊕ K) (K × Fin v) where
  between := fun i z j w => i.1 = j.1 → i.2.val+1 = j.2.val →
    w.2 = z.2 + coef i.1 i.2 * z.1
  output
    | (k,i), z, .inl (.inl h), c => i.val = 0 → h = base k → z.2 = c
    | (k,i), z, .inl (.inr h), c => h = (row k,i) → z.1 = c
    | (k,i), z, .inr h, c => i.val+1 = v → h = k → z.2 + coef k i * z.1 = c

def accum (k : K) (n : ℕ) :=
  a (base k) + running (fun i _ (_ : Unit) => coef k i * b (row k,i))
    (fun _ => ()) n ()

theorem accum_step (k : K) (i : Fin v) :
    accum base row coef a b k (i.val+1) =
      accum base row coef a b k i.val + coef k i * b (row k,i) := by
  simp only [accum,run_add,add_assoc]

theorem accum_end (k : K) :
    accum base row coef a b k v =
      a (base k) + ∑ i, coef k i * b (row k,i) := by
  simp only [accum,ran]

theorem mix_complete (eq : ∀ k, a (base k) + ∑ i, coef k i * b (row k,i) = y k) :
    (mix base row coef).accept (Sum.elim (Sum.elim a b) y) := by
  refine ⟨fun p => (b (row p.1,p.2),accum base row coef a b p.1 p.2.val),?_,?_⟩
  · rintro ⟨k,i⟩ ⟨h,j⟩ _ he next
    change k = h at he
    subst h
    change i.val+1 = j.val at next
    dsimp only
    rw [← next,accum_step]
  rintro ⟨k,i⟩ ((h|h)|h)
  · intro zero he
    subst h
    simp [accum,zero,running]
  · rintro rfl
    rfl
  rintro last rfl
  dsimp only [Sum.elim_inr]
  rw [← accum_step,last,accum_end,eq]


theorem mix_iff (pos : 0 < v) :
    (mix base row coef).accept (Sum.elim (Sum.elim a b) y) ↔
    ∀ k, a (base k) + ∑ i, coef k i * b (row k,i) = y k := by
  refine ⟨?_,mix_complete base row coef a b y⟩
  rintro ⟨z,between,out⟩ k
  have second (i : Fin v) : (z (k,i)).1 = b (row k,i) :=
    out (k,i) (.inl (.inr (row k,i))) rfl
  have prefixSum (n : ℕ) (hn : n < v) :
      (z (k,⟨n,hn⟩)).2 = accum base row coef a b k n := by
    induction n with
    | zero =>
      have first : (z (k,⟨0,hn⟩)).2 = a (base k) :=
        out (k,⟨0,hn⟩) (.inl (.inl (base k))) rfl rfl
      simp [first,accum,running]
    | succ n ih =>
      let i : Fin v := ⟨n,Nat.lt_of_succ_lt hn⟩
      let j : Fin v := ⟨n+1,hn⟩
      have ne : (k,i) ≠ (k,j) := fun e =>
        Nat.ne_of_lt (Nat.lt_succ_self n) (congrArg (fun p => p.2.val) e)
      have step : (z (k,j)).2 = (z (k,i)).2 + coef k i * (z (k,i)).1 :=
        between _ _ ne rfl rfl
      change (z (k,j)).2 = accum base row coef a b k (i.val+1)
      rw [step,second,accum_step,ih]
  let i : Fin v := ⟨v-1,by omega⟩
  have last : i.val+1 = v := by dsimp [i]; omega
  have g : (z (k,i)).2 + coef k i * (z (k,i)).1 = y k :=
    out (k,i) (.inr k) last rfl
  rwa [second,prefixSum i.val i.isLt,← accum_step,last,accum_end] at g

end Knowing.Packing.Split
