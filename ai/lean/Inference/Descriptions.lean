import Inference.Chains
import Mathlib.Data.Finset.Powerset
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-! Part II. Exact minimum for a connected comparison menu and certificates
for particular universes. We allow either orientation of a question. -/

namespace Inference

open Finset
variable {V : Type*} {r s : V → ℝ} {K menu : Finset (V × V)} {D : Finset V}

/-- No cut through the differences separates all the allowed comparisons. -/
def Connected (D : Finset V) (menu : Finset (V × V)) : Prop :=
  ∀ S : Finset V, Closed (fun _ => 0) menu S → ∀ x ∈ D, x ∈ S → D ⊆ S

theorem minimum_lower (connected : Connected D menu) (desc : Describes r K menu) :
    D.card - 1 ≤ K.card := by
  classical
  obtain h | ⟨x,hx⟩ := D.eq_empty_or_nonempty
  · simp [h]
  obtain ⟨S,L,sub,root,closed,size,_⟩ := grow (fun _ => 0) K x
  have fixed : Closed (fun _ => 0) menu S := by
    intro e he a b j ha _
    have f : Forces r K a b := j.forces (desc _ he)
    by_contra hb
    let t (d : ℝ) (v : V) := if v ∈ S then r v + d else r v
    have keep (d : ℝ) : Agrees r (t d) K := by
      rintro ⟨u,v⟩ he
      have m : u ∈ S ↔ v ∈ S := ⟨fun h => closed _ he u v (.inl rfl) h le_rfl,
        fun h => closed _ he v u (.inr rfl) h le_rfl⟩
      simp only [Same, t, m]
      split <;> simp
    have p := (f _ (keep (r b - r a))).1
    have q := (f _ (keep (r b - r a + 1))).1
    simp [t,ha,hb] at p q
    grind
  have := card_le_card (connected S fixed x hx root)
  have := card_le_card sub
  omega

theorem minimum_attained (connected : Connected D menu)
    (ends : ∀ e ∈ menu, e.1 ∈ D ∧ e.2 ∈ D) (ne : D.Nonempty) :
    ∃ K ⊆ menu, K.card = D.card - 1 ∧ Describes (fun _ => 0) K menu := by
  obtain ⟨x,hx⟩ := ne
  obtain ⟨S,L,sub,root,closed,size,paths⟩ := grow (fun _ => 0) menu x
  have ds := connected S closed x hx root
  have sd : S ⊆ D := by
    intro y hy
    obtain ⟨n,_,p⟩ := paths y hy
    clear hy
    cases p with
    | start => exact hx
    | step _ he j _ =>
      have := ends _ (sub he)
      rcases j with rfl | rfl
      · exact this.2
      · exact this.1
  rw [Subset.antisymm ds sd]
  refine ⟨L,sub,by omega,?_⟩
  intro e he t ht
  have tied : ∀ y ∈ S, t x = t y := by
    intro y hy
    obtain ⟨_,_,p⟩ := paths y hy
    have h := p.correct.2 t ht
    exact le_antisymm (h.1.mp le_rfl) (h.2.mp le_rfl)
  obtain ⟨a,b⟩ := ends e he
  simp [Same, ← tied _ (ds a), ← tied _ (ds b)]

/-- A sorted list can be certified by comparing neighbors, including ties.
Remove a maximum and link it back to a maximum of the remaining list. -/
theorem neighbors (r : V → ℝ) (D : Finset V) :
    ∃ K : Finset (V × V), K.card ≤ D.card - 1 ∧
      (∀ e ∈ K, e.1 ∈ D ∧ e.2 ∈ D ∧ e.1 ≠ e.2) ∧
      ∀ a ∈ D, ∀ b ∈ D, Forces r K a b := by
  classical
  induction D using Finset.strongInductionOn with
  | _ D ih =>
    by_cases small : D.card ≤ 1
    · refine ⟨∅, by simp, by simp, ?_⟩
      intro a ha b hb t _
      rw [card_le_one.mp small a ha b hb]
      simp [Same]
    obtain ⟨x,hx,top⟩ := exists_max_image D r (card_pos.mp (by omega))
    have size := card_erase_of_mem hx
    obtain ⟨y,hy,second⟩ := exists_max_image (D.erase x) r (card_pos.mp (by omega))
    obtain ⟨K,c,legal,all⟩ := ih _ (erase_ssubset hx)
    refine ⟨insert (y,x) K, (card_insert_le ..).trans (by omega), ?_, ?_⟩
    · intro e he
      rcases mem_insert.mp he with rfl | he
      · exact ⟨(mem_erase.mp hy).2,hx,(mem_erase.mp hy).1⟩
      · obtain ⟨a,b,h⟩ := legal _ he
        exact ⟨(mem_erase.mp a).2,(mem_erase.mp b).2,h⟩
    intro a ha b hb t ht
    have old : Agrees r t K := fun e he => ht e (mem_insert_of_mem he)
    have last : ∀ z ∈ D, Same r t z x := by
      intro z hz
      by_cases h : z = x
      · simp [h,Same]
      have mem := mem_erase.mpr ⟨h,hz⟩
      exact (all _ mem _ hy t old).trans (ht (y,x) (mem_insert_self ..))
        (second _ mem) (top _ (mem_erase.mp hy).2)
    by_cases h : b = x
    · exact h.symm ▸ last a ha
    by_cases g : a = x
    · subst a
      exact (last b hb).symm
    exact all _ (mem_erase.mpr ⟨g,ha⟩) _ (mem_erase.mpr ⟨h,hb⟩) t old

