import Reverse.Compute
import Reverse.Support

/-!
# Shortest reconstructions on four Entities

The witnesses use the six differences a = 01, b = 02, c = 03, d = 12,
e = 13, f = 23. The target and prior sets are fixed while the alternative
reconstructions may range over all differences in a larger universe.

The connected examples can use the support lemma immediately. For two
and three targets there are two components, but separating them would
require too many priors. Finally we inspect cuts in the support to
determine the comparisons forced to occur in every shortest reconstruction.
-/

namespace Reverse
open Inference Finset
namespace Four

variable {D D₁ D₂ : Finset V} {L T T₁ T₂ : Finset Q} {s r : V → ℝ} {n : ℕ}

/-- If no spanning tree of legal prior questions fits inside the target
component, even a single connected component costs at least its size. -/
private theorem large (con : Connected D T) (ne : D.Nonempty)
    (few : (questions D \ T).card + 1 < D.card)
    (leg : L ⊆ questions (diffs n) \ T) (desc : Describes s L T) : D.card ≤ L.card := by
  by_contra! small
  have loc := restrict_support (connected_of_describes con desc) ne
    (subset_sdiff.mp leg).1 small
  have h : L ⊆ questions D \ T := subset_sdiff.mpr ⟨loc, (subset_sdiff.mp leg).2⟩
  have := minimum_lower con desc
  have := card_le_card h
  omega

