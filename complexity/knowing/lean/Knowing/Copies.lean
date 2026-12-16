import Knowing.CopyHalf

/-! # A monotone circuit from an array of independent instances -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

variable {I J X : Type} {s b : ℕ} {B : Set (Signal X)}
  {p : Signal X} {o : X}

theorem bundle_low (low : leastWire B o) (I : Type) :
    leastWire (bundle I B) (fun _ => o) := by
  rintro f (⟨a,rfl⟩|⟨i,g,h,rfl⟩) x
  · exact id
  · exact low g h (x i)

theorem choose_blocks [Fintype I] [Fintype J] (o : X) (off : ¬ p o)
    (size : Fintype.card I ≤ Fintype.card J)
    (h : Circuit (bundle J B) s b (copies J p)) : Circuit (bundle I B) s b (copies I p) := by
  let Z := Fin (Fintype.card J - Fintype.card I)
  let e : I ⊕ Z ≃ J := Fintype.equivOfCardEq (by simp [Z, Nat.add_sub_of_le size])
  let R (x : I → X) (j : J) : X := Sum.elim x (fun _ => o) (e.symm j)
  apply h.pull R
  · rintro f (⟨c,rfl⟩|⟨j,a,ha,rfl⟩)
    · exact Or.inl ⟨c,rfl⟩
    obtain ⟨j,rfl⟩ := e.surjective j
    rcases j with j|j
    · exact Or.inr ⟨j,a,ha,by funext x; simp [R]⟩
    · exact Or.inl ⟨a o,by funext x; simp [R]⟩
  · intro x
    simp only [copies]
    rw [← e.exists_congr_right]
    simp [R,Sum.exists,off]

theorem half_copies (low : leastWire B o) (off : ¬ p o)
    (h : Circuit (bundle (I ⊕ I) B) s (b+1) (copies (I ⊕ I) p)) :
    Circuit (bundle I B) s b (copies I p) := by
  apply half (B:=bundle I B) (p:=copies I p) (fun c => Or.inl ⟨c,rfl⟩) (bundle_low low I) (by simp [copies,off])
    (fun x y => Sum.elim x y) _ _ _ h
  · intros; simp [copies,Sum.exists]
  · rintro y f (⟨c,rfl⟩|⟨i,a,ha,rfl⟩)
    · exact .inl ⟨_,rfl⟩
    rcases i with i|i
    · exact .inr ⟨i,a,ha,rfl⟩
    exact .inl ⟨a (y i),rfl⟩
  · rintro x f (⟨c,rfl⟩|⟨i,a,ha,rfl⟩)
    · exact .inl ⟨_,rfl⟩
    rcases i with i|i
    · exact .inl ⟨a (x i),rfl⟩
    exact .inr ⟨i,a,ha,rfl⟩

theorem eliminate [Fintype I] (hc : constants B) (low : leastWire B o)
    (off : ¬ p o) (room : 2^b ≤ Fintype.card I)
    (h : Circuit (bundle I B) s b (copies I p)) : Computes B s p := by
  induction b generalizing I with
  | zero =>
    have e : Circuit B s 0 p := by
      apply h.pull (fun x _ => x)
      · rintro f (⟨c,rfl⟩|⟨i,a,ha,rfl⟩)
        · exact hc c
        exact ha
      intro x
      have pos := Fintype.card_pos_iff.mp (show 0 < Fintype.card I by simpa [Nat.lt_iff_add_one_le] using room)
      exact ⟨fun ⟨_,a⟩ => a,fun a => ⟨Classical.choice pos,a⟩⟩
    obtain ⟨A,r,mp⟩ := e
    exact ⟨A,zero r,mp⟩
  | succ b ih =>
    let J := Fin (2^b)
    have fits : Fintype.card (J ⊕ J) ≤ Fintype.card I := by
      rw [Nat.pow_succ,Nat.mul_two] at room
      simpa [J] using room
    exact ih (by simp [J]) (half_copies low off (choose_blocks o off fits h))

end Knowing.Packing
