import ReasonProblem.Derivation.Separate

/-! A known rational least upper bound need not give a direct rate.
Every index eventually reports. A uniform bound on when that happens
would turn the universal evaluation relation into a direct program. -/
namespace ReasonProblem.Derivation.Index
open Current Quantity CollectionOrderSyntax Selection Script Simulate Instructions
  Thirds Measure CollectionRatioSyntax MeasureNotation
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def waiting : Search := ⟨each.accepts,each.check⟩

theorem eventually (i : Count) : waiting.Appears i := by
  obtain ⟨y,⟨k,e⟩,_⟩ := total i
  exact ⟨k,(each.gets e).1⟩

def always : waiting.Decision :=
  ⟨fun _ => true,givenAnswer _ true,fun _ _ => rfl,fun i h => (h (eventually i)).elim⟩

theorem right_end : ∀ i, Ratio.one ≤ᵣ finish always.answer i := by
  apply Attach.every (fun i => Ratio.one ≤ᵣ finish always.answer i) (Ratio.none_add Ratio.one).2
  intro i h
  rw [finish,Thirds.extend]
  let a := start always.answer i
  let w := width (next i)
  change Ratio.one ≤ᵣ a +ᵣ w +ᵣ w +ᵣ w
  have u : width i ≤ᵣ w +ᵣ w +ᵣ w := (Ratio.three_parts (Thirds.length i)).2
  exact (h.chain ((Ratio.refl a).add u)).chain ((Ratio.assoc_add a (w +ᵣ w) w).2.chain
    ((Ratio.assoc_add a w w).2.add (Ratio.refl w)))

theorem known : Least waiting.items Name.unitName := by
  refine ⟨waiting.cap,?_⟩
  intro x h _ j
  apply Ratio.close
  intro k
  exact (right_end k).chain ((always.least.2 x h k j).add (fits k))

theorem no_bound {r : Code .num .num} (h : waiting.Bound r) : False := by
  let findOne := search (s := .num) (p := each.accepts) (written r) each.check
  let readOne := each.result.after ((use .num).withOther findOne)
  apply no_single readOne.code
  intro x
  have e : each.accepts x (Selection.find (eval r x) (each.accepts x)) = true :=
    (found (each.accepts x) _ ((waiting.early _ _).mp (h x (eventually x)))).2
  rw [readOne.ok x]
  exact ⟨_,each.retrieves e⟩

theorem no_rate : ¬∃ r, waiting.sequence.CauchyAt r :=
  fun e => let ⟨_,k⟩ := waiting.rate_iff.mp e; no_bound k

theorem no_witness : ¬Nonempty (Sequence.Witness waiting.sequence) :=
  fun e => let ⟨_,k⟩ := waiting.witness_iff.mp e; no_bound k

theorem no_near : ¬∃ r, waiting.sequence.Near r :=
  fun ⟨r,e⟩ => no_rate ⟨r,(Sequence.near_iff waiting.rising r).mp e⟩

end ReasonProblem.Derivation.Index
