import Inference.Sharp
import Inference.Gain
import ReasonSpace.Consequences.Decisions.Certificates

/-! Individual questions. The universe is the subtype of labels in U, so
even a menu on the first n natural numbers has exactly n labels. -/

namespace Inference.Individual
open Finset ReasonSpace.Paper

variable {E : Type} [DecidableEq E] {U : Finset E}
  {s t : Laws ↥U} {r v : Finset E → ℝ} {K T : Finset (Finset E × Finset E)}

/-- The weak answers on all individual questions, including both directions of a tie. -/
def Reads (s : Laws ↥U) (r : Finset E → ℝ) : Prop :=
  ∀ a b c : U, a ≠ b → a ≠ c → b ≠ c →
    (s.r (atom a) (atom b) (atom c) ↔ r {a.val,b.val} ≤ r {a.val,c.val})

/-- Compare actual answers on K, without choosing numbers for either system. -/
def Match (s t : Laws ↥U) (K : Finset (Finset E × Finset E)) : Prop :=
  ∀ a b c : U, a ≠ b → a ≠ c → b ≠ c → ({a.val,b.val}, {a.val,c.val}) ∈ K →
    (s.r (atom a) (atom b) (atom c) ↔ t.r (atom a) (atom b) (atom c)) ∧
    (s.r (atom a) (atom c) (atom b) ↔ t.r (atom a) (atom c) (atom b))

def Determines (s : Laws ↥U) (K T : Finset (Finset E × Finset E)) : Prop :=
  ∀ t : Laws ↥U, Match s t K → Match s t T

theorem exists_rank (s : Laws ↥U) : ∃ r, Reads s r := by
  obtain ⟨V,_,_,_,_,p,hp⟩ := s.representation
  let d (i j : E) := if hi : i ∈ U then
    if hj : j ∈ U then dist (p ⟨i,hi⟩) (p ⟨j,hj⟩) else 0 else 0
  let r (x : Finset E) := (∑ i ∈ x, ∑ j ∈ x, d i j) / 2
  have pair (a b : U) (ne : a ≠ b) : r {a.val,b.val} = dist (p a) (p b) := by
    have h : a.val ≠ b.val := fun e => ne (Subtype.ext e)
    simp [r,h,d,a.property,b.property,dist_comm (p b) (p a)]
  refine ⟨r, fun a b c ab ac bc => ?_⟩
  rw [hp.weak (ask_atoms ab ac bc),mark_atom,mark_atom,mark_atom,pair a b ab,pair a c ac]

/-- Every rank counterexample extends to a complete system, including Collections. -/
theorem exists_laws (U : Finset E) (r : Finset E → ℝ) : ∃ s : Laws ↥U, Reads s r := by
  obtain ⟨s,p,hp,_,order⟩ := full_order (fun i j : U => r {i.val,j.val})
    (fun i j => by rw [Finset.pair_comm])
  refine ⟨s, fun a b c ab ac bc => ?_⟩
  rw [hp.weak (ask_atoms ab ac bc),mark_atom,mark_atom,mark_atom]
  exact order _ _ _ _ ab ac

theorem Reads.match_iff (hs : Reads s r) (ht : Reads t v) (sub : K ⊆ menu U) :
    Match s t K ↔ Agrees r v K := by
  have eq (a b c : U) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
      ((s.r (atom a) (atom b) (atom c) ↔ t.r (atom a) (atom b) (atom c)) ∧
       (s.r (atom a) (atom c) (atom b) ↔ t.r (atom a) (atom c) (atom b))) ↔
      Same r v {a.val,b.val} {a.val,c.val} := by
    rw [hs a b c ab ac bc,ht a b c ab ac bc,hs a c b ac ab bc.symm,ht a c b ac ab bc.symm]
    rfl
  constructor
  · rintro h ⟨x,y⟩ he
    obtain ⟨a,ha,hx,hy,ne⟩ := (legal U).mp (sub he)
    obtain ⟨sx,ax⟩ := mem_filter.mp hx
    obtain ⟨sy,ay⟩ := mem_filter.mp hy
    obtain ⟨b,ab,rfl⟩ := pair_of_mem (mem_powersetCard.mp sx).2 ax
    obtain ⟨c,ac,rfl⟩ := pair_of_mem (mem_powersetCard.mp sy).2 ay
    have hb := (mem_powersetCard.mp sx).1 (mem_insert_of_mem (mem_singleton_self b))
    have hc := (mem_powersetCard.mp sy).1 (mem_insert_of_mem (mem_singleton_self c))
    have bc : b ≠ c := by rintro rfl; contradiction
    have lift {i j : U} (h : i.val ≠ j.val) : i ≠ j := fun e => h (congrArg Subtype.val e)
    exact (eq ⟨a,ha⟩ ⟨b,hb⟩ ⟨c,hc⟩ (lift ab) (lift ac) (lift bc)).mp
      (h _ _ _ (lift ab) (lift ac) (lift bc) he)
  · exact fun h a b c ab ac bc he => (eq a b c ab ac bc).mpr (h _ he)

