import Knowing.CommonStep
import Knowing.SignedWindows
import Knowing.LocalSample

/-! # Finding two difference cubes of the prescribed relative slope -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

theorem acceptsCube.mono {l : List ℕ} {z : ℤ} {g f : ℤ → Prop}
    (h : acceptsCube l g z) (imp : ∀ x, g x → f x) : acceptsCube l f z := by
  induction l generalizing z with
  | nil => exact imp z h
  | cons t l ih => exact ⟨ih h.1,ih h.2⟩

variable {X : Type} [Fintype X] {R T H F L J k : ℕ}

/-- With F a common lower bound for all steps, each recursive
clause uses just a threshold for the number of surviving positions. -/
def cubeRoom (n R T H F L : ℕ) : ℕ → ℕ → Prop
  | 0, J => collision_room n (R*T) H T F L J
  | k+1, J => ∃ V, step_room n R T F V J ∧ cubeRoom n R T H F L k V

theorem find_cubes {rows : X → Finset ℕ} {U : ℕ} (offset : X → ℤ) (good : ℤ → Prop)
    (pos : 0 < R) (pt : 0 < T) (wide : R ≤ H) (div : T = U*F)
    (small : ∀ x, rows x ⊆ range (R*T)) (dense : J ≤ hitsIn rows)
    (room : cubeRoom (Fintype.card X) R T H F L k J) (l₀ : List ℕ)
    (ok : ∀ x, ∀ z ∈ rows x, acceptsCube l₀ good (z + offset x))
    (prev : ∀ h ∈ l₀, F ≤ h ∧ h < T) :
    ∃ (l : List ℕ) (t c d : ℕ) (S : Finset X),
      l.length = k + l₀.length ∧ (∀ h ∈ t::l, F ≤ h ∧ h < T) ∧ L < S.card ∧
      ∀ x ∈ S, acceptsCube (t::l) good (c + offset x) ∧
        acceptsCube (H*t::l) good (d + offset x) := by
  induction k generalizing rows J l₀ with
  | zero =>
    have enough : collision_room (Fintype.card X) (R*T) H T F L (hitsIn rows) :=
      lt_of_lt_of_le (show collision_room _ _ _ _ _ _ _ from room) (Nat.pow_le_pow_left dense 4)
    obtain ⟨t,c,d,ht,hF,_,count⟩ := common_slope small (pos.trans_le wide)
      (Nat.mul_le_mul_right _ wide) div enough
    refine ⟨l₀,t,c,d,commonInputs rows H (t,c,d),by simp,?_,count,?_⟩
    · intro h hh
      rcases List.mem_cons.mp hh with rfl|e
      · exact ⟨hF,ht⟩
      · exact prev _ e
    · intro x hx
      obtain ⟨hc,hd,hct,hdt⟩ := (mem_filter.mp hx).2
      refine ⟨⟨?_,ok x _ hc⟩,⟨?_,ok x _ hd⟩⟩
      · simpa only [Nat.cast_add,add_right_comm (c:ℤ)] using ok x _ hct
      · simpa only [Nat.cast_add,add_right_comm (d:ℤ)] using ok x _ hdt
  | succ k ih =>
    obtain ⟨V,next,more⟩ := room
    have enough : step_room (Fintype.card X) R T F V (hitsIn rows) :=
      lt_of_lt_of_le next (Nat.pow_le_pow_left dense 2)
    obtain ⟨h,ht,hf,count⟩ := common_step small pt enough
    have extra : ∀ x, ∀ z ∈ shiftedBase (rows x) h,
        acceptsCube (h::l₀) good (z + offset x) := by
      intro x z hz
      obtain ⟨u,v⟩ := mem_filter.mp hz
      exact ⟨by simpa only [Nat.cast_add,add_right_comm (z:ℤ)] using ok x _ v,ok x _ u⟩
    have extended : ∀ a ∈ h::l₀, F ≤ a ∧ a < T := by
      intro a ha
      rcases List.mem_cons.mp ha with rfl|hh
      · exact ⟨hf,ht⟩
      · exact prev _ hh
    obtain ⟨l,t,c,d,S,len,v⟩ := ih (fun x => (filter_subset _ _).trans (small x))
      count.le more _ extra extended
    exact ⟨l,t,c,d,S,by rw [len,List.length_cons]; omega,v⟩

def trialRows (R T : ℕ) (good : ℤ → Prop) (r : Fin (R*R)) :=
  (range (R*T)).filter fun (z : ℕ) => good (z + (↑(T*r.val):ℤ))

/-- Average over intercepts directly, with row and offset fixed.
Repeated arguments do not have to be independent. -/
theorem best_line {I : Type} [Fintype I] [Nonempty I] {N J : ℕ} (T R : ℕ)
    (g : I → ℤ → Prop)
    (many : ∀ r : Fin (R*R), ∀ z ∈ range (R*T),
      N ≤ (univ.filter (fun i => g i (z + (↑(T*r.val):ℤ)))).card)
    (need : Fintype.card I * J ≤ R*R*(R*T*N)) :
    ∃ i, J ≤ hitsIn (trialRows R T (g i)) := by
  apply one_setting (fun _ => J) (fun i => hitsIn (trialRows R T (g i)))
  rw [sum_const,card_univ,smul_eq_mul]
  refine need.trans ?_
  have full := sum_le_sum (s:=univ) fun r _ => sum_le_sum (many r)
  simp only [sum_const,card_univ,Fintype.card_fin,card_range,smul_eq_mul,card_filter] at full
  simp only [hitsIn,trialRows,card_filter]
  rw [sum_comm]
  refine full.trans (le_of_eq (sum_congr rfl fun r _ => ?_))
  rw [sum_comm]

end Knowing.Routing
