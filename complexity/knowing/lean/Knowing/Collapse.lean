import Knowing.Canonical

/-!
# One iteration of deterministic restriction

Test all proposed full solutions first. With no such solution in
hand, one menu of affine maps preserves satisfiability. A fall back
to ordinary enumeration costs at most the number of printed groups.
-/

noncomputable section
namespace Knowing.Shrink
open Hash Finset
open scoped Classical

variable {k : ℕ} (S : Prefixes k) (f : Lists k) (r d : ℕ)

/-- The only direct test of acceptance on proposed assignments. -/
def trials := (proposals (k:=k) f (2^(r+1)) univ).biUnion id

theorem small (ok : Correct S f) (h : S.card < 2^(r+1)) : S ⊆ trials f r := by
  have u := ok univ
  rw [all] at u
  have m : S ∈ proposals f (2^(r+1)) univ :=
    mem_biUnion.mpr ⟨S.card,mem_range.mpr (by omega),u⟩
  exact fun _ ha => mem_biUnion.mpr ⟨_,m,ha⟩

def Fits := ∀ t ∈ levels k, (groups f (r+1) t).card < 2^d

theorem overflow (h : ¬Fits f r d) (le : k ≤ d) :
    ∃ t ∈ levels k, Fintype.card (Bits k) ≤ (groups f (r+1) t).card := by
  unfold Fits at h
  push Not at h
  obtain ⟨t,ht,n⟩ := h
  rw [strings]
  exact ⟨t,ht,(Nat.pow_le_pow_right (by decide) le).trans n⟩

def maps := (levels k).biUnion (fun t => cover t d (groups f (r+1) t) (well f _ _))

theorem count : (maps f r d).card ≤ k*d := by
  refine le_trans card_biUnion_le ?_
  have h := sum_le_sum (s:=levels k) (fun t _ => budget t d _ (well f (r+1) t))
  rw [sum_const,Nat.nsmul_eq_mul] at h
  exact h.trans (Nat.mul_le_mul_right d (num_levels k))

theorem hits (ok : Correct S f) (h : Fits f r d)
    (many : 2^(r+1) ≤ S.card) :
    ∃ b ∈ maps f r d, ∃ a ∈ S, value b.matrix a = b.target := by
  obtain ⟨t,ht,s,hs,sub⟩ := genuine S f ok r many
  obtain ⟨b,hb,p,hp,hp'⟩ := covered _ _ _ (well _ _ _) (h t ht) hs
  obtain ⟨a,ha,e⟩ := mem_image.mp (sub hp)
  exact ⟨b,mem_biUnion.mpr ⟨t,ht,hb⟩,a,ha,hp' a e⟩

def menu (f : Lists (k+1)) (r d : ℕ) (room : (k+1)*d ≤ 2^r)
    (ne : (maps f r d).Nonempty) : Menu k r :=
  ⟨maps f r d,ne,(count _ _ _).trans room⟩

/-- Circuits may have different encodings of the same function.
The list procedure is allowed to distinguish the encodings. -/
structure System (X : ℕ → Type) (r : ℕ) where
  eval : {k : ℕ} → X k → Bits k → Bool
  compose : {k : ℕ} → X (k+1) → Menu k r → X k
  apply : ∀ {k} (F : X (k+1)) (b : Menu k r) (x : Bits k),
    eval (compose F b) x = eval F (b.generate x)
  list : {k : ℕ} → X k → Lists k

namespace System

variable {X : ℕ → Type} {r : ℕ} (M : System X r)

def accepted (F : X k) := univ.filter (fun a => M.eval F a)

theorem mem (F : X k) (a : Bits k) : a ∈ M.accepted F ↔ M.eval F a = true := by
  simp [accepted]

def Sound := ∀ {k} (F : X k), Correct (M.accepted F) (M.list F)

theorem transfer (F : X (k+1)) (b : Menu k r) (a : Bits k) :
    a ∈ M.accepted (M.compose F b) ↔ b.generate a ∈ M.accepted F := by
  rw [mem,mem,M.apply]

def checked (F : X k) := (trials (M.list F) r).filter (fun x => M.eval F x)

theorem retained (ok : M.Sound) (F : X (k+1)) (direct : ¬(M.checked F).Nonempty)
    (feasible : (M.accepted F).Nonempty) (h : Fits (M.list F) r d)
    (room : (k+1)*d ≤ 2^r) :
    ∃ ne, (M.accepted (M.compose F (menu (M.list F) r d room ne))).Nonempty := by
  have many : 2^(r+1) ≤ (M.accepted F).card := by
    by_contra! few
    obtain ⟨a,ha⟩ := feasible
    exact direct ⟨a,mem_filter.mpr ⟨small _ _ _ (ok F) few ha,(M.mem F a).mp ha⟩⟩
  obtain ⟨b,hb,a,ha,e⟩ := hits _ _ _ _ (ok F) h many
  let ne : (maps (M.list F) r d).Nonempty := ⟨b,hb⟩
  let m := menu (M.list F) r d room ne
  obtain ⟨x,hx⟩ := (m.image a).mpr ⟨b,hb,e⟩
  exact ⟨ne,x,(M.transfer F m _).mpr (hx.symm ▸ ha)⟩

end System
end Knowing.Shrink