theorem pair_of_mem [DecidableEq V] {x : Finset V} (size : x.card = 2) {a : V}
    (ha : a ∈ x) : ∃ b, a ≠ b ∧ x = {a,b} := by
  obtain ⟨i,j,ne,rfl⟩ := card_eq_two.mp size
  simp at ha
  rcases ha with rfl | rfl
  · exact ⟨_,ne,rfl⟩
  · exact ⟨_,ne.symm,pair_comm ..⟩

end Inference

namespace Inference.Individual

open Finset
variable {E : Type*} [DecidableEq E] (U : Finset E)

def differences := U.powersetCard 2

def starAt (a : E) := (differences U).filter (a ∈ ·)

/-- Both orientations are available. The count of distinct questions below
uses unordered pairs of alternatives at each judge. -/
def menu := U.biUnion fun a => (starAt U a ×ˢ starAt U a).filter (fun e => e.1 ≠ e.2)

theorem legal {x y : Finset E} :
    (x,y) ∈ menu U ↔ ∃ a ∈ U, x ∈ starAt U a ∧ y ∈ starAt U a ∧ x ≠ y := by
  simp [menu,and_assoc]

theorem ends (e) (h : e ∈ menu U) :
    e.1 ∈ differences U ∧ e.2 ∈ differences U := by
  obtain ⟨a,_,hx,hy,_⟩ := (legal U).mp h
  exact ⟨(mem_filter.mp hx).1,(mem_filter.mp hy).1⟩

theorem connected : Connected (differences U) (menu U) := by
  intro S closed x hx hs y hy
  have step {u v : Finset E} (hu : u ∈ differences U) (hv : v ∈ differences U)
      (a : E) (ha : a ∈ u) (hb : a ∈ v) (mem : u ∈ S) : v ∈ S := by
    by_cases h : u = v
    · exact h ▸ mem
    have huv := (legal U).mpr ⟨a,(mem_powersetCard.mp hu).1 ha,
      mem_filter.mpr ⟨hu,ha⟩,mem_filter.mpr ⟨hv,hb⟩,h⟩
    exact closed _ huv u v (.inl rfl) mem le_rfl
  obtain ⟨sx,cx⟩ := mem_powersetCard.mp hx
  obtain ⟨sy,cy⟩ := mem_powersetCard.mp hy
  obtain ⟨a,ha⟩ := card_pos.mp (show 0 < x.card by omega)
  obtain ⟨b,hb⟩ := card_pos.mp (show 0 < y.card by omega)
  by_cases h : a = b
  · subst b
    exact step hx hy a ha hb hs
  have bridge : {a,b} ∈ differences U :=
    mem_powersetCard.mpr ⟨insert_subset (sx ha) (singleton_subset_iff.mpr (sy hb)), by simp [h]⟩
  exact step bridge hy b (by simp) hb (step hx bridge a ha (by simp) hs)

theorem star_size (a : E) (ha : a ∈ U) : (starAt U a).card = U.card - 1 := by
  have eq : starAt U a = (U.erase a).image fun b => ({a,b} : Finset E) := by
    ext x
    simp only [starAt, differences, mem_filter, mem_powersetCard, mem_image, mem_erase]
    constructor
    · rintro ⟨⟨sub,size⟩,mem⟩
      obtain ⟨b,h,rfl⟩ := pair_of_mem size mem
      exact ⟨b,⟨h.symm,sub (by simp)⟩,rfl⟩
    · rintro ⟨b,⟨h,hb⟩,rfl⟩
      exact ⟨⟨insert_subset ha (singleton_subset_iff.mpr hb),card_pair h.symm⟩,by simp⟩
  rw [eq, ← card_erase_of_mem ha, card_image_iff]
  intro b hb c _ h
  have mem : b ∈ ({a,c} : Finset E) := by change ({a,b} : Finset E) = {a,c} at h; rw [← h]; simp
  simpa [(mem_erase.mp hb).1] using mem

theorem question_count :
    (∑ a ∈ U, ((U.erase a).powersetCard 2).card) = U.card * (U.card - 1).choose 2 := by
  rw [sum_congr rfl (fun a ha => by
    rw [card_powersetCard,card_erase_of_mem ha] : ∀ a ∈ U,
      ((U.erase a).powersetCard 2).card = (U.card - 1).choose 2)]
  simp

theorem best_case (h : 2 ≤ U.card) :
    ∃ K ⊆ menu U, K.card = U.card.choose 2 - 1 ∧ Describes (fun _ => 0) K (menu U) := by
  have ne : (differences U).Nonempty := card_pos.mp (by
    rw [differences,card_powersetCard]
    exact Nat.choose_pos h)
  simpa only [differences, card_powersetCard] using minimum_attained (connected U) (ends U) ne

theorem full_law (r : Finset E → ℝ) :
    (∀ K, Describes r K (menu U) → U.card.choose 2 - 1 ≤ K.card) ∧
    ∃ K ⊆ menu U, K.card ≤ U.card * (U.card - 2) ∧ Describes r K (menu U) := by
  constructor
  · intro K h
    simpa [differences] using minimum_lower (connected U) h
  choose L count valid force using fun a => neighbors r (starAt U a)
  refine ⟨U.biUnion L,?_,?_,?_⟩
  · intro e he
    obtain ⟨a,ha,h⟩ := mem_biUnion.mp he
    exact (legal U).mpr ⟨a,ha,valid a e h⟩
  · apply card_biUnion_le.trans
    calc
      _ ≤ ∑ _a ∈ U, (U.card - 2) := sum_le_sum fun a ha => by
        simpa [star_size U a ha, Nat.sub_sub] using count a
      _ = _ := by simp
  · intro e he t ht
    obtain ⟨a,ha,hx,hy,_⟩ := (legal U).mp he
    exact force a _ hx _ hy t fun f hf => ht _ (mem_biUnion.mpr ⟨a,ha,hf⟩)

end Inference.Individual
