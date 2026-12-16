import Knowing.CyclicSelection

/-! # A common shift on any number of interleaved words -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {n h q m : ℕ} [NeZero n] [NeZero h] [NeZero q] [NeZero m]

abbrev Slot (q m : ℕ) := Fin q × Fin m

def layer (m : ℕ) (t : Fin q) : Equiv.Perm (Slot q m) :=
  Equiv.prodCongr (rot t) (Equiv.refl (Fin m))

omit [NeZero m] in
theorem distinct_layer : Distinct (fun (t : Fin q) (i : Slot q m) => layer m t i) := by
  intro i t u e
  exact add_left_cancel (show i.1+t = i.1+u from congrArg Prod.fst e)

def slot (h q m : ℕ) [NeZero q] [NeZero m] (j : ℕ) : Slot q m :=
  (residue q (j / h), residue m (j % h))

def tile (n h : ℕ) (v : Slot q m → Bool) (j : Fin n) := v (slot h q m j.val)

theorem forward (t : Fin q) (j : ℕ) :
    layer m t (slot h q m j) = slot h q m (j + h*t.val) := by
  apply Prod.ext
  · apply Fin.ext
    change ((j / h) % q + t.val) % q = ((j + h*t.val) / h) % q
    rw [Nat.add_mul_div_left _ _ (NeZero.pos h)]
    exact Nat.mod_add_mod _ _ _
  · change residue m (j % h) = residue m ((j + h*t.val) % h)
    rw [Nat.add_mul_mod_self_left]

def amount (fits : h*q ≤ n) (t : Fin q) : Fin n :=
  ⟨h*t.val,lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_left t.isLt (NeZero.pos h)) fits⟩

/-- Two fixed sources, selected after the shift is pinned. -/
def select_slot (h : ℕ) (s : Fin n) (v : Slot q m → Bool) (j : Fin n) :=
  if j.val < s.val then v (slot h q m (j.val+n)) else v (slot h q m j.val)

theorem two_choices (fits : h*q ≤ n) (t : Fin q) (v : Slot q m → Bool) :
    move (rot (amount fits t)) (tile n h (move (layer m t).symm v)) =
      select_slot h (amount fits t) v := by
  funext j
  obtain ⟨i,rfl⟩ := (rot (amount fits t)).surjective j
  unfold move
  rw [Equiv.symm_apply_apply,Equiv.symm_symm,tile,forward]
  change v (slot h q m (i.val + (amount fits t).val)) =
    select_slot h (amount fits t) v (i + amount fits t)
  unfold select_slot
  rw [Fin.val_add_eq_ite]
  split_ifs with h₁ h₂ h₃
  · rw [Nat.sub_add_cancel h₁]
  · omega
  · omega
  · rfl


omit [NeZero h] [NeZero m] in
private theorem in_row (z : Fin (h/m)) (i : Fin m) : i.val + m*z.val < h := by
  have le := Nat.mul_le_mul_left m z.isLt
  rw [Nat.mul_succ] at le
  have := Nat.mul_div_le h m
  omega

private def location (fits : h*q ≤ n) (p : Fin (h/m) × Slot q m) : Fin n :=
  ⟨(p.2.2.val + m*p.1.val) + h*p.2.1.val, by
    have step := Nat.mul_le_mul_left h p.2.1.isLt
    rw [Nat.mul_succ] at step
    have := in_row p.1 p.2.2
    omega⟩

omit [NeZero n] in
private theorem unpack (fits : h*q ≤ n) (p : Fin (h/m) × Slot q m) :
    slot h q m (location fits p).val = p.2 ∧
    (location fits p).val % h / m = p.1.val := by
  have sm := in_row p.1 p.2.2
  simp [location,slot,residue,Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt sm,
    Nat.add_mul_div_left _ _ (NeZero.pos h),Nat.add_mul_div_left _ _ (NeZero.pos m),
    Nat.div_eq_of_lt sm,Nat.mod_eq_of_lt p.2.1.isLt,Nat.mod_eq_of_lt p.2.2.isLt,
    Nat.div_eq_of_lt p.2.2.isLt]