/-- Forcing over all axiom systems coincides with forcing over all rankings. -/
theorem Reads.determines_iff (hs : Reads s r) (k : K ⊆ menu U) (t : T ⊆ menu U) :
    Determines s K T ↔ Describes r K T := by
  constructor
  · intro h e he v hv
    obtain ⟨u,hu⟩ := exists_laws U v
    exact (hs.match_iff hu t).mp (h u ((hs.match_iff hu k).mpr hv)) e he
  · intro h u hu
    obtain ⟨v,hv⟩ := exists_rank u
    exact (hs.match_iff hv t).mpr fun e he => h e he v ((hs.match_iff hv k).mp hu)

theorem Reads.forces_iff (hs : Reads s r) (k : K ⊆ menu U) {x y : Finset E}
    (q : (x,y) ∈ menu U) :
    Determines s K {(x,y)} ↔ Forces r K x y := by
  rw [hs.determines_iff k (singleton_subset_iff.mpr q)]
  simp [Describes]

theorem Reads.shortest_chain (hs : Reads s r) (k : K ⊆ menu U) {x y : Finset E}
    (q : (x,y) ∈ menu U) (le : r x ≤ r y) (budget : ℕ) :
    (∃ L ⊆ K, L.card ≤ budget ∧ Determines s L {(x,y)}) ↔
      ∃ n ≤ budget, Chain r K x y n := by
  rw [← Inference.shortest_chain le]
  exact exists_congr fun _ => and_congr_right fun sub =>
    and_congr_right fun _ => hs.forces_iff (sub.trans k) q

/-- Count new answers at each judge, excluding the question just asked. -/
theorem gain_bound (k : K ⊆ menu U) {x y : Finset E} (q : (x,y) ∈ menu U)
    (fresh : ¬ Determines s K {(x,y)}) (G : E → Finset (Finset (Finset E)))
    (gains : ∀ i ∈ U, ∀ e ∈ G i, ∃ a ∈ starAt U i, ∃ b ∈ starAt U i,
      a ≠ b ∧ e = {a,b} ∧ ¬ Determines s K {(a,b)} ∧
      Determines s (insert (x,y) K) {(a,b)}) :
    (∑ i ∈ U, (G i).card) - 1 ≤ U.card * ((U.card - 1)^2 / 4) - 1 := by
  obtain ⟨r,hs⟩ := exists_rank s
  apply gain (mt (hs.forces_iff k q).mpr fresh) U (starAt U) G (star_size U)
  intro i hi e he
  obtain ⟨a,ha,b,hb,ne,eq,old,new⟩ := gains i hi e he
  have m := (legal U).mpr ⟨i,hi,ha,hb,ne⟩
  exact ⟨a,ha,b,hb,eq,mt (hs.forces_iff k m).mpr old,
    (hs.forces_iff (insert_subset q k) m).mp new⟩

theorem description_bounds (s : Laws ↥U) :
    (∀ K ⊆ menu U, Determines s K (menu U) → U.card.choose 2 - 1 ≤ K.card) ∧
    ∃ K ⊆ menu U, K.card ≤ U.card * (U.card - 2) ∧ Determines s K (menu U) := by
  obtain ⟨r,hs⟩ := exists_rank s
  obtain ⟨lower,K,sub,bound,h⟩ := full_law U r
  exact ⟨fun L hl g => lower L ((hs.determines_iff hl Subset.rfl).mp g),
    K,sub,bound,(hs.determines_iff sub Subset.rfl).mpr h⟩

theorem minimum_attained_by_laws (h : 2 ≤ U.card) :
    ∃ (s : Laws ↥U) (K : Finset (Finset E × Finset E)), K ⊆ menu U ∧
      K.card = U.card.choose 2 - 1 ∧ Determines s K (menu U) := by
  obtain ⟨s,hs⟩ := exists_laws U (fun _ => 0)
  obtain ⟨K,sub,size,g⟩ := best_case U h
  exact ⟨s,K,sub,size,(hs.determines_iff sub Subset.rfl).mpr g⟩

theorem maximum_attained_by_laws {n : ℕ} (h : 4 ≤ n) :
    ∃ s : Laws ↥(univ : Finset (Fin n)), ∀ K ⊆ menu univ,
      Determines s K (menu univ) → n*(n-2) ≤ K.card := by
  let : NeZero n := ⟨by omega⟩
  obtain ⟨r,hr⟩ := Sharp.attained h
  obtain ⟨s,hs⟩ := exists_laws univ r
  exact ⟨s,fun K sub g => hr K sub ((hs.determines_iff sub Subset.rfl).mp g)⟩

end Inference.Individual
