import Knowing.DoubleSample
import Knowing.SmallPatterns

/-! # Testing the local extendibility of a collection of words -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

open Patterns
variable {X : Type} {R : Rules X} {s h r a q K : ℕ} {c T Y : Finset X}

theorem small_bound (T : Finset X) (h : ℕ) :
    (small T h).card ≤ (T.card+1)^h := by
  induction h with
  | zero => simp [small]
  | succ h ih =>
    rw [small,pow_succ]
    refine (card_union_le ..).trans ?_
    have u : ((small T h).biUnion fun z => T.image (fun j => insert j z)).card ≤
        (small T h).card * T.card :=
      card_biUnion_le_card_mul _ _ _ fun _ _ => card_image_le
    exact (Nat.add_le_add le_rfl u).trans
      ((le_of_eq (by ring)).trans (Nat.mul_le_mul_right _ ih))

theorem shattered {d : ℕ} (Y : Finset X) (bound : h ≤ d+1)
    (ok : ∀ u ⊆ Y, u.card = h → ∃ b ⊆ u, (u,b) ∈ R) :
    (answers R Y).shatterer ⊆ small Y d := by
  intro s hs
  have sh := mem_shatterer.mp hs
  obtain ⟨a,ha,sub⟩ := sh.exists_superset
  have st := sub.trans (mem_powerset.mp (mem_filter.mp ha).1)
  refine mem_small.mpr ⟨st,?_⟩
  by_contra! big
  obtain ⟨u,us,sz⟩ := exists_subset_card_eq (show h ≤ s.card by omega)
  obtain ⟨b,bu,r⟩ := ok u (us.trans st) sz
  obtain ⟨z,hz,eq⟩ := (sh.mono_right us) bu
  exact (mem_filter.mp hz).2 _ r (us.trans st) eq

theorem local_width (ok : Covers R h) (Y : Finset X) :
    (answers R Y).card ≤ (Y.card+1)^h :=
  (card_le_card_shatterer _).trans
    ((card_le_card (shattered Y (Nat.le_succ h) (fun u _ => ok u))).trans (small_bound Y h))

theorem weaken (valid : Allowed R Y c) (sub : T ⊆ Y) : Allowed R T c :=
  fun p hp st => valid p hp (st.trans sub)

theorem restrict_word (valid : Allowed R Y c) (sub : T ⊆ Y) :
    T ∩ c ∈ answers R T := by
  refine mem_filter.mpr ⟨mem_powerset.mpr inter_subset_left,fun p hp st => ?_⟩
  rw [← inter_assoc,inter_eq_left.mpr st]
  exact valid p hp (st.trans sub)

def Agrees (S z c : Finset X) := ∀ x ∈ S, (x ∈ z ↔ x ∈ c)

def Extends (R : Rules X) (c U b W D : Finset X) :=
  ∃ z, Allowed R (U ∪ W ∪ D) z ∧ U ∩ z = b ∧ Agrees W z c

structure Panel (X : Type) (s r : ℕ) where
  sites : Finset X
  size : sites.card = s
  word : Fin r → Finset X
  inside : ∀ i, word i ⊆ sites
  inj : Function.Injective word

