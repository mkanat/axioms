import Knowing.Trace

/-! # Finding a balanced triple along any accepting trace -/

namespace Knowing.Split
open Matching Finset
variable {V : Type} [Fintype V] [DecidableEq V] {r : Bool} {σ : Equiv.Perm V}
  {K S T D : Finset V} {Z : Finset (V × V)} {a b : Form V}

def paint (S T : Finset V) (i : V) : Fin 3 := if i ∈ S then 0 else if i ∈ T then 1 else 2

theorem paint_balanced (big : Fintype.card V / 2 < (S ∪ T).card)
    (smallS : S.card ≤ Fintype.card V / 2) (smallT : T.card ≤ Fintype.card V / 2) :
    Balanced (paint S T) := by
  intro t
  rw [count, Fintype.card_subtype]
  fin_cases t
  · have sub : univ.filter (fun i => paint S T i = 0) ⊆ S := by
      intro i hi
      have h := (mem_filter.mp hi).2
      unfold paint at h
      split at h
      · assumption
      · split at h <;> contradiction
    exact le_trans (card_le_card sub) (by omega)
  · have sub : univ.filter (fun i => paint S T i = 1) ⊆ T := by
      intro i hi
      have h := (mem_filter.mp hi).2
      unfold paint at h
      split at h
      · contradiction
      · split at h
        · assumption
        · contradiction
    exact le_trans (card_le_card sub) (by omega)
  · have sub : univ.filter (fun i => paint S T i = 2) ⊆ (S ∪ T)ᶜ := by
      intro i hi
      have h := (mem_filter.mp hi).2
      unfold paint at h
      rw [mem_compl,mem_union]
      split at h
      · contradiction
      · split at h
        · contradiction
        · tauto
    refine le_trans (card_le_card sub) ?_
    rw [card_compl]
    omega

omit [Fintype V] in
private theorem junction (l : Trace r σ D Z a S) (h : Trace r σ D Z b T)
    (both : S ∩ T ⊆ D) (ctx : Context r σ K Z (.both a b))
    (outside : (S ∪ T) ∩ K ⊆ D) :
    Tests.forces ⟨paint S T,D,Z⟩ σ (atGate r (a,b)) := by
  intro t g hp hz
  change ∀ i, (paint S T i = t ∨ i ∈ D) → g i (σ i) at hp
  fin_cases t
  · apply l.force g _ hz
    exact fun i hi => hp i (Or.inl (by simp [paint,hi]))
  · apply h.force g _ hz
    intro i hi
    by_cases hs : i ∈ S
    · exact hp i (Or.inr (both (mem_inter.mpr ⟨hs,hi⟩)))
    · exact hp i (Or.inl (by simp [paint,hs,hi]))
  · change a.holds r g → b.holds r g → perfect g
    intro ha hb
    apply ctx g _ hz ⟨ha,hb⟩
    intro i hi
    by_cases hm : i ∈ S ∪ T
    · exact hp i (Or.inr (outside (mem_inter.mpr ⟨hm,hi⟩)))
    · rw [mem_union,not_or] at hm
      exact hp i (Or.inl (by simp [paint,hm.1,hm.2]))

omit [Fintype V] in
private theorem extend_left (ctx : Context r σ K Z (.both a b)) (h : Trace r σ D Z b T) :
    Context r σ (T ∪ K) Z a := by
  intro g hp hz ha
  exact ctx g (fun i hi => hp _ (mem_union_right _ hi)) hz
    ⟨ha,h.force g (fun i hi => hp _ (mem_union_left _ hi)) hz⟩

omit [Fintype V] in
private theorem extend_right (ctx : Context r σ K Z (.both a b)) (l : Trace r σ D Z a S) :
    Context r σ (S ∪ K) Z b := by
  intro g hp hz hb
  exact ctx g (fun i hi => hp _ (mem_union_right _ hi)) hz
    ⟨l.force g (fun i hi => hp _ (mem_union_left _ hi)) hz,hb⟩

theorem Trace.extract (tr : Trace r σ D Z a S) {d w : ℕ} (hd : D.card ≤ d) (hw : Z.card ≤ w)
    (legal : ∀ i, (i,σ i) ∉ Z) (hn : 2 ≤ Fintype.card V)
    (big : Fintype.card V / 2 < S.card)
    (ctx : Context r σ K Z a) (outside : S ∩ K ⊆ D) :
    ∃ p ∈ a.pairs, ∃ s, Explains (atGate r p) d w σ s := by
  induction tr generalizing K with
  | const | neg => simp at big
  | pos =>
    rw [card_singleton] at big
    omega
  | left l ih =>
    obtain ⟨p,hp,ok⟩ := ih big (fun g h z e => ctx g h z (Or.inl e)) outside
    exact ⟨p,mem_union_left _ hp,ok⟩
  | right h ih =>
    obtain ⟨p,hp,ok⟩ := ih big (fun g k z e => ctx g k z (Or.inr e)) outside
    exact ⟨p,mem_union_right _ hp,ok⟩
  | @both a b S T l h both ihl ihr =>
    by_cases hs : Fintype.card V / 2 < S.card
    · have out : S ∩ (T ∪ K) ⊆ D := by
        intro i hi
        obtain ⟨hi,hj⟩ := mem_inter.mp hi
        rcases mem_union.mp hj with hj | hj
        · exact both (mem_inter.mpr ⟨hi,hj⟩)
        · exact outside (mem_inter.mpr ⟨mem_union_left _ hi,hj⟩)
      obtain ⟨p,hp,ok⟩ := ihl hs (extend_left ctx h) out
      exact ⟨p,mem_insert_of_mem (mem_union_left _ hp),ok⟩
    by_cases ht : Fintype.card V / 2 < T.card
    · have out : T ∩ (S ∪ K) ⊆ D := by
        intro i hi
        obtain ⟨hi,hj⟩ := mem_inter.mp hi
        rcases mem_union.mp hj with hj | hj
        · exact both (mem_inter.mpr ⟨hj,hi⟩)
        · exact outside (mem_inter.mpr ⟨mem_union_right _ hi,hj⟩)
      obtain ⟨p,hp,ok⟩ := ihr ht (extend_right ctx l) out
      exact ⟨p,mem_insert_of_mem (mem_union_right _ hp),ok⟩
    exact ⟨(a,b),mem_insert_self _ _,⟨paint S T,D,Z⟩,paint_balanced big
      (le_of_not_gt hs) (le_of_not_gt ht),hd,hw,legal,junction l h both ctx outside⟩

def Light (r : Bool) (a : Form V) (d w : ℕ) (σ : Equiv.Perm V) :=
  ∃ D Z S, Trace r σ D Z a S ∧ D.card ≤ d ∧ Z.card ≤ w ∧ ∀ i, (i,σ i) ∉ Z

theorem Light.assigned {d w : ℕ} (h : Light r a d w σ) (hn : 2 ≤ Fintype.card V)
    (correct : ∀ g, a.holds r g → perfect g) :
    ∃ i : a.pairs, ∃ s, Explains (atGate r i.val) d w σ s := by
  obtain ⟨D,Z,S,tr,hd,hw,legal⟩ := h
  have ctx : Context r σ ∅ Z a := Context.empty correct
  have hs := tr.covers ctx legal
  rw [union_empty] at hs
  have big : Fintype.card V / 2 < S.card := by rw [hs,card_univ]; omega
  obtain ⟨p,hp,ok⟩ := tr.extract hd hw legal hn big ctx (by simp)
  exact ⟨⟨p,hp⟩,ok⟩

end Knowing.Split
