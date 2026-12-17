import ReasonProblem.Possibility.Selection

/-! Infinite reasoning. The exact extra condition on finite satisfiability
is a fixed allowance for each possible use of Stability. -/
namespace ReasonProblem.Possibility
open ReasonSpace.Paper Completions Evidence Selection
variable {J T : Type} [Fintype J] {D : T → Laws J → Prop}

/-- Applied to a permissible question. In a tie or a preference for the
second alternative there is no obligation for this direction. -/
def By (r : Weak J) (q : Question J) (n : ℕ) :=
  ¬r q.p q.y q.x → ∃ k, 0 < k ∧ k ≤ n ∧ Ask q.p q.x (mix q.p q.y k) ∧
    ¬r q.p (mix q.p q.y k) q.x

theorem has_bound (t : Laws J) : ∃ b : Question J → ℕ, ∀ q, By t.r q (b q) := by
  have h (q : Question J) : ∃ n, By t.r q n := by
    by_cases u : t.r q.p q.y q.x
    · exact ⟨0,fun e => (e u).elim⟩
    obtain ⟨k,p,a,c⟩ := t.stable q.ok u
    exact ⟨k,fun _ => ⟨k,p,le_rfl,a,c⟩⟩
  exact Classical.axiomOfChoice h

def requests (D : T → Laws J → Prop) (b : Question J → ℕ) :
    T ⊕ Question J → Laws J → Prop :=
  Sum.elim D fun q t => By t.r q (b q)

def BoundedFit (D : T → Laws J → Prop) :=
  ∃ b, Fits (requests D b) (fun _ => True)

private noncomputable def probes (q : Question J) (n : ℕ) : List (Triple J) :=
  (q.p,q.y,q.x) :: (List.range (n+1)).map fun k => (q.p,mix q.p q.y k,q.x)

theorem passes {r : Weak J} {b : Question J → ℕ}
    (h : Approximates (requests D b) r) (q : Question J) : By r q (b q) := by
  obtain ⟨t,d,e⟩ := h [.inr q] (probes q (b q))
  have bound : By t.r q (b q) := d (.inr q) (by simp)
  intro no
  obtain ⟨k,p,g,a,u⟩ := bound (mt (e _ List.mem_cons_self).mpr no)
  refine ⟨k,p,g,a,mt (e (q.p,mix q.p q.y k,q.x) ?_).mp u⟩
  exact List.mem_cons_of_mem _ (List.mem_map.mpr ⟨k,List.mem_range.mpr (by omega),rfl⟩)

theorem realizes {r : Weak J} {b : Question J → ℕ}
    (h : Approximates (requests D b) r) : Stable r := by
  intro a x y ok no
  obtain ⟨k,p,_,g,u⟩ := passes h ⟨a,x,y,ok⟩ no
  exact ⟨k,p,g,u⟩

private def record (qs : List (Question J)) : List (Triple J) :=
  qs.flatMap fun q => [(q.p,q.x,q.y),(q.p,q.y,q.x)]

theorem meet_demand {t : Laws J} {b : Question J → ℕ}
    (h : Approximates (requests D b) t.r) (d : T)
    (e : Observable answer (fun s => ¬D d s)) : D d t := by
  by_contra fail
  obtain ⟨qs,w⟩ := e t fail
  obtain ⟨u,v,p⟩ := h [.inl d] (record qs)
  refine w u ?_ (v (.inl d) (by simp))
  intro q m
  exact Prod.ext
    (propext (p (q.p,q.x,q.y) (List.mem_flatMap.mpr ⟨q,m,by simp⟩)))
    (propext (p (q.p,q.y,q.x) (List.mem_flatMap.mpr ⟨q,m,by simp⟩)))

/-- A fixed allowance can be retained in the final system, even when
no single number bounds the allowances on all questions. -/
theorem fixed_bounds (finite_failure : ∀ d, Observable answer (fun s => ¬D d s))
    (b : Question J → ℕ) :
    (∃ s : Laws J, (∀ d, D d s) ∧ ∀ q, By s.r q (b q)) ↔
      Fits (requests D b) (fun _ => True) := by
  constructor
  · rintro ⟨t,h,k⟩ ds
    refine ⟨t,trivial,?_⟩
    rintro (d|q) _
    · exact h d
    exact k q
  intro fit
  obtain ⟨s,r,e,g⟩ := Selection.select fit
  obtain ⟨t,rfl⟩ := e.complete_iff.mpr (realizes g)
  exact ⟨t,fun d => meet_demand g d (finite_failure d),passes g⟩

theorem consistent_iff (finite_failure : ∀ d, Observable answer (fun s => ¬D d s)) :
    (∃ t : Laws J, ∀ d, D d t) ↔ BoundedFit D := by
  constructor
  · rintro ⟨t,h⟩
    obtain ⟨b,g⟩ := has_bound t
    exact ⟨b,(fixed_bounds finite_failure b).mp ⟨t,h,g⟩⟩
  rintro ⟨b,fit⟩
  obtain ⟨t,h,_⟩ := (fixed_bounds finite_failure b).mpr fit
  exact ⟨t,h⟩

end ReasonProblem.Possibility
