import ReasonCrypto.Likelihood
import ReasonSpace.Consequences.Constructions.Recipes
import Mathlib.Data.Fintype.Card

/-! Finite records, masks and translations in Cryptography From Reason Alone.
The algebra below describes marks in a drawing. The history theorems use
ReasonSpace to realize the two midpoint decisions on actual individuals. -/

namespace ReasonCrypto

section Records
variable {M K C : Type*} (enc : K → M → C) (dec : K → C → M)

/-- No message is excluded by the particular public record c. -/
def Full (c : C) : Prop := ∀ m, ∃ k, enc k m = c

theorem keyBound [Fintype M] [Fintype K]
    (correct : ∀ k m, dec k (enc k m) = m) {c : C} (all : Full enc c) :
    Fintype.card M ≤ Fintype.card K := by
  apply Fintype.card_le_of_surjective (fun k => dec k c)
  intro m
  obtain ⟨k,h⟩ := all m
  exact ⟨k, by rw [← h]; exact correct k m⟩

theorem publicKey (correct : ∀ k m, dec k (enc k m) = m)
    (k : K) {x y : M} (h : enc k x = enc k y) : x = y :=
  (correct k x).symm.trans ((congrArg (dec k) h).trans (correct k y))

def mask (k x : Bool) := k ^^ x

theorem undoMask (k x : Bool) : mask k (mask k x) = x := by
  cases k <;> cases x <;> rfl

theorem maskFull (c : Bool) : Full mask c := by
  intro m
  exact ⟨mask c m, by cases c <;> cases m <;> rfl⟩

theorem wordFull {I : Type*} (c : I → Bool) :
    Full (fun (k m : I → Bool) i => mask (k i) (m i)) c := by
  intro m
  exact ⟨fun i => mask (c i) (m i), by
    funext i
    change mask (mask (c i) (m i)) (m i) = c i
    cases c i <;> cases m i <;> rfl⟩

theorem reuseMask {I : Type*} (i : I) (m c : I → Bool) :
    (∃ k, ∀ j, mask k (m j) = c j) ↔
    ∀ j, (m j = m i ↔ c j = c i) := by
  constructor
  · rintro ⟨k,h⟩ j
    rw [← h j, ← h i]
    exact ⟨congrArg (mask k), publicKey mask mask undoMask k⟩
  intro h
  refine ⟨mask (c i) (m i), fun j => ?_⟩
  specialize h j
  revert h
  cases m j <;> cases m i <;> cases c j <;> cases c i <;> decide

/-- Every output word has exactly one witnessing key for each message. -/
theorem wordCount {I : Type*} [Fintype I] [DecidableEq I] (c m : I → Bool) :
    (choices (fun (k m : I → Bool) i => mask (k i) (m i)) c m).card = 1 := by
  apply Finset.card_eq_one.mpr
  refine ⟨fun i => mask (c i) (m i), ?_⟩
  ext k
  simp only [choices, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton]
  constructor
  · intro h
    funext i
    have e : mask (k i) (m i) = c i := congrFun h i
    rw [← e]
    cases k i <;> cases m i <;> rfl
  · rintro rfl
    funext i
    change mask (mask (c i) (m i)) (m i) = c i
    cases c i <;> cases m i <;> rfl

