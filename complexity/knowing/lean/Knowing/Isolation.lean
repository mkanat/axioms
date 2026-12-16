import Knowing.TagSwitch
import Knowing.HybridVotes

/-!
# A filter that succeeds on every forced prefix separates the sources

There is no restriction on how the output depends on the table of
descriptions. Each vote uses a single test for uniqueness on at most
d tag bits, with one slot left open for the unknown input.
-/

noncomputable section
namespace Knowing.Isolation
open Finset Inversions Inversions.Votes
open scoped Classical

variable {d m s : ℕ} {B X W R I J : Type} [Fintype R]
  {L : Layout d m B} {P : X → W → Prop} {F : Output d m B X W R}

def Succeeds (L : Layout d m B) (P : X → W → Prop) (F : Output d m B X W R) :=
  ∀ (yes no : Table m X) (v : Table m W),
    (∀ e w, P (yes e) w ↔ w = v e) → (∀ e w, ¬P (no e) w) →
    ∀ (u : Tag d) (k : ℕ), 1 ≤ k → k ≤ d →
      3 * Fintype.card R < d * (∑ r, bit (isolates L P F (switched L u k m yes no) r))

variable [Fintype I] [Nonempty I] {n y : I → X} {w : I → W}

private theorem high (slots : 0 < m) (ok : Succeeds L P F) (sat : ∀ j b, P (y j) b ↔ b = w j)
    (empty : ∀ j b, ¬P (n j) b) (weak : Weak L F (d*m) y n)
    (u : Tag d) {k : ℕ} (lo : 1 ≤ k) (hi : k ≤ d) :
    2 * Fintype.card R * Fintype.card (Table m I) <
      d * ∑ r, ∑ a, seen L F u k r y n w 0 a := by
  let A := Fintype.card (Table m I)
  let B := Fintype.card R
  let M := fun i => ∑ r, ∑ a, seen L F u k r y n w i a
  have many (a : Table m I) :
      3 * B < d * ∑ r, seen L F u k r y n w m a := by
    have h := ok (y ∘ a) (n ∘ a) (w ∘ a) (fun e => sat (a e)) (fun e => empty (a e))
      u k lo hi
    simp_rw [trial_iff L (P:=P) (yes:=y ∘ a) (no:=n ∘ a) (v:=w ∘ a)
      (fun e => sat (a e)) (fun e => empty (a e))] at h
    exact h
  have all := sum_lt_sum_of_nonempty univ_nonempty (fun a _ => many a)
  rw [sum_const,card_univ,nsmul_eq_mul,Nat.cast_id,← mul_sum,sum_comm] at all
  change A*(3*B) < d * M m at all
  have lift := sum_le_sum (s:=univ) fun r _ => through weak u r w lo hi
  rw [sum_add_distrib,← mul_sum,← mul_sum,sum_const,card_univ,nsmul_eq_mul,Nat.cast_id] at lift
  change d*m*M m ≤ d*m*M 0 + B*(m*A) at lift
  have low : d * M m ≤ d * M 0 + B*A := by
    apply Nat.le_of_mul_le_mul_left _ slots
    rw [mul_add,← mul_assoc,← mul_assoc,mul_left_comm m B,mul_comm m d]
    exact lift
  change 2*B*A < d*M 0
  rw [show A*(3*B) = 2*B*A+B*A by ring] at all
  omega

omit [Nonempty I] in
private theorem low (L : Layout d m B) (F : Output d m B X W R) (y n : I → X) (w : I → W) :
    (∑ j ∈ range d, ∑ u, ∑ r, ∑ a, seen L F u (j+1) r y n w 0 a) ≤
      Fintype.card R * (Fintype.card (Table m I) * (2*Fintype.card (Tag d))) := by
  have each (r : R) (a : Table m I) :
      (∑ j ∈ range d, ∑ u, seen L F u (j+1) r y n w 0 a) ≤ 2*Fintype.card (Tag d) := by
    simpa only [seen,switch_zero,trial,single] using
      prefix_bound (d:=d) (fun t => F (y ∘ a) r t (block L (w ∘ a) t))
  have h := sum_le_sum (s:=univ) fun r _ => sum_le_sum (s:=univ) fun a _ => each r a
  simp only [sum_const,card_univ,nsmul_eq_mul,Nat.cast_id] at h
  conv_lhs =>
    arg 2; ext j; rw [sum_comm]; arg 2; ext r; rw [sum_comm]
  rw [sum_comm]
  simp_rw [show ∀ r,
    (∑ j ∈ range d, ∑ a, ∑ u, seen L F u (j+1) r y n w 0 a) =
      ∑ a, ∑ j ∈ range d, ∑ u, seen L F u (j+1) r y n w 0 a from fun _ => sum_comm]
  exact h

