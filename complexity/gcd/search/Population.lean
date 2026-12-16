import Affine

/-! A kernel-checked count of coprime numerators, using blocks of
constant floor quotient. The proof generator only assembles applications
of the arithmetic lemmas below. -/

namespace GCDPopulation
open Finset

def total (n : ℕ) := ∑ d ∈ Ico 1 (n+1), d.totient
def tri (n : ℕ) := (n+1)*n/2

theorem convolution (n : ℕ) :
    ∑ i ∈ Ico 1 (n+1), total (n/i) = tri n := by
  let L := (Ico 1 (n+1)).sigma fun i => Ico 1 (n/i+1)
  let R := (Ico 1 (n+1)).sigma fun i => i.divisors
  let f : (Σ _ : ℕ, ℕ) → ℕ := fun a => a.2.totient
  have same : ∑ a ∈ L, f a = ∑ a ∈ R, f a := by
    apply sum_bij (fun a _ => ⟨a.2*a.1,a.2⟩)
    · rintro ⟨i,j⟩ h
      simp only [L,mem_sigma,mem_Ico,Nat.lt_succ_iff] at h
      have le := (Nat.le_div_iff_mul_le h.1.1).mp h.2.2
      have p : 0 < j*i := Nat.mul_pos h.2.1 h.1.1
      exact mem_sigma.mpr ⟨mem_Ico.mpr ⟨p,Nat.lt_succ_of_le le⟩,
        Nat.mem_divisors.mpr ⟨dvd_mul_right _ _,p.ne'⟩⟩
    · rintro ⟨i,j⟩ h ⟨k,l⟩ _ eq
      simp only [L,mem_sigma,mem_Ico,Nat.lt_succ_iff] at h
      have a : j*i=l*k := congrArg Sigma.fst eq
      have b : j=l := congrArg (fun x : Σ _ : ℕ, ℕ => x.2) eq
      subst l
      rw [Nat.eq_of_mul_eq_mul_left h.2.1 a]
    · rintro ⟨i,j⟩ h
      simp only [R,mem_sigma,mem_Ico,Nat.lt_succ_iff,Nat.mem_divisors] at h
      obtain ⟨⟨ip,il⟩,⟨dvd,_⟩⟩ := h
      have jp := Nat.pos_of_dvd_of_pos dvd ip
      have di := Nat.div_pos (Nat.le_of_dvd ip dvd) jp
      have eq := Nat.mul_div_cancel' dvd
      refine ⟨⟨i/j,j⟩,mem_sigma.mpr ⟨mem_Ico.mpr ⟨di,Nat.lt_succ_of_le
        ((Nat.div_le_self i j).trans il)⟩,mem_Ico.mpr ⟨jp,Nat.lt_succ_of_le
        ((Nat.le_div_iff_mul_le di).mpr (eq.trans_le il))⟩⟩,?_⟩
      dsimp;rw [eq]
    · intros; rfl
  unfold L R at same
  rw [sum_sigma,sum_sigma] at same
  change (∑ i ∈ Ico 1 (n+1), total (n/i)) = ∑ i ∈ Ico 1 (n+1), ∑ j ∈ i.divisors, j.totient at same
  rw [same]
  simp only [Nat.sum_totient]
  have id := sum_Ico_consecutive (fun i => i) (show 0≤1 by decide) (Nat.succ_pos n)
  simpa [Nat.Ico_zero_eq_range,sum_range_id,tri] using id

def partialSum (n a : ℕ) := ∑ i ∈ Ico 2 a, total (n/i)

theorem beginSum (n : ℕ) : partialSum n 2 = 0 := by simp [partialSum]

