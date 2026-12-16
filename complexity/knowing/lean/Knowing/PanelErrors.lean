import Knowing.HiddenTests
import Knowing.PanelTests

/-! # Forcing disagreements without querying a truth table -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

open Patterns
variable {X I J : Type} {R : Rules X} {c : Finset X} {s r h : ℕ}

def Forced (R : Rules X) (c : Finset X) (P : Panel X s r) (x : X) (i : Fin r) :=
  ∀ z, Allowed R (insert x P.sites) z → P.sites ∩ z = P.word i →
    ¬(x ∈ z ↔ x ∈ c)

def Bad (R : Rules X) (c : Finset X) (P : Panel X s r) (x : X) :=
  r ≤ 4 * count (Forced R c P x)

/-- The disagreement pattern on h positions cannot be arbitrary,
even if repetitions were allowed when choosing the positions. -/
theorem missing (ok : Covers R h) (x : Fin h → X) (c : Finset X)
    (all : ∀ P : Fin h → Bool, ∃ z, Allowed R (univ.image x) z ∧
      ∀ i, (P i = true ↔ ¬(x i ∈ z ↔ x i ∈ c))) : False := by
  have inj : Function.Injective x := by
    intro i j eq
    obtain ⟨z,_,prop⟩ := all (fun k => decide (k = i))
    have hit := (prop i).mp (by simp)
    rw [eq] at hit
    exact (of_decide_eq_true ((prop j).mpr hit)).symm
  have size : (univ.image x).card = h := by
    rw [card_image_of_injective _ inj,card_univ,Fintype.card_fin]
  obtain ⟨b,sub,hb⟩ := ok _ size
  obtain ⟨z,hz,prop⟩ := all (fun i => decide (¬(x i ∈ b ↔ x i ∈ c)))
  apply hz _ hb (Subset.refl _)
  change univ.image x ∩ z = b
  ext t
  by_cases m : t ∈ univ.image x
  · obtain ⟨i,_,rfl⟩ := mem_image.mp m
    have e := prop i
    simp only [decide_eq_true_eq] at e
    simp only [mem_inter,mem_image_of_mem x (mem_univ i),true_and]
    tauto
  exact iff_of_false (fun u => m (mem_inter.mp u).1) (fun u => m (sub u))

variable [Fintype J]

def Majority (R : Rules X) (c : Finset X) (f : J → Panel X s r) (u : J → Bool) :=
  ∀ x, 2 * count (fun j => u j = true ∧ Bad R c (f j) x) < count (fun j => u j = true)

def errorRows (R : Rules X) (c : Finset X) (f : J → Panel X s r)
    (x : (J → Bool) → X) (u : J → Bool) (p : J × Fin r) :=
  u p.1 = true ∧ Forced R c (f p.1) (x u) p.2

theorem error_dense {f : J → Panel X s r} {x : (J → Bool) → X}
    (worst : ∀ u, count (fun j => u j = true) ≤
      2 * count (fun j => u j = true ∧ Bad R c (f j) (x u))) :
    Dense (errorRows R c f x) := by
  intro u
  have one (j : J) :
      (if u j = true ∧ Bad R c (f j) (x u) then 1 else 0) * r ≤
        4 * count (fun i => errorRows R c f x u (j,i)) := by
    split
    · next both =>
      have t := both.2
      simpa only [Bad,one_mul,errorRows,both.1,true_and] using t
    simp
  have t := sum_le_sum (s:=univ) fun j _ => one j
  rw [← sum_mul,← mul_sum] at t
  rw [Fintype.card_fin,count_prod]
  refine (Nat.mul_le_mul_right _ (worst u)).trans ?_
  rw [mul_assoc,show 8 = 2*4 by decide,mul_assoc 2 4]
  apply Nat.mul_le_mul_left
  rw [count_card,card_filter]
  exact t

def omitted (x : (J → Bool) → X) (t : Masks (Fin h) J) (j : J) : Test X h :=
  ⟨(univ.filter fun i => t i j = false).image (fun i => x (t i)),
    card_image_le.trans ((card_filter_le ..).trans (by simp))⟩