theorem detectable (pos : 0 < d) (slots : 0 < m) (ok : Succeeds L P F) (sat : ∀ j b, P (y j) b ↔ b = w j)
    (empty : ∀ j b, ¬P (n j) b) : ¬Weak L F (d*m) y n := by
  intro weak
  have h := sum_lt_sum_of_nonempty (show (range d).Nonempty from ⟨0,mem_range.mpr pos⟩) fun j hj =>
    sum_lt_sum_of_nonempty univ_nonempty fun u _ =>
      high slots ok sat empty weak u (k:=j+1) (by omega) (mem_range.mp hj)
  simp only [sum_const,card_univ,card_range,nsmul_eq_mul,Nat.cast_id,← mul_sum] at h
  have bad := h.trans_le (Nat.mul_le_mul_left d (low L F y n w))
  apply bad.not_ge
  exact le_of_eq (by ring)

/-- The pairs can range over the Cartesian product of all yes and all
no descriptions. One threshold on the votes then separates the classes. -/
theorem separate [Fintype J] [Nonempty J] (pos : 0 < d) (slots : 0 < m) (ok : Succeeds L P F)
    {x z : J → X} {v : J → W} (sat : ∀ j b, P (x j) b ↔ b = v j)
    (empty : ∀ j b, ¬P (z j) b) (size : Fintype.card J < 2^s) :
    ∃ l : List (Signal X), l.length = steps (d*m) s ∧ (∀ f ∈ l, Probe L F f) ∧
      ∀ j, votes l (x j) < votes l (z j) := by
  refine short_votes ?_ size (Nat.mul_pos pos slots)
  intro I _ _ a
  by_contra! h
  exact detectable (y:=x ∘ a) (n:=z ∘ a) (w:=v ∘ a) pos slots ok (fun e => sat (a e))
    (fun e => empty (a e)) h


/-- One threshold for all descriptions. The bound includes the degenerate
promises with no yes input or no no input. -/
theorem threshold [Fintype X] (pos : 0 < d) (slots : 0 < m) (ok : Succeeds L P F)
    (size : Fintype.card X * Fintype.card X < 2^s) :
    ∃ (l : List (Signal X)) (h : ℕ), l.length ≤ steps (d*m) s ∧ h ≤ l.length+1 ∧
      (∀ f ∈ l, Probe L F f) ∧
      (∀ x, (∃! b, P x b) → votes l x < h) ∧ (∀ x, (∀ b, ¬P x b) → h ≤ votes l x) := by
  by_cases yes : ∃ x, ∃! b, P x b
  case neg => exact ⟨[],0,by simp,by simp,by simp,fun x e => (yes ⟨x,e⟩).elim,
    fun _ _ => Nat.zero_le _⟩
  by_cases no : ∃ x, ∀ b, ¬P x b
  case neg => exact ⟨[],1,by simp,by simp,by simp,by simp,fun x e => (no ⟨x,e⟩).elim⟩
  let Y := {x // ∃! b, P x b}
  let N := {x // ∀ b, ¬P x b}
  let _ : Nonempty Y := ⟨⟨yes.choose,yes.choose_spec⟩⟩
  let _ : Nonempty N := ⟨⟨no.choose,no.choose_spec⟩⟩
  let v : Y → W := fun a => a.property.exists.choose
  have sat (a : Y × N) (b : W) : P a.1.val b ↔ b = v a.1 :=
    ⟨fun hb => a.1.property.unique hb a.1.property.exists.choose_spec,
      by rintro rfl; exact a.1.property.exists.choose_spec⟩
  have small : Fintype.card (Y × N) < 2^s := by
    rw [Fintype.card_prod]
    exact lt_of_le_of_lt (Nat.mul_le_mul (Fintype.card_subtype_le _)
      (Fintype.card_subtype_le _)) size
  obtain ⟨l,len,uses,sep⟩ := separate (x:=fun a : Y × N => a.1.val)
    (z:=fun a => a.2.val) (v:=fun a => v a.1) pos slots ok sat (fun a => a.2.property) small
  obtain ⟨z,_,least⟩ := univ.exists_min_image (fun z : N => votes l z.val) univ_nonempty
  refine ⟨l,votes l z.val,len.le,(limit _ _).trans (Nat.le_succ _),uses,?_,?_⟩
  · exact fun x e => sep (⟨x,e⟩,z)
  · exact fun x e => least ⟨x,e⟩ (mem_univ _)

end Knowing.Isolation