/-- For any prior, the uniform representation of a symmetric choice of
the entire key word preserves the prior at every observed word. -/
theorem wordSecret {I : Type*} [Fintype I] [DecidableEq I]
    (r : Ranking (I → Bool)) (symm : r.SymmetricCases)
    (prior : (I → Bool) → ℝ) (hn : ∑ m, prior m = 1) (c : I → Bool) :
    Unchanged prior (chanceOf (fun (k m : I → Bool) i => mask (k i) (m i))
      (fun _ => 1 / (Fintype.card (I → Bool) : ℝ)) c) := by
  let enc := fun (k m : I → Bool) i => mask (k i) (m i)
  let w := fun _ : I → Bool => 1 / (Fintype.card (I → Bool) : ℝ)
  obtain ⟨norm, rep⟩ := r.uniform symm
  have single (m : I → Bool) : chanceOf enc w c m = 1 / (Fintype.card (I → Bool) : ℝ) := by
    rw [chanceOf, r.uniqueMass symm w norm rep, wordCount c m, Nat.cast_one]
  refine balanced r symm w norm rep enc c (fun a b =>
    (wordCount c a).trans (wordCount c b).symm) prior hn ?_
  unfold evidence
  simp_rw [single]
  rw [← Finset.sum_mul, hn, one_mul]
  exact one_div_ne_zero (Nat.cast_ne_zero.mpr Fintype.card_pos.ne')

/-- Perfect secrecy forces equal weights for the one-letter mask when
both messages have positive weight and the key law is independent. -/
theorem maskFair {prior w : Bool → ℝ} (support : ∀ m, prior m ≠ 0)
    (obs : evidence prior (chanceOf mask w false) ≠ 0)
    (secret : Unchanged prior (chanceOf mask w false)) : w false = w true := by
  have eq := necessary support obs secret false true
  simpa [chanceOf, choices, Finset.sum_filter, Fintype.sum_bool, mask] using eq

/-- Take one private pair. Agreement yields a public failure. On
disagreement the first entry selects the instruction. -/
def fromPair (p : Bool × Bool) (m : Bool) : Option Bool :=
  if p.1 = p.2 then none else some (mask p.1 m)

theorem pairChance (w : Bool × Bool → ℝ) (swap : w (false,true) = w (true,false))
    (c : Option Bool) (a b : Bool) :
    chanceOf fromPair w c a = chanceOf fromPair w c b := by
  cases c with
  | none => simp [chanceOf, choices, Finset.sum_filter, Fintype.sum_prod_type,
      fromPair]
  | some bit =>
    cases a <;> cases b <;> cases bit <;>
      simp [chanceOf, choices, Finset.sum_filter, Fintype.sum_prod_type,
        fromPair, mask, swap]
end Records

noncomputable section
open ReasonSpace.Paper
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- Reflect z in the midpoint of x and y. -/
def complete (x y z : V) := (2 : ℝ) • midpoint ℝ x y - z

theorem formula (x y z : V) : complete x y z = x + y - z := by
  rw [complete, midpoint_eq_smul_add, smul_smul, mul_invOf_self, one_smul]

universe u
theorem placeFourth (d : Display.{u} V) {x y z : V}
    (hx : d.Has x) (hy : d.Has y) (hz : d.Has z) :
    ∃ f : Display.{u} V, d.History f ∧ f.Has (complete x y z) := by
  obtain ⟨i,rfl⟩ := hx
  obtain ⟨j,rfl⟩ := hy
  obtain ⟨k,rfl⟩ := hz
  exact d.realize (.pair .extend (.leaf k) (.pair .bisect (.leaf i) (.leaf j)))

theorem undoShift (o k m : V) : complete o (complete m k o) k = m := by
  rw [formula,formula]
  abel

theorem recoverKey (o m c : V) : complete m (complete o c m) o = c := by
  rw [formula,formula]
  abel

/-- For any proposed message and public point, a realizing history can
supply the missing key, retaining all the original participants. -/
theorem keyHistory (d : Display.{u} V) {o m c : V}
    (ho : d.Has o) (hm : d.Has m) (hc : d.Has c) :
    ∃ f : Display.{u} V, d.History f ∧ ∃ k, f.Has k ∧ complete m k o = c := by
  obtain ⟨f,a,b⟩ := placeFourth d ho hc hm
  exact ⟨f,a,_,b,recoverKey o m c⟩

theorem reuseShift {I : Type*} (i : I) (o : V) (m c : I → V) :
    (∃ k, ∀ j, complete (m j) k o = c j) ↔
    ∀ j, m j - m i = c j - c i := by
  constructor
  · rintro ⟨k,h⟩ j
    rw [← h j, ← h i, formula, formula]
    abel
  intro h
  refine ⟨complete o (c i) (m i), fun j => ?_⟩
  rw [formula,formula]
  calc
    _ = (m j - m i) + c i := by abel
    _ = c j := by rw [h, sub_add_cancel]

theorem originImage (o k : V) : complete o k o = k := by
  rw [formula]
  abel

/-- The public reference for one modulated transition has twice the
observed opening as its distance to the private anchor. -/
theorem doubleOpening (p q k : V) :
    dist ((2 : ℝ) • p - q) k = 2 * dist p (midpoint ℝ k q) := by
  have e : (2 : ℝ) • p - q - k = (2 : ℝ) • (p - midpoint ℝ k q) := by
    rw [smul_sub, midpoint_eq_smul_add, smul_smul, mul_invOf_self, one_smul]
    abel
  rw [dist_eq_norm, dist_eq_norm, e, norm_smul]
  norm_num

open scoped RealInnerProductSpace in
/-- With the first reference translated to zero, the other two span the plane. -/
theorem locate {a b p q : V}
    (span : ∀ v : V, ⟪v,a⟫ = 0 → ⟪v,b⟫ = 0 → v = 0)
    (atOrigin : dist p 0 = dist q 0)
    (atA : dist p a = dist q a) (atB : dist p b = dist q b) : p = q := by
  simp only [dist_zero_right] at atOrigin
  have perpendicular (x : V) (hx : dist p x = dist q x) : ⟪p-q,x⟫ = 0 := by
    rw [inner_sub_left]
    rw [dist_eq_norm, dist_eq_norm] at hx
    have h := norm_sub_sq_real p x
    rw [hx,atOrigin] at h
    linarith [norm_sub_sq_real q x]
  exact sub_eq_zero.mp (span _ (perpendicular a atA) (perpendicular b atB))

omit [InnerProductSpace ℝ V] in
/-- Error below half the separation makes the intended letter strictly
nearer than each competitor. -/
theorem nearest {z p q : V} {δ : ℝ}
    (sep : δ ≤ dist p q) (small : dist z p < δ / 2) :
    dist z p < dist z q := by
  have h := dist_triangle p z q
  rw [dist_comm p z] at h
  linarith

end

section Rounds
variable {Driver Target S : Type*}

/-- The driver can itself be a pair of unchanged dials. -/
def controlled (turn : Driver → Equiv.Perm Target) : Equiv.Perm (Driver × Target) where
  toFun p := (p.1, turn p.1 p.2)
  invFun p := (p.1, (turn p.1).symm p.2)
  left_inv p := by simp
  right_inv p := by simp

def run : List (Equiv.Perm S) → S → S
  | [], s => s
  | f :: fs, s => run fs (f s)

def undo : List (Equiv.Perm S) → S → S
  | [], s => s
  | f :: fs, s => f.symm (undo fs s)

theorem undoRun (fs : List (Equiv.Perm S)) (s : S) : undo fs (run fs s) = s := by
  induction fs generalizing s with
  | nil => rfl
  | cons f fs ih => simp [undo,run,ih]

/-- Allow every disturbance consistent with a specified correction rule. -/
inductive Corrected {Raw : Type*} (read : Raw → S) :
    List (Equiv.Perm S) → S → S → Prop where
  | done (s) : Corrected read [] s s
  | step {f : Equiv.Perm S} {fs s t z} (ok : read z = f s)
      (rest : Corrected read fs (read z) t) : Corrected read (f :: fs) s t

theorem correctedRun {Raw : Type*} {read : Raw → S}
    {fs : List (Equiv.Perm S)} {s t : S} (h : Corrected read fs s t) :
    t = run fs s := by
  induction h with
  | done => rfl
  | step ok _ ih => rw [ih,ok,run]

end Rounds
end ReasonCrypto
