import Knowing.MarkedRows

/-! # A row erasure argument for realizing every requested pattern -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

variable {J B H : Type} {F : (J → Bool) → J × B → Prop}

def Marked (F : (J → Bool) → J × B → Prop) :=
  ∀ u p, F u p → u p.1 = true

def Realizes (F : (J → Bool) → J × B → Prop) (P : H → Bool)
    (t : Masks H J) (p : J × B) :=
  ∀ i, if P i then F (t i) p else t i p.1 = false

def Complete (F : (J → Bool) → J × B → Prop) (t : Masks H J) :=
  ∀ P : H → Bool, ∃ p, Realizes F P t p

variable [DecidableEq J]

def eraseRow (P : H → Bool) (t : Masks H J) (j : J) : Masks H J :=
  fun i => if P i then t i else Function.update (t i) j false

private theorem hit (P : H → Bool) {t : Masks H J} {p : J × B}
    (ok : Across F (t,p)) : Realizes F P (eraseRow P t p.1) p := by
  intro i
  cases e : P i <;> simp [eraseRow,e,ok i]

private theorem unique {P : H → Bool} {t : Masks H J} {j : J} {p : J × B}
    (miss : ¬∃ p, Realizes F P t p) (ok : Realizes F P (eraseRow P t j) p) :
    p.1 = j := by
  by_contra ne
  apply miss
  refine ⟨p, fun i => ?_⟩
  have a := ok i
  cases e : P i <;> simpa [eraseRow,e,ne] using a

private theorem restore {P : H → Bool} {t u : Masks H J} {p : J × B}
    (mark : Marked F) (a : Across F (t,p)) (b : Across F (u,p))
    (e : eraseRow P t p.1 = eraseRow P u p.1) : t = u := by
  funext i j
  by_cases eq : j = p.1
  · rw [eq]
    exact (mark (t i) p (a i)).trans (mark (u i) p (b i)).symm
  have v := congrFun (congrFun e i) j
  cases h : P i <;> simpa [eraseRow,h,eq] using v

variable [Fintype J] [Fintype B] [Fintype H] [DecidableEq H]

/-- On a matrix missing P, changing one all-marked row into P
makes it the unique possible row realizing P. This recovers its
index. Every original entry in the changed row was a one. -/
theorem missed (mark : Marked F) (P : H → Bool) :
    count (fun t : Masks H J × (J × B) => Across F t ∧ ¬∃ p, Realizes F P t.1 p)
      ≤ Fintype.card (Masks H J) * Fintype.card B := by
  let f := fun t : Masks H J × (J × B) => (eraseRow P t.1 t.2.1,t.2.2)
  rw [count_card,← Fintype.card_prod]
  refine le_trans (le_of_eq (card_image_of_injOn (f:=f) ?_).symm) (card_le_univ _)
  rintro ⟨t,p⟩ ht ⟨u,q⟩ hu eq
  obtain ⟨a,miss⟩ := (mem_filter.mp ht).2
  obtain ⟨b,_⟩ := (mem_filter.mp hu).2
  have e : eraseRow P t p.1 = eraseRow P u q.1 := congrArg Prod.fst eq
  have same : q.1 = p.1 := unique miss (by rw [e]; exact hit P b)
  have qp : q = p := Prod.ext same (congrArg (fun z : Masks H J × B => z.2) eq.symm)
  subst q
  exact Prod.ext (restore mark a b e) rfl


theorem count_cases {I : Type} [Fintype I] {P Q R : I → Prop}
    (h : ∀ i, P i → Q i ∨ R i) : count P ≤ count Q + count R := by
  rw [count_card,count_card,count_card]
  refine le_trans (card_le_card ?_) (card_union_le ..)
  intro i hi
  simp only [mem_union,mem_filter,mem_univ,true_and]
  exact h i (mem_filter.mp hi).2

private theorem cancel {L T m b p g : ℕ} (nz : 0 < m*b) (cap : 2*L*p ≤ m)
    (est : T*(m*b) ≤ L*(g*(m*b)+p*(T*b))) : T ≤ 2*L*g := by
  have u : 2*L*(p*(T*b)) ≤ T*(m*b) :=
    (le_of_eq (by ring : 2*L*(p*(T*b)) = (2*L*p)*(T*b))).trans
      ((Nat.mul_le_mul_right _ cap).trans_eq (by ring))
  apply Nat.le_of_mul_le_mul_right _ nz
  rw [mul_assoc (2*L)]
  rw [mul_add] at est
  rw [mul_assoc 2] at u ⊢
  omega

theorem many_complete [Nonempty J] [Nonempty B] (mark : Marked F) (dense : Dense F)
    (room : 2 * lossFactor (Fintype.card H) * 2^(Fintype.card H) ≤ Fintype.card J) :
    Fintype.card (Masks H J) ≤ 2 * lossFactor (Fintype.card H) *
      count (fun t : Masks H J => Complete F t) := by
  let T := Masks H J
  let bad := fun (t : T × (J × B)) (P : H → Bool) =>
    Across F t ∧ ¬∃ p, Realizes F P t.1 p
  have a : count (fun t => ∃ P, bad t P) ≤
      2^Fintype.card H * (Fintype.card T * Fintype.card B) := by
    refine (count_union bad).trans ?_
    have le := sum_le_sum (s:=univ) fun (P : H → Bool) _ => missed mark P
    rwa [sum_const,card_univ,smul_eq_mul,Fintype.card_fun,Fintype.card_bool] at le
  have split : count (Across (H:=H) F) ≤
      count (fun t : T × (J × B) => Complete F t.1) + count (fun t => ∃ P, bad t P) := by
    refine count_cases fun t ht => or_iff_not_imp_left.mpr fun no => ?_
    unfold Complete at no
    obtain ⟨P,hP⟩ := not_forall.mp no
    exact ⟨P,ht,hP⟩
  have ok : count (fun t : T × (J × B) => Complete F t.1) =
      count (fun t : T => Complete F t) * (Fintype.card J * Fintype.card B) := by
    rw [count_prod,← Fintype.card_prod]
    unfold count
    rw [sum_mul]
    refine sum_congr rfl fun i _ => ?_
    by_cases p : Complete F i <;> simp [p]
  rw [ok] at split
  have v := common (H:=H) F dense
  rw [Fintype.card_prod,Fintype.card_prod] at v
  exact cancel (Nat.mul_pos Fintype.card_pos Fintype.card_pos) room
    (v.trans (Nat.mul_le_mul_left _ (split.trans (Nat.add_le_add le_rfl a))))

end Knowing.Advice