omit [NeZero n] in
theorem tile_distance (fits : h*q ≤ n) (x y : Slot q m → Bool) :
    h/m * mismatch x y ≤ mismatch (tile n h x) (tile n h y) := by
  let pairs := (univ : Finset (Fin (h/m))) ×ˢ (univ.filter fun i => x i ≠ y i)
  have size : pairs.card = h/m * mismatch x y := by simp [pairs,mismatch]
  rw [← size]
  apply card_le_card_of_injOn (location fits)
  · intro p hp
    have diff := (mem_filter.mp (mem_product.mp hp).2).2
    exact mem_filter.mpr ⟨mem_univ _, by simpa only [tile,(unpack fits p).1] using diff⟩
  · intro p _ a _ e
    apply Prod.ext
    · exact Fin.ext (by rw [← (unpack fits p).2,e,(unpack fits a).2])
    · rw [← (unpack fits p).1,e,(unpack fits a).1]

/-- The batch has n bits in total. A displacement by h*t in the full
table acts by t layers in the code. Different addresses can repeat. -/
theorem batch_bound {k u : ℕ} {J X : Type} [Fintype J] [DecidableEq J] [Nonempty J]
    [Fintype X] [Nonempty X] {R L : ℕ} {D W : ℝ}
    {S : Finset (Fin q)} {b : Fin n} {V : S → Test (Fin n)}
    {C : Finset (Slot q m → Bool)}
    {x y : S → X → Fin n → Bool}
    (fits : h*q ≤ n)
    (inj : ∀ t, Function.Injective (x t)) (ok : ∀ t z, V t (x t z) (y t z))
    (sound : ∀ t, Sound (V t) (rot (amount fits t.val+b)) k)
    (half : 2*(k+u) < n) (room : 4*n^2 ≤ Fintype.card J * u^2)
    (strong : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → k+u < h/m * mismatch x y)
    (stable : ∀ t : Fin q, Preserves C (layer m t))
    (enough : 2 * (2^n)^Fintype.card J * L ≤ C.card * Fintype.card X^Fintype.card J)
    (hl : 0 < L) (hp : 0 < D)
    (supply : Budget V (fun t => rot (amount fits t.val+b))
      (fun t => layer m t.val) rot J u C (tile n h) D W R) :
    S.card * (D * Real.log L - W) ≤ 2 * D * (q*m : ℕ) * R * Real.log 2 := by
  have di : Distinct (fun (t : S) i => layer m t.val i) :=
    fun i _ _ he => Subtype.ext (distinct_layer i he)
  have hN : 2*(k+u) < Fintype.card (Fin n) := by rw [Fintype.card_fin]; exact half
  have hroom : 4*(Fintype.card (Fin n))^2 ≤ Fintype.card J * u^2 := by
    rw [Fintype.card_fin]; exact room
  have sep : Separates C (tile n h) (k+u) := by
    intro v hv z hz bd
    by_contra e
    exact (strong v hv z hz e).not_ge ((tile_distance fits v z).trans bd)
  have eq := shift_bound (N:=Fin n) (T:=S) (I:=Slot q m) (G:=Fin n) (X:=X)
      (σ:=fun t : S => rot (amount fits t.val+b)) (J:=J)
      (τ:=rot) (ρ:=fun t : S => layer m t.val) (V:=V) (x:=x) (y:=y) (u:=u)
      (C:=C) (E:=tile n h) (R:=R) (W:=W) (L:=L) (k:=k) (D:=D)
      fair_rot (fun _ w => rot_compat _ w) di inj ok sound
      hN hroom sep (fun t => stable t.val) (by rwa [Fintype.card_fin]) hl hp supply
  simpa only [Fintype.card_coe,Slot,Fintype.card_prod,Fintype.card_fin] using eq

end Knowing.Routing
