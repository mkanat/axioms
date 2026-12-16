import Knowing.FieldMix

/-! # A linear number of small roles at each evaluation level -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Fintype
variable {F J L : Type} [Field F] [Algebra Bit F] {v d h : ℕ} {S : Finset F}
  (code : F ≃ₗ[Bit] Color v)

def evaluates (S : Finset F) (d : ℕ) (y : S → F) :=
  ∃ f : F → F, Low d f ∧ ∀ i, y i = f i.val

def Valid (S : Finset F) (d : ℕ) (a : Net (Port S v) J) :=
  ∀ y, a.accept (encode code y) ↔ evaluates S d y

def leaf (S : Finset F) (v d : ℕ) : Net (Port S v) Unit where
  between := fun _ _ _ _ => True
  output := fun _ _ _ x => d = 0 → x = 0

theorem leaf_valid (one : S.card = 1) (d : ℕ) : Valid code S d (leaf S v d) := by
  intro y
  constructor
  · rintro ⟨z,_,out⟩
    by_cases dz : d = 0
    · refine ⟨_,zero_low _,fun i => code.injective ?_⟩
      rw [map_zero]
      funext j
      exact out () (i,j) dz
    obtain ⟨u,hu⟩ := Finset.card_pos.mp (by omega : 0 < S.card)
    let t : S := ⟨u,hu⟩
    have eq (i : S) : i = t :=
      Subtype.ext (Finset.card_le_one.mp one.le _ i.property _ t.property)
    exact ⟨_,constant_low (by omega) (y t),fun i => congrArg y (eq i)⟩
  rintro ⟨f,h,eq⟩
  refine ⟨fun _ => (0,0),fun _ _ _ => trivial,?_⟩
  rintro _ ⟨i,j⟩ dz
  subst d
  have zero : ∀ x, f x = 0 := h
  simp [encode,eq,zero]

theorem level_valid (pos : 0 < v) {a : F}
    {u : Net (Port (S.image (pair a)) v) J} {w : Net (Port (S.image (pair a)) v) L}
    (f : Valid code (S.image (pair a)) ((d+1)/2) u)
    (g : Valid code (S.image (pair a)) (d/2) w) :
    Valid code S d (joinNet code (fun i : S => i.val) (halve S a) u w) := by
  intro y
  rw [join_iff _ _ _ pos]
  constructor
  · rintro ⟨r,s,hr,hs,e⟩
    obtain ⟨A,ha,ea⟩ := (f r).mp hr
    obtain ⟨B,hb,eb⟩ := (g s).mp hs
    refine ⟨_,(split_low a d _).mpr ⟨A,B,ha,hb,fun _ => rfl⟩,fun i => ?_⟩
    rw [e,ea,eb]
    rfl
  rintro ⟨p,h,hp⟩
  obtain ⟨A,B,ha,hb,e⟩ := (split_low a d p).mp h
  exact ⟨fun i => A i.val,fun i => B i.val,
    (f _).mpr ⟨A,ha,fun _ => rfl⟩,(g _).mpr ⟨B,hb,fun _ => rfl⟩,fun i => (hp i).trans (e _)⟩


def roles (v h : ℕ) := 2^h * (1 + h*(v^2+v))

omit [Field F] [Algebra Bit F] in
theorem joint_card {T : Type} [Fintype J] [Fintype L] [Fintype T]
    (left : card J ≤ roles v h) (right : card L ≤ roles v h)
    (source : S.card = 2^(h+1)) (target : card T = 2^h) :
    card (Joint S T J L v) ≤ roles v (h+1) := by
  simp only [Joint,Port,card_sum,card_prod,Fintype.card_fin,card_coe,source,target]
  unfold roles at *
  rw [pow_succ]
  linarith only [left,right]

theorem exists_net [CharP F 2] (pos : 0 < v) (p : Plane S) (size : S.card = 2^h) (d : ℕ) :
    ∃ J : Type, ∃ inst : Fintype J, ∃ a : Net (Port S v) J,
      Valid code S d a ∧ @card J inst ≤ roles v h := by
  induction h generalizing S d with
  | zero =>
    exact ⟨Unit,inferInstance,leaf S v d,leaf_valid code (by simpa using size) _,by simp [roles]⟩
  | succ h ih =>
    have large : 1 < S.card := by
      rw [size,pow_succ]
      have : 0 < 2^h := by positivity
      omega
    obtain ⟨a,ha,nz⟩ := direction large
    let T := S.image (pair a)
    have small : T.card = 2^h := by
      have u := half_plane p ha nz
      rw [size,pow_succ] at u
      unfold T
      omega
    obtain ⟨J,ij,A,va,ca⟩ := ih (next_plane a p) small ((d+1)/2)
    obtain ⟨L,il,B,vb,cb⟩ := ih (next_plane a p) small (d/2)
    refine ⟨Joint S T J L v,inferInstance,_,level_valid code pos va vb,?_⟩
    exact joint_card ca cb size (by rwa [card_coe])

def checks (v : ℕ) := roles v v

theorem whole [CharP F 2] [Fintype F] (pos : 0 < v) (size : card F = 2^v) (d : ℕ) :
    ∃ J : Type, ∃ inst : Fintype J, ∃ a : Net (Port F v) J,
      (∀ y : F → F, a.accept (encode code y) ↔ Low d y) ∧ @card J inst ≤ checks v := by
  let S : Finset F := univ
  have plane : Plane S := ⟨mem_univ _,fun _ _ _ _ => mem_univ _⟩
  obtain ⟨J,ij,a,ok,cap⟩ := exists_net code pos plane (by simpa [S] using size : S.card = 2^v) d
  let b : Net (Port F v) J :=
    ⟨a.between,fun j z i t => a.output j z (⟨i.1,mem_univ _⟩,i.2) t⟩
  refine ⟨J,ij,b,fun y => ?_,cap⟩
  let g : S → F := fun i => y i.val
  have both : b.accept (encode code y) ↔ a.accept (encode code g) := by
    constructor
    · rintro ⟨z,h,o⟩
      exact ⟨z,h,fun j i => o j (i.1.val,i.2)⟩
    rintro ⟨z,h,o⟩
    exact ⟨z,h,fun j i => o j (⟨i.1,mem_univ _⟩,i.2)⟩
  rw [both,ok]
  refine ⟨?_,fun h => ⟨y,h,fun _ => rfl⟩⟩
  rintro ⟨f,h,eq⟩
  rwa [show y = f from funext fun x => eq ⟨x,mem_univ _⟩]

end Knowing.Packing.Split