omit [Fintype J] in
theorem omitted_same {x y : (J → Bool) → X} {j : J} (t : Masks (Fin h) J)
    (ind : ∀ u, u j = false → x u = y u) :
    omitted x t j = omitted y t j :=
  Subtype.ext (image_congr fun _ hi => ind _ (mem_filter.mp hi).2)

omit [Fintype J] in
theorem impossible {f : J → Panel X s r} {x : (J → Bool) → X}
    {t : Masks (Fin h) J} (ok : Covers R h)
    (all : Complete (errorRows R c f x) t)
    (pass : ∀ j, ¬Loss R c (f j) (omitted x t j)) : False := by
  let V := univ.image fun i => x (t i)
  have size : V.card ≤ h := card_image_le.trans (by simp)
  apply missing ok (fun i => x (t i)) c
  intro P
  obtain ⟨⟨j,b⟩,eligible⟩ := all P
  have extendsWord : Extends R c (f j).sites ((f j).word b) (omitted x t j).val V := by
    by_contra e
    exact pass j ⟨b,⟨V,size⟩,e⟩
  obtain ⟨z,legal,word,agree⟩ := extendsWord
  refine ⟨z,weaken legal subset_union_right,fun i => ?_⟩
  have e := eligible i
  by_cases p : P i
  · rw [ite_eq_left p] at e
    have inc : x (t i) ∈ V := mem_image_of_mem _ (mem_univ i)
    have force : Forced R c (f j) (x (t i)) b := e.2
    exact iff_of_true p (force z (weaken legal (by grind)) word)
  rw [ite_eq_right p] at e
  have v : x (t i) ∈ (omitted x t j).val :=
    mem_image.mpr ⟨i,mem_filter.mpr ⟨mem_univ i,e⟩,rfl⟩
  exact iff_of_false p (not_not.mpr (agree _ v))


/-- A short sublist gets every point right in a strict majority
of positions, if a distribution passes every small test often enough. -/
theorem panel_majority {K m : ℕ} (pos : 0 < r)
    (ok : Covers R h) (room : 2*lossFactor h*2^h ≤ m)
    (tiny : 2*lossFactor h*m ≤ K)
    [Fintype I] [Nonempty I] (pool : I → Panel X s r)
    (freq : ∀ W : Test X h, K*count (fun i => Loss R c (pool i) W) < Fintype.card I) :
    ∃ (d : Fin m → I) (u : Fin m → Bool), Majority R c (pool ∘ d) u := by
  have pm : 0 < m := lt_of_lt_of_le (by unfold lossFactor; positivity) room
  have : Nonempty (Fin m) := ⟨⟨0,pm⟩⟩
  have : Nonempty (Fin r) := ⟨⟨0,pos⟩⟩
  by_contra all
  simp only [Majority,not_exists,not_forall,not_lt] at all
  choose worst bad using all
  let pick := fun (d : Fin m → I) (u : Fin m → Bool) (j : Fin m) =>
    if u j then d j else Classical.arbitrary I
  let x := fun d u => worst (pick d u) u
  let F := fun d => errorRows R c (pool ∘ d) (x d)
  have mark (d) : Marked (F d) := fun _ _ h => h.1
  have dense (d) : Dense (F d) := by
    apply error_dense
    intro u
    refine (bad (pick d u) u).trans (Nat.mul_le_mul_left _ (count_mono ?_))
    intro j hj
    exact ⟨hj.1,by simpa only [Function.comp_apply,pick,hj.1,ite_true,x] using hj.2⟩
  let W := fun d => omitted (h:=h) (x d)
  have blind (d t j i) : W (Function.update d j i) t j = W d t j := by
    apply omitted_same
    intro u outside
    have same : pick (Function.update d j i) u = pick d u := by
      funext k
      by_cases e : k = j
      · simp [pick,e,outside]
      simp [pick,e]
    simp only [x,same]
  obtain ⟨d,t,complete,pass⟩ := hidden_tests
    (fun i W => Loss R c (pool i) W) freq F mark dense W blind
    (by simpa using room) (by simpa using tiny)
  exact impossible (f:=pool ∘ d) (x:=x d) ok complete pass

end Knowing.Advice