/-- Restrict a description to one side of a cut which no prior comparison crosses. -/
private theorem side (p : V → Prop) [DecidablePred p]
    (closed : ∀ e ∈ L, p e.1 ↔ p e.2)
    (inside : ∀ e ∈ T, p e.1 ∧ p e.2)
    (desc : Describes s L T) : Describes s (L.filter fun e => p e.1) T := by
  intro e he t ht
  let t' := fun x => if p x then t x else s x
  have keep : Agrees s t' L := by
    intro f hf
    by_cases a : p f.1
    · have b := (closed f hf).mp a
      simpa [Same,t',a,b] using ht _ (mem_filter.mpr ⟨hf,a⟩)
    · have b := (closed f hf).not.mp a
      simp [Same,t',a,b]
  obtain ⟨a,b⟩ := inside e he
  simpa [Same,t',a,b] using desc e he _ keep

/-- For two target components, if each costs at least its size on its
own, a joint description with one fewer answer must connect both. -/
private theorem joint (c₁ : Connected D₁ T₁) (c₂ : Connected D₂ T₂)
    (e₁ : ∀ e ∈ T₁, e.1 ∈ D₁ ∧ e.2 ∈ D₁)
    (e₂ : ∀ e ∈ T₂, e.1 ∈ D₂ ∧ e.2 ∈ D₂)
    (few₁ : (questions D₁ \ T₁).card + 1 < D₁.card)
    (few₂ : (questions D₂ \ T₂).card + 1 < D₂.card)
    (leg : L ⊆ questions (diffs n) \ (T₁ ∪ T₂))
    (desc : Describes s L (T₁ ∪ T₂)) (size : L.card < D₁.card + D₂.card) :
    Connected (D₁ ∪ D₂) L := by
  have d₁ : Describes s L T₁ := fun e he => desc e (mem_union_left _ he)
  have d₂ : Describes s L T₂ := fun e he => desc e (mem_union_right _ he)
  intro S h x hx hs y hy
  have closed : ∀ e ∈ L, e.1 ∈ S ↔ e.2 ∈ S := by
    rintro ⟨u,v⟩ he
    exact ⟨fun a => h _ he u v (.inl rfl) a le_rfl,fun a => h _ he v u (.inr rfl) a le_rfl⟩
  have cx := connected_of_describes c₁ d₁ S h
  have cy := connected_of_describes c₂ d₂ S h
  have no_cut (p : V → Prop) [DecidablePred p]
      (ok : ∀ e ∈ L, p e.1 ↔ p e.2)
      (p₁ : ∀ a ∈ D₁, p a) (p₂ : ∀ b ∈ D₂, ¬p b) : False := by
    have l := large c₁ (card_pos.mp (by omega)) few₁
      ((filter_subset _ L).trans (leg.trans (sdiff_subset_sdiff_right _ subset_union_left)))
      (side p ok (fun e he => ⟨p₁ _ (e₁ e he).1,p₁ _ (e₁ e he).2⟩) d₁)
    have r := large c₂ (card_pos.mp (by omega)) few₂
      ((filter_subset _ L).trans (leg.trans (sdiff_subset_sdiff_right _ subset_union_right)))
      (side (fun x => ¬p x) (fun e he => (ok e he).not)
        (fun e he => ⟨p₂ _ (e₂ e he).1,p₂ _ (e₂ e he).2⟩) d₂)
    exact (not_le_of_gt size) ((Nat.add_le_add l r).trans
      (card_filter_add_card_filter_not (s:=L) (fun e => p e.1)).le)
  rcases mem_union.mp hx with a | a <;> rcases mem_union.mp hy with b | b
  · exact cx _ a hs b
  · by_contra h'
    exact no_cut (· ∈ S) closed (fun _ ha => cx _ a hs ha)
      (fun _ hb hS => h' (cy _ hb hS b))
  · by_contra h'
    exact no_cut (· ∉ S) (fun e he => (closed e he).not)
      (fun _ ha hS => h' (cx _ ha hS b)) (fun _ hb => not_not_intro (cy _ a hs hb))
  · exact cy _ a hs b

/-- A forced comparison crosses every separating cut on a nondecreasing
edge whose endpoints lie between the ranks of the two differences. -/
private theorem crosses {x y : V} (f : Forces s L x y)
    (le : s x ≤ s y) (A : Finset V) (hx : x ∈ A) (hy : y ∉ A) :
    ∃ e ∈ L, ∃ u v, Joins e u v ∧ u ∈ A ∧ v ∉ A ∧ s x ≤ s u ∧ s u ≤ s v ∧ s v ≤ s y := by
  obtain ⟨i,hi,p⟩ := (shortest_chain le L L.card).mp ⟨L,Subset.rfl,le_rfl,f⟩
  clear f le hi
  induction p with
  | start => contradiction
  | @step y z m e path he j le ih =>
    by_cases h : y ∈ A
    · exact ⟨e,he,y,z,j,h,hy,path.correct.1,le,le_rfl⟩
    obtain ⟨a,ha,b,c,hab,bA,cA,xb,bc,cy⟩ := ih h
    exact ⟨a,ha,b,c,hab,bA,cA,xb,bc,cy.trans le⟩

private def a : V := {0,1}
private def b : V := {0,2}
private def c : V := {0,3}
private def d : V := {1,2}
private def e : V := {1,3}
private def f : V := {2,3}

private theorem conn (h : ∀ S : Finset V, (∀ e ∈ T, e.1 ∈ S ↔ e.2 ∈ S) →
    ∀ x ∈ D, x ∈ S → ∀ y ∈ D, y ∈ S) : Connected D T := by
  intro S closed x hx hs y hy
  exact h S (fun q hq => ⟨fun m => closed q hq _ _ (.inl rfl) m le_rfl,
    fun m => closed q hq _ _ (.inr rfl) m le_rfl⟩) _ hx hs _ hy

/-- The finite certificate lists the possible comparison edges in P.
Any competing reconstruction is first restricted to the same support. -/
private theorem witness {k : ℕ} {K P : Finset Q} (D : Finset V)
    (hn : 4 ≤ n)
    (hT : T ⊆ questions (diffs 4))
    (hK : K ⊆ questions (diffs 4) \ T)
    (hc : T.card = k)
    (hd : K.card + 1 = D.card)
    (hp : questions D \ T ⊆ P)
    (fwd : ∀ t, Agrees r t K → Agrees r t T)
    (cut : ∀ (L : Finset Q) (s : V → ℝ), L ⊆ questions (diffs n) \ T →
      Describes s L T → L.card ≤ K.card → Connected D L)
    (back : ∀ (L : Finset Q) (s : V → ℝ), L ⊆ P → Agrees r s T →
      Describes s L T → K ⊆ L ∧ Agrees r s K) : RankPossible n k := by
  have sub := questions_mono (diffs_mono hn)
  refine ⟨T,K,r,hT.trans sub,hc,
    ⟨hK.trans (sdiff_subset_sdiff_left T sub),fun _ _ => by simp [Same],
     fun e he s hs => fwd s hs e he⟩,?_⟩
  rintro s L ⟨leg,ag,dsc⟩ size
  have con := cut L s leg dsc size
  have loc := restrict_support con (card_pos.mp (by omega))
    (subset_sdiff.mp leg).1 (by omega)
  have hP := (subset_sdiff.mpr ⟨loc,(subset_sdiff.mp leg).2⟩).trans hp
  obtain ⟨sub',agr⟩ := back L s hP ag dsc
  exact ⟨(eq_of_subset_of_card_le sub' size).symm,agr⟩

private theorem agree_tie {K : Finset Q} (con : Connected D T)
    (hd : K.card + 1 = D.card) (sub : L ⊆ K) (ag : Agrees (fun _ => 0) s T)
    (desc : Describes s L T) (eq : ∀ t, Agrees (fun _ => 0) t T → Agrees (fun _ => 0) t K) :
    K ⊆ L ∧ Agrees (fun _ => 0) s K := by
  have h := minimum_lower con desc
  exact ⟨(eq_of_subset_of_card_le sub (by omega)).symm.subset,eq _ ag⟩

/-- The rank interval between the endpoints of a forced comparison must
contain some edge of each cut separating them. -/
private def Straddles (s : V → ℝ) (x y : V) (A : Finset V) (q : Q) :=
  ¬(q.1 ∈ A ↔ q.2 ∈ A) ∧ s x ≤ s q.1 ∧ s x ≤ s q.2 ∧ s q.1 ≤ s y ∧ s q.2 ≤ s y

private theorem must {x y : V} {P : Finset Q} (sub : L ⊆ P) (h : Forces s L x y)
    (le : s x ≤ s y) (A : Finset V) (hx : x ∈ A) (hy : y ∉ A) :
    ∃ q ∈ P, q ∈ L ∧ Straddles s x y A q := by
  obtain ⟨q,hq,u,v,j,hu,hv,xu,uv,vy⟩ := crosses h le A hx hy
  refine ⟨q,sub hq,hq,?_⟩
  rcases j with rfl | rfl <;> simp [Straddles,hu,hv,xu,vy,xu.trans uv,uv.trans vy]

private theorem two (hn : 4 ≤ n) : RankPossible n 2 := by
  apply witness (T := {(a,b)} ∪ {(c,e)}) (K := {(a,c),(a,e),(b,c)})
    (P := {(a,c),(a,e),(b,c)}) (r := fun _ => 0) ({a,b} ∪ {c,e}) hn
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · decide
  · decide
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · simp [Agrees,Same]
    grind
  · intro L s leg dsc sz
    apply joint _ _ _ _ _ _ leg dsc
    · exact sz.trans_lt (by decide)
    · apply conn; simp; grind
    · apply conn; simp; grind
    · decide
    · decide
    · rw [questions_eq _ (by decide +kernel)]; decide +kernel
    · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · intro L s sub ag dsc
    have ab : Forces s L a b := dsc (a,b) (by decide)
    have ce : Forces s L c e := dsc (c,e) (by decide)
    simp [Agrees,Same] at ag
    have ca := must sub ab (by grind) {a,e} (by decide) (by decide)
    have ea := must sub ce (by grind) {c,b,a} (by decide) (by decide)
    have bc := must sub ab (by grind) {a,c,e} (by decide) (by decide)
    simp (config := {decide := true}) [Straddles] at ca ea bc
    simp [Agrees,Same]
    grind

private theorem three (hn : 4 ≤ n) : RankPossible n 3 := by
  apply witness (T := {(a,b),(a,c)} ∪ {(d,e)}) (K := {(a,d),(a,e),(b,c),(b,d)})
    (P := {(a,d),(a,e),(b,c),(b,d),(c,e)}) (r := levels {c} {a,b,d}) ({a,b,c} ∪ {d,e}) hn
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · decide
  · decide
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · simp (config := {decide := true}) [Agrees,Same,levels]
    grind
  · intro L s leg dsc sz
    apply joint _ _ _ _ _ _ leg dsc
    · exact sz.trans_lt (by decide)
    · apply conn; simp; grind
    · apply conn; simp; grind
    · decide
    · decide
    · rw [questions_eq _ (by decide +kernel)]; decide +kernel
    · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · intro L s sub ag dsc
    have ab : Forces s L a b := dsc (a,b) (by decide)
    have ac : Forces s L a c := dsc (a,c) (by decide)
    have de : Forces s L d e := dsc (d,e) (by decide)
    simp (config := {decide := true}) [Agrees,Same,levels] at ag
    have bd := must sub ab.symm (by grind) {b} (by decide) (by decide)
    have ad := must sub ab (by grind) {a} (by decide) (by decide)
    have bc := must sub ac.symm (by grind) {c} (by decide) (by decide)
    have ae := must sub de (by grind) {a,b,c,d} (by decide) (by decide)
    simp (config := {decide := true}) [Straddles] at bd ad bc ae
    simp (config := {decide := true}) [Agrees,Same,levels]
    grind

private theorem four_ties (hn : 4 ≤ n) : RankPossible n 4 := by
  have h : Connected {a,b,c,d,e} {(a,b),(a,c),(a,d),(c,e)} := by
    apply conn
    simp only [forall_mem_insert,mem_singleton,forall_eq]
    grind
  apply witness (T := {(a,b),(a,c),(a,d),(c,e)}) (K := {(a,e),(b,c),(b,d),(d,e)})
    (P := {(a,e),(b,c),(b,d),(d,e)}) (r := fun _ => 0) {a,b,c,d,e} hn
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · decide
  · decide
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · simp [Agrees,Same]
    grind
  · exact fun _ _ _ d _ => connected_of_describes h d
  · intro L s sub ag dsc
    apply agree_tie h (by decide) sub ag dsc
    simp [Agrees,Same]
    grind

private def fiveTargets : Finset Q := {(a,b),(a,c),(a,d),(c,f),(e,f)}

/-- One set of five priors works both with and without the comparison b-d. -/
private theorem five_six (hn : 4 ≤ n) (lo : fiveTargets ⊆ T)
    (hi : T ⊆ insert (b,d) fiveTargets) : RankPossible n T.card := by
  apply witness (T := T)
    (K := {(a,e),(b,c),(b,f),(c,e),(d,e)})
    (P := {(a,e),(b,c),(b,d),(b,f),(c,e),(d,e),(d,f)}) (r := levels {d} {a,e})
    {a,b,c,d,e,f} hn
  · exact hi.trans (by rw [questions_eq _ (by decide +kernel)]; decide +kernel)
  · exact Subset.trans (by rw [questions_eq _ (by decide +kernel)]; decide +kernel)
      (sdiff_subset_sdiff_right _ hi)
  · rfl
  · decide
  · exact (sdiff_subset_sdiff_right _ lo).trans
      (by rw [questions_eq _ (by decide +kernel)]; decide +kernel)
  · intro t ag
    suffices h : Agrees (levels {d} {a,e}) t (insert (b,d) fiveTargets) from fun _ he => h _ (hi he)
    simp (config := {decide := true}) [Agrees,Same,levels,fiveTargets] at ag ⊢
    grind
  · intro L s leg dsc sz
    have h : Describes s L fiveTargets := fun _ he => dsc _ (lo he)
    apply connected_of_describes _ h
    apply conn; simp [fiveTargets]; grind
  · intro L s sub ag dsc
    have ag' : Agrees (levels {d} {a,e}) s fiveTargets := fun _ he => ag _ (lo he)
    have h : Describes s L fiveTargets := fun _ he => dsc _ (lo he)
    have ab : Forces s L a b := h (a,b) (by decide)
    have ac : Forces s L a c := h (a,c) (by decide)
    have ad : Forces s L a d := h (a,d) (by decide)
    have cf : Forces s L c f := h (c,f) (by decide)
    simp (config := {decide := true}) [Agrees,Same,levels,fiveTargets] at ag'
    have bc := must sub cf (by grind) {c} (by decide) (by decide)
    have bf := must sub cf.symm (by grind) {f} (by decide) (by decide)
    have ae := must sub ab (by grind) {a} (by decide) (by decide)
    have ea := must sub ad.symm (by grind) {b,c,d,e,f} (by decide) (by decide)
    have de := must sub ad.symm (by grind) {d} (by decide) (by decide)
    have ce := must sub ac (by grind) {a,e} (by decide) (by decide)
    simp (config := {decide := true}) [Straddles] at bc bf ae ea de ce
    simp (config := {decide := true}) [Agrees,Same,levels]
    grind

private theorem seven (hn : 4 ≤ n) : RankPossible n 7 := by
  have h : Connected {a,b,c,d,e,f} {(a,b),(a,c),(a,d),(b,c),(b,d),(c,e),(d,f)} := by
    apply conn
    simp only [forall_mem_insert,mem_singleton,forall_eq]
    grind
  apply witness (T := {(a,b),(a,c),(a,d),(b,c),(b,d),(c,e),(d,f)})
    (K := {(a,e),(b,f),(c,f),(d,e),(e,f)})
    (P := {(a,e),(b,f),(c,f),(d,e),(e,f)}) (r := fun _ => 0) {a,b,c,d,e,f} hn
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · decide
  · decide
  · rw [questions_eq _ (by decide +kernel)]; decide +kernel
  · simp [Agrees,Same]
    grind
  · exact fun _ _ _ d _ => connected_of_describes h d
  · intro L s sub ag dsc
    apply agree_tie h (by decide) sub ag dsc
    simp [Agrees,Same]
    grind

end Four

/-- For each target count from two through seven, four Entities suffice,
even when competitors may use more than four. -/
theorem four {n k : ℕ} (hn : 4 ≤ n) (lo : 2 ≤ k) (hi : k ≤ 7) : RankPossible n k := by
  have cases : k = 2 ∨ k = 3 ∨ k = 4 ∨ k = 5 ∨ k = 6 ∨ k = 7 := by omega
  rcases cases with rfl | rfl | rfl | rfl | rfl | rfl
  · exact Four.two hn
  · exact Four.three hn
  · exact Four.four_ties hn
  · rw [show 5 = Four.fiveTargets.card by decide]
    exact Four.five_six hn Subset.rfl (subset_insert ..)
  · rw [show 6 = (insert (Four.b,Four.d) Four.fiveTargets).card by decide]
    exact Four.five_six hn (subset_insert ..) Subset.rfl
  · exact Four.seven hn

end Reverse
