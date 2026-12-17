import Knowing.CoreInspections
import Knowing.ProofThreshold

/-! # The width and length of a two-premise refutation of the routed formula -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

open PrefixProof RowSearch
variable {X Y V : Type} [DecidableEq X] [DecidableEq Y]
    {G : Board X Y} {w : ℕ} {desk : Desk G w}
    {H pool : Finset (PrefixProof.Clause V)} (m : Display desk V)

def Visible (c : PrefixProof.Clause V) (f : Y → Setting) :=
  (reads m c).card ≤ w ∨ ∀ p, TrueAt (m.eval f p) c

theorem impossible (inputs : ∀ c ∈ H, LocalInput m c)
    (size : ∀ c ∈ H, (reads m c).card ≤ w) (proof : ByTwo H pool ∅)
    {f : Y → Setting} (all : ∀ c ∈ pool, Visible m c f) : False := by
  have pass {c} (d : ByTwo H pool c) : Passed m f c := by
    induction d with
    | input h => exact ⟨_,size _ h,inputs _ h f⟩
    | step _ _ hc sound a b =>
      rcases all _ hc with short|free
      · exact pass_step m a b sound short
      · exact ⟨∅,by simp,fun _ p _ _ => free p⟩
  obtain ⟨S,small,claim⟩ := pass proof
  obtain ⟨p,h⟩ := desk.opening
  obtain ⟨q,r,_⟩ := h.extend (empty_subset S) (by omega)
  simpa only [TrueAt,notMem_empty,false_and,exists_false] using claim S q r Subset.rfl

theorem large_width (inputs : ∀ c ∈ H, LocalInput m c)
    (size : ∀ c ∈ H, (reads m c).card ≤ w) (proof : ByTwo H pool ∅) :
    ∃ c ∈ pool, w < c.card := by
  by_contra! small
  exact impossible m inputs size proof (f := fun _ => (false,false))
    (fun c hc => .inl ((reads_le m c).trans (small _ hc)))

variable [Fintype Y]

private theorem prob_miss (a : Setting) : chance (fun b => b ≠ a) = 3/4 := by
  have eq : (univ.filter fun b => b ≠ a) = univ.erase a := by ext; simp
  rw [chance,Advice.count_card,eq,card_erase_of_mem (mem_univ a),card_univ]
  norm_num [Setting,Fintype.card_prod]

omit [DecidableEq X] in
theorem unseen (c : PrefixProof.Clause V) :
    chance (fun f => ¬ Visible m c f) ≤ (3/4:ℝ)^w := by
  by_cases small : (reads m c).card ≤ w
  · simp [Visible,small,chance,Advice.count]
    positivity
  have pick (y) : ∃ a : Setting, ∀ f, ¬ Visible m c f → y ∈ reads m c → f y ≠ a := by
    by_cases hy : y ∈ reads m c
    · obtain ⟨l,hl,e⟩ := mem_biUnion.mp hy
      obtain ⟨a,good⟩ := m.hit _ _ e l.2
      exact ⟨a,fun f bad _ eq => bad (.inr (fun p => ⟨l,hl,good f p eq⟩))⟩
    · exact ⟨(false,false),fun _ _ h => (hy h).elim⟩
  choose a miss using pick
  apply (chance_mono (show ∀ f, ¬ Visible m c f → ∀ y ∈ reads m c, f y ≠ a y from
    fun f bad y => miss y f bad)).trans
  rw [chance_on _ (fun y b => b ≠ a y)]
  simp only [prob_miss,prod_const]
  exact pow_le_pow_of_le_one (by norm_num) (by norm_num) (not_le.mp small).le

theorem many_lines (inputs : ∀ c ∈ H, LocalInput m c)
    (size : ∀ c ∈ H, (reads m c).card ≤ w) (proof : ByTwo H pool ∅) :
    1 ≤ pool.card * (3/4:ℝ)^w := by
  by_contra! small
  have bound := chance_bound pool (fun c f => ¬ Visible m c f) (fun c _ => unseen m c)
  have zero : chance (fun _ : Y → Setting => False) = 0 := by simp [chance,Advice.count]
  obtain ⟨f,h,_⟩ := avoid _ _ (show chance (fun f => ∃ c ∈ pool, ¬ Visible m c f) +
      chance (fun _ : Y → Setting => False) < 1 by rw [zero,add_zero]; exact bound.trans_lt small)
  exact impossible m inputs size proof (f := f) (fun c hc => Classical.byContradiction fun bad => h ⟨c,hc,bad⟩)

theorem refutation_cost {a : ℕ} (inputs : ∀ c ∈ H, LocalInput m c)
    (triples : ∀ c ∈ H, c.card ≤ 3) (space : 3 ≤ w) (exponent : 3*a < w)
    (proof : ByTwo H pool ∅) :
    (∃ c ∈ pool, w < c.card) ∧ 2^a < pool.card := by
  have size (c) (hc : c ∈ H) := (reads_le m c).trans ((triples c hc).trans space)
  refine ⟨large_width m inputs size proof,?_⟩
  by_contra! tiny
  exact (threshold exponent tiny).not_ge (many_lines m inputs size proof)

end Knowing.CoreGap