theorem advance (n a b k s w v : ℕ) (old : partialSum n a=s) (value : total k=w)
    (check : decide (2≤a ∧ a≤b ∧ k*b≤n ∧ n<(k+1)*a ∧ v=s+(b+1-a)*w) = true) :
    partialSum n (b+1) = v := by
  obtain ⟨pa,ab,lo,hi,rfl⟩ := of_decide_eq_true check
  unfold partialSum at *
  rw [← sum_Ico_consecutive _ pa (Nat.le_succ_of_le ab),old]
  have h : ∑ i ∈ Ico a (b+1), total (n/i) = ∑ _ ∈ Ico a (b+1), w := by
    apply sum_congr rfl
    intro i mem
    obtain ⟨ai,ib⟩ := mem_Ico.mp mem
    have e := Nat.div_eq_of_lt_le
      ((Nat.mul_le_mul_left k (Nat.le_of_lt_succ ib)).trans lo)
      (hi.trans_le (Nat.mul_le_mul_left _ ai))
    rw [e,value]
  rw [h,sum_const,Nat.card_Ico,smul_eq_mul]

theorem finish (n s v : ℕ) (tail : partialSum n (n+1)=s)
    (check : decide (1≤n ∧ v+s=tri n)=true) : total n = v := by
  obtain ⟨pos,id⟩ := of_decide_eq_true check
  have e := convolution n
  rw [← sum_Ico_consecutive _ (show 1≤2 by decide) (by omega : 2≤n+1)] at e
  unfold partialSum at tail
  rw [tail] at e
  simp at e
  omega

open Lean Elab Tactic

/-- Construct a proof for each distinct quotient in ascending order.
Only the proof expressions are used by the kernel. Each block's arithmetic
is checked by definitional reduction of a Boolean equality. -/
elab "certify_total " n:num : tactic => do
  let target := n.getNat
  let mut seen : Std.HashMap Nat (Nat × Expr) := {}
  let ok := mkApp2 (mkConst ``Eq.refl [.succ .zero]) (mkConst ``Bool) (mkConst ``Bool.true)
  for index in [0:target] do
    let t := target / (target-index)
    if seen.contains t then continue
    let mut a := 2
    let mut s := 0
    let mut pr := mkApp (mkConst ``beginSum) (mkNatLit t)
    for _ in [0:t] do
      if a > t then break
      let k := t/a
      let b := t/k
      let some (w,h) := seen[k]? | throwError "missing quotient {k}"
      let v := s+(b+1-a)*w
      pr := mkAppN (mkConst ``advance) (#[t,a,b,k,s,w,v].map mkNatLit ++ #[pr,h,ok])
      a := b+1
      s := v
    let result := (t+1)*t/2-s
    let proof := mkAppN (mkConst ``finish) (#[t,s,result].map mkNatLit ++ #[pr,ok])
    let ty := mkApp3 (mkConst ``Eq [.succ .zero]) (mkConst ``Nat) (mkApp (mkConst ``total) (mkNatLit t)) (mkNatLit result)
    let ref ← Lean.Meta.mkAuxTheorem ty proof
    seen := seen.insert t (result,ref)
  let some (_,pr) := seen[target]? | throwError "empty range"
  closeMainGoalUsing `certify_total fun _ _ => pure pr

set_option maxHeartbeats 4000000 in
set_option maxRecDepth 5000 in
theorem all16384 : total 16384 = 81599338 := by certify_total 16384

set_option maxHeartbeats 4000000 in
set_option maxRecDepth 5000 in
theorem all12288 : total 12288 = 45899038 := by certify_total 12288

theorem diff {u v a b c : ℕ} (le : u≤v) (lo : total u = a) (hi : total v = b)
    (sub : a+c=b) : ∑ i ∈ Ico (u+1) (v+1), i.totient = c := by
  have h := sum_Ico_consecutive Nat.totient (Nat.succ_pos u) (Nat.succ_le_succ le)
  unfold total at lo hi
  rw [lo,hi,← sub] at h
  exact Nat.add_left_cancel h

theorem tail_size : ∑ i ∈ Ico (12288+1) (16384+1), i.totient = 35700300 :=
  diff (by decide) all12288 all16384 (by decide)

end GCDPopulation
