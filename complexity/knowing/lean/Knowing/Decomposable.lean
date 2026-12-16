import Knowing.Extract

/-!
# A central binomial lower bound for decomposable negation normal form

At AND, the children of a DNNF mention disjoint sets of input variables.
This ensures that erasing negatives yields the upward closure, and that
no accepting trace needs a repeated row on a permutation input.
-/

namespace Knowing.Split
open Matching Finset
variable {V : Type} [DecidableEq V]

def Form.support : Form V → Finset (V × V)
  | .const _ => ∅
  | .pos i j | .neg i j => {(i,j)}
  | .both a b | .either a b => a.support ∪ b.support

def Form.decomposable : Form V → Prop
  | .const _ | .pos _ _ | .neg _ _ => True
  | .both a b => Disjoint a.support b.support ∧ a.decomposable ∧ b.decomposable
  | .either a b => a.decomposable ∧ b.decomposable

theorem Form.agrees (a : Form V) {g h : Graph V}
    (eq : ∀ e ∈ a.support, g e.1 e.2 ↔ h e.1 e.2) :
    a.holds false g ↔ a.holds false h := by
  induction a with
  | const => rfl
  | pos i j => exact eq (i,j) (mem_singleton_self _)
  | neg i j => exact or_congr Iff.rfl (not_congr (eq (i,j) (mem_singleton_self _)))
  | both a b l r =>
    exact and_congr (l (fun e he => eq e (mem_union_left _ he)))
      (r (fun e he => eq e (mem_union_right _ he)))
  | either a b l r =>
    exact or_congr (l (fun e he => eq e (mem_union_left _ he)))
      (r (fun e he => eq e (mem_union_right _ he)))

theorem upward {a : Form V} (dec : a.decomposable) {g : Graph V} (ok : a.holds true g) :
    ∃ h : Graph V, (∀ i j, h i j → g i j) ∧ a.holds false h := by
  induction a with
  | const | pos => exact ⟨g,fun _ _ h => h,ok⟩
  | neg => exact ⟨fun _ _ => False,fun _ _ h => h.elim,Or.inr id⟩
  | either a b l r =>
    rcases ok with ha | hb
    · obtain ⟨h,sub,p⟩ := l dec.1 ha
      exact ⟨h,sub,Or.inl p⟩
    · obtain ⟨h,sub,p⟩ := r dec.2 hb
      exact ⟨h,sub,Or.inr p⟩
  | both a b l r =>
    obtain ⟨dis,da,db⟩ := dec
    obtain ⟨u,su,pu⟩ := l da ok.1
    obtain ⟨v,sv,pv⟩ := r db ok.2
    let h : Graph V := fun i j => if (i,j) ∈ a.support then u i j else v i j
    have sub (i j) : h i j → g i j := by
      unfold h
      split
      · exact su i j
      · exact sv i j
    refine ⟨h,sub,(a.agrees ?_).mp pu,(b.agrees ?_).mp pv⟩
    · rintro ⟨i,j⟩ he
      simp [h,he]
    · rintro ⟨i,j⟩ he
      have ne := Finset.disjoint_right.mp dis he
      simp [h,ne]

def matrix (σ : Equiv.Perm V) : Graph V := fun i j => σ i = j

theorem decomposable_trace (σ : Equiv.Perm V) {a : Form V} (dec : a.decomposable)
    (ok : a.holds false (matrix σ)) :
    ∃ S, Trace true σ ∅ ∅ a S ∧ ∀ i ∈ S, (i,σ i) ∈ a.support := by
  induction a with
  | const b =>
    change b = true at ok
    subst b
    exact ⟨∅,.const,by simp⟩
  | pos i j =>
    change σ i = j at ok
    subst j
    exact ⟨{i},.pos _,by simp [Form.support]⟩
  | neg i j => exact ⟨∅,.neg i j (Or.inl rfl),by simp⟩
  | either a b l r =>
    rcases ok with ha | hb
    · obtain ⟨S,tr,sub⟩ := l dec.1 ha
      exact ⟨S,.left tr,fun i hi => mem_union_left _ (sub i hi)⟩
    · obtain ⟨S,tr,sub⟩ := r dec.2 hb
      exact ⟨S,.right tr,fun i hi => mem_union_right _ (sub i hi)⟩
  | both a b l r =>
    obtain ⟨dis,da,db⟩ := dec
    obtain ⟨S,s,hs⟩ := l da ok.1
    obtain ⟨T,t,ht⟩ := r db ok.2
    have cross : S ∩ T ⊆ ∅ := by
      intro i hi
      obtain ⟨h₁,h₂⟩ := mem_inter.mp hi
      exact (disjoint_left.mp dis (hs i h₁) (ht i h₂)).elim
    refine ⟨_,.both s t cross,?_⟩
    intro i hi
    rcases mem_union.mp hi with hi | hi
    · exact mem_union_left _ (hs i hi)
    · exact mem_union_right _ (ht i hi)

theorem dnnf [Fintype V] (hn : 2 ≤ Fintype.card V) {a : Form V}
    (dec : a.decomposable) (correct : ∀ g, a.holds false g ↔ perfect g) :
    (Fintype.card V).choose (Fintype.card V / 2) ≤ a.pairs.card := by
  have sound (g) (ha : a.holds true g) : perfect g := by
    obtain ⟨u,sub,hu⟩ := upward dec ha
    obtain ⟨π,hπ⟩ := (correct u).mp hu
    exact ⟨π,fun i => sub i _ (hπ i)⟩
  have all (σ) : Light true a 0 0 σ := by
    obtain ⟨S,tr,_⟩ := decomposable_trace σ dec ((correct _).mpr ⟨σ,fun _ => rfl⟩)
    exact ⟨∅,∅,S,tr,le_rfl,le_rfl,by simp⟩
  have bound := disjoint_cover (F := fun i : a.pairs => atGate true i.val)
    (fun i => gate_sound _ _) (fun σ => (all σ).assigned hn sound)
  rw [Fintype.card_coe] at bound
  exact bound

end Knowing.Split
