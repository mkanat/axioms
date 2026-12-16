import Knowing.GridPolynomial

/-! # A degree bound expressed without polynomial coefficients -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

variable {F : Type} [Field F] {d e : ℕ} {f g : F → F}

/-- Functions represented by a polynomial of degree strictly less than d.
The zero polynomial is allowed also for d = 0. -/
def Low : ℕ → (F → F) → Prop
  | 0, f => ∀ x, f x = 0
  | d+1, f => ∃ c : F, ∃ g : F → F, Low d g ∧ ∀ x, f x = c + x * g x

theorem coefficients (d : ℕ) (f : F → F) :
    Low d f ↔ ∃ p : Fin d → F, ∀ x, f x = ∑ j, p j * x^j.val := by
  induction d generalizing f with
  | zero => simp [Low]
  | succ d ih =>
    constructor
    · rintro ⟨c,g,small,eq⟩
      obtain ⟨p,ok⟩ := (ih g).mp small
      refine ⟨Fin.cons c p,fun x => ?_⟩
      rw [eq,ok,Fin.sum_univ_succ]
      simp [mul_sum,pow_succ,mul_left_comm,mul_comm]
    rintro ⟨p,eq⟩
    let g (x : F) := ∑ j : Fin d, p j.succ * x^j.val
    refine ⟨p 0,g,(ih _).mpr ⟨fun j => p j.succ,fun _ => rfl⟩,fun x => ?_⟩
    rw [eq,Fin.sum_univ_succ]
    simp [g,mul_sum,pow_succ,mul_left_comm,mul_comm]

theorem zero_low (d : ℕ) : Low d (fun _ : F => 0) :=
  (coefficients ..).mpr ⟨fun _ => 0,by simp⟩

theorem constant_low (pos : 0 < d) (c : F) : Low d (fun _ : F => c) := by
  cases d
  · omega
  exact ⟨c,_,zero_low _,by simp⟩

theorem Low.inc (h : Low d f) : Low (d+1) f := by
  induction d generalizing f with
  | zero => exact ⟨0,f,h,fun x => by rw [h x]; simp⟩
  | succ d ih =>
    obtain ⟨c,g,k,eq⟩ := h
    exact ⟨c,g,ih k,eq⟩

theorem Low.mono (h : Low d f) (le : d ≤ e) : Low e f := by
  induction le with
  | refl => exact h
  | step _ ih => exact ih.inc

theorem Low.add (a : Low d f) (b : Low d g) : Low d (fun x => f x + g x) := by
  obtain ⟨p,u⟩ := (coefficients ..).mp a
  obtain ⟨q,v⟩ := (coefficients ..).mp b
  exact (coefficients ..).mpr ⟨fun j => p j + q j,fun x => by simp [u,v,add_mul,sum_add_distrib]⟩

theorem Low.scale (a : F) (h : Low d f) : Low d (fun x => a * f x) := by
  obtain ⟨p,u⟩ := (coefficients ..).mp h
  exact (coefficients ..).mpr ⟨fun j => a * p j,fun x => by simp [u,mul_sum,mul_assoc]⟩

theorem Low.shift (h : Low d f) (c : F) : Low (d+1) (fun x => c + x * f x) :=
  ⟨c,_,h,fun _ => rfl⟩

def pair (a x : F) := x * (x-a)

theorem Low.byPair (h : Low d f) (c a : F) :
    Low (d+2) (fun x => c + pair a x * f x) := by
  have r := h.shift 0
  have t := (r.add (h.inc.scale (-a))).shift c
  exact (show (fun x => c + x*(0+x*f x + -a*f x)) =
    (fun x => c + pair a x*f x) by funext; unfold pair; ring) ▸ t


theorem Low.chain (h : Low d f) (a : F) :
    Low (2*d-1) (fun x => f (pair a x)) := by
  induction d generalizing f with
  | zero => exact fun x => h (pair a x)
  | succ d ih =>
    obtain ⟨c,g,k,eq⟩ := h
    simp_rw [eq]
    by_cases z : d = 0
    · subst d
      have r : ∀ x, g x = 0 := k
      simp only [r,mul_zero,add_zero]
      exact constant_low (by decide) _
    exact ((ih k).byPair c a).mono (by omega)

theorem split_low (a : F) (d : ℕ) (f : F → F) :
    Low d f ↔ ∃ u v : F → F, Low ((d+1)/2) u ∧ Low (d/2) v ∧
      ∀ x, f x = u (pair a x) + x * v (pair a x) := by
  constructor
  · intro low
    induction d generalizing f with
    | zero =>
      exact ⟨_,_,zero_low _,zero_low _,fun x => by rw [low x]; simp⟩
    | succ d ih =>
      obtain ⟨c,g,k,eq⟩ := low
      obtain ⟨u,v,l,r,rep⟩ := ih g k
      have U := (r.shift c).mono (show d/2 + 1 ≤ (d+1+1)/2 by omega)
      have V := l.add ((r.mono (show d/2 ≤ (d+1)/2 by omega)).scale a)
      refine ⟨_,_,U,V,fun x => ?_⟩
      rw [eq,rep]
      unfold pair
      ring
  rintro ⟨u,v,l,r,eq⟩
  by_cases z : d = 0
  · subst d
    have h₁ : ∀ x, u x = 0 := l
    have h₂ : ∀ x, v x = 0 := r
    exact fun x => by simp [eq,h₁,h₂]
  have U := (l.chain a).mono (show 2*((d+1)/2)-1 ≤ d by omega)
  have V := ((r.chain a).shift 0).mono (show 2*(d/2)-1+1 ≤ d by omega)
  simp only [zero_add] at V
  rw [funext eq]
  exact U.add V

end Knowing.Packing.Split