abbrev Test (X : Type) (h : ℕ) := {W : Finset X // W.card ≤ h}

def Loss (R : Rules X) (c : Finset X) (P : Panel X s r) (W : Test X h) :=
  ∃ (i : Fin r) (D : Test X h), ¬Extends R c P.sites (P.word i) W.val D.val

def Rich (R : Rules X) (c S : Finset X) (B : ℕ) (P : Panel X s r) :=
  ∀ i (D : Finset X), D.card ≤ B → Extends R c P.sites (P.word i) S D

def Support (s r B : ℕ) (R : Rules X) (c : Finset X) :=
  ∀ S : Finset X, S.card ≤ B → ∃ P : Panel X s r, Rich R c S (2*B) P

def sites (f : Fin a → Test X h) := univ.biUnion fun j => (f j).val

theorem sites_bound (f : Fin a → Test X h) : (sites f).card ≤ a*h := by
  simpa [sites] using card_biUnion_le_card_mul univ (fun j => (f j).val) h (fun j _ => (f j).property)

theorem sub_sites (f : Fin a → Test X h) (j : Fin a) : (f j).val ⊆ sites f :=
  subset_biUnion_of_mem (fun k => (f k).val) (mem_univ j)

def both (y : Twin (Fin a) (Test X h)) := sites y.1 ∪ sites y.2

theorem both_swap (y : Twin (Fin a) (Test X h)) (m : Fin a → Bool) :
    both (exchange m y) = both y := by
  ext x
  simp only [both,sites,exchange,mem_union,mem_biUnion,mem_univ,true_and]
  constructor
  · rintro (⟨j,hj⟩|⟨j,hj⟩) <;> split at hj
    · exact .inr ⟨j,hj⟩
    · exact .inl ⟨j,hj⟩
    · exact .inl ⟨j,hj⟩
    · exact .inr ⟨j,hj⟩
  rintro (⟨j,hj⟩|⟨j,hj⟩)
  · by_cases e : m j
    · exact .inr ⟨j,by simpa [e] using hj⟩
    · exact .inl ⟨j,by simpa [e] using hj⟩
  by_cases e : m j
  · exact .inl ⟨j,by simpa [e] using hj⟩
  · exact .inr ⟨j,by simpa [e] using hj⟩


private theorem pigeon (P : Fin a → Fin r → Prop) (pos : 0 < r)
    (many : r*q ≤ count fun j => ∃ i, P j i) :
    ∃ i, q ≤ count fun j => P j i := by
  have : Nonempty (Fin r) := ⟨⟨0,pos⟩⟩
  have t := many.trans (count_union P)
  by_contra! few
  have v : (∑ i, count fun j => P j i) < ∑ _i : Fin r, q :=
    sum_lt_sum_of_nonempty univ_nonempty (fun i _ => few i)
  rw [sum_const,card_univ,Fintype.card_fin,smul_eq_mul] at v
  exact v.not_ge t

/-- Every failure has a local obstruction. Collect obstructions
for just one panel word, then extend that word once. -/
theorem explain {P : Panel X s r} (M N : Fin a → Test X h)
    (rich : Rich R c (sites M) (2*(a*h)) P)
    (pos : 0 < r) (many : r*q ≤ count (fun j => Loss R c P (N j))) :
    ∃ w ∈ answers R (both (M,N)), Separated q (fun W : Test X h => Agrees W.val w c) (M,N) := by
  let fails := fun j i =>
    ∃ D : Test X h, ¬ Extends R c P.sites (P.word i) (N j).val D.val
  obtain ⟨i,large⟩ := pigeon fails pos many
  have some (j) : ∃ D : Test X h,
      fails j i → ¬ Extends R c P.sites (P.word i) (N j).val D.val := by
    by_cases e : fails j i
    · obtain ⟨D,hd⟩ := e
      exact ⟨D,fun _ => hd⟩
    exact ⟨N j,fun f => False.elim (e f)⟩
  choose D hd using some
  have b : (sites N ∪ sites D).card ≤ 2*(a*h) :=
    (card_union_le ..).trans ((Nat.add_le_add (sites_bound N) (sites_bound D)).trans_eq
      (two_mul _).symm)
  obtain ⟨z,legal,word,train⟩ := rich i _ b
  let V := both (M,N)
  have inc : V ⊆ P.sites ∪ sites M ∪ (sites N ∪ sites D) := by
    simp only [V,both]
    grind
  refine ⟨V ∩ z,restrict_word legal inc,?_,?_⟩
  · intro j x hx
    have mem := sub_sites M j hx
    have v : x ∈ V := mem_union_left _ mem
    simpa only [mem_inter,v,true_and] using train _ mem
  refine large.trans (count_mono fun j hj fit => hd j hj ⟨z,?_,word,?_⟩)
  · apply weaken legal
    have a := sub_sites N j
    have b := sub_sites D j
    grind
  intro x hx
  have v : x ∈ V := mem_union_right _ (sub_sites N j hx)
  simpa only [mem_inter,v,true_and] using fit x hx

theorem train {a : ℕ} (p : 0 < K) (pr : 0 < r) (pa : 0 < a)
    (big : 8*K*(r*q) ≤ a) (room : 8*K*(a*h+a*h+1)^h < 2^q)
    (ok : Covers R h) (supply : Support s r (a*h) R c) :
    Learn K (fun P : Panel X s r => fun W : Test X h => Loss R c P W) := by
  intro A _ _ draw
  let trial (x : Fin a → A) := draw ∘ x
  let pair (y : Twin (Fin a) A) := (trial y.1,trial y.2)
  let book := fun y => answers R (both (pair y))
  have bd (y) : (book y).card ≤ (a*h+a*h+1)^h := by
    have cap := (card_union_le (sites (trial y.1)) (sites (trial y.2))).trans
      (Nat.add_le_add (sites_bound _) (sites_bound _))
    exact (local_width ok _).trans (Nat.pow_le_pow_left (Nat.add_le_add_right cap 1) _)
  refine generalize (fun P i => Loss R c P (draw i)) (fun z i => Agrees (draw i).val z c)
    book bd ?_ ?_ pa room
  · intro x
    obtain ⟨P,good⟩ := supply _ (sites_bound (trial x))
    refine ⟨P, fun z many => explain (trial x) (trial z) good pr ?_⟩
    exact Nat.le_of_mul_le_mul_left (big.trans many) (by positivity)
  intro y m
  have eq : pair (exchange m y) = exchange m (pair y) := by
    apply Prod.ext <;> funext j <;> simp only [pair,exchange,trial,Function.comp_apply] <;> split <;> rfl
  unfold book
  rw [eq,both_swap]

end Knowing.Advice
