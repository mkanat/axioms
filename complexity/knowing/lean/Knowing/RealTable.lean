import Knowing.RealPull

/-! # A real circuit lower bound for exact or randomized CLIQUE -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Matching Cslib.Circuits.Monotone.RealWPluck
variable {n k l s t : ℕ} {p q : ℝ}

def realTest (s : ℕ) (f : Signal (Graph (Fin n))) :=
  ∃ r t : ℕ, t ≤ s ∧ ∃ a : Fin r → Signal (Graph (Fin n)), (∀ i, a i ∈ inputs _) ∧
    ∃ C : MonotoneRealCircuit 2 r t, ∃ τ : ℝ,
      ∀ G, f G ↔ τ ≤ C.eval (univ.filter (fun i => a i G))

def solvesReal (n k s : ℕ) (p q : ℝ) :=
  ∃ R : Strategy n, (∀ z, realTest s (R.val z)) ∧
    ∀ G, simple G → (clique k G → p ≤ acceptance R G) ∧
      (¬clique k G → acceptance R G ≤ q)

set_option maxHeartbeats 700000 in
theorem single_graph (big : 10 ≤ l) (role : needed l ≤ k)
    (room : space l 1 ≤ n-k) (fit : k ≤ n) :
    embeds n k (bits (hrN 2 l)) (Hard l) := by
  obtain ⟨r,w,g,ok⟩ := projection big (by decide : 0 < 1) role room fit
  refine ⟨fun x => r (fun _ => x),?_,fun x => g (fun _ => x),?_⟩
  · intro f hf
    rcases w f hf with ⟨p,h⟩ | ⟨i,a,ha,h⟩
    · exact .inl ⟨p,funext fun x => congrFun h (fun _ => x)⟩
    rw [show f ∘ (fun x => r (fun _ => x)) = a from funext fun x => congrFun h (fun _ => x)]
    exact ha
  intro x
  exact (ok (fun _ => x)).trans ⟨fun ⟨_,h⟩ => h,fun h => ⟨(0,0),h⟩⟩

theorem real_advantage (big : 10 ≤ l) {f : Signal (Graph (Fin n))} (test : realTest s f)
    {r : Table l → Graph (Fin n)} (proj : project (bits (hrN 2 l)) (inputs _) r) :
    (positive l).ev (fun x => ind (f (r x))) - (negative l).ev (fun x => ind (f (r x))) ≤
      ((s:ℝ)+1) * ((4:ℝ)^l)⁻¹ := by
  obtain ⟨d,t,le,a,inp,C,τ,run⟩ := test
  obtain ⟨z,eq⟩ := Rewire.realize (fun i => a i ∘ r) (fun i => proj _ (inp i))
  let D := Rewire.pull C z
  let g (x : Table l) := τ ≤ D.eval x
  have same (x : Table l) : f (r x) ↔ g x := by
    unfold g D
    rw [Rewire.equal,eq]
    exact run _
  simp_rw [same]
  have bound : (t:ℝ)*((4:ℝ)^l)⁻¹ ≤ (s:ℝ)*((4:ℝ)^l)⁻¹ := by gcongr
  have e : (positive l).ev (fun x => ind (g x)) - (noise l).ev (fun x => ind (g x)) ≤
      (s:ℝ)*((4:ℝ)^l)⁻¹ := (real_gap big D τ).trans bound
  linarith only [e,clean_gap (g:=g) big]

set_option maxHeartbeats 800000 in
theorem cost_real_random (big : 10 ≤ l) (role : needed l ≤ k)
    (room : space l 1 ≤ n-k) (fit : k ≤ n) (solve : solvesReal n k s p q) :
    (p-q) * (4:ℝ)^l ≤ s+1 := by
  obtain ⟨r,w,g,ok⟩ := single_graph big role room fit
  obtain ⟨R,test,win⟩ := solve
  let v := fun x => acceptance R (r x)
  have yes : p ≤ (positive l).ev v :=
    Draw.lower _ fun z => (win _ (g ((positive l).val z))).1 ((ok _).mpr (yes_table (l:=l) big z))
  have no : (negative l).ev v ≤ q :=
    Draw.upper _ fun z => (win _ (g ((negative l).val z))).2 (mt (ok _).mp (no_table (l:=l) z))
  rw [← le_div_iff₀ (by positivity),div_eq_mul_inv]
  apply (sub_le_sub yes no).trans
  unfold v acceptance
  let funs := fun x (f : Signal (Graph (Fin n))) => ind (f (r x))
  change (positive l).ev (fun x => R.ev (funs x)) - (negative l).ev (fun x => R.ev (funs x)) ≤ _
  rw [Draw.commute (positive l) R funs,Draw.commute (negative l) R funs,← Draw.sub]
  exact Draw.upper _ fun z => real_advantage big (test z) w

end Knowing.Packing.Split
