import ReasonProblem.Recognition.Descriptions

/-! The same list of instructions can be evaluated with finite
rational arithmetic before we use it to form any Collections. -/
namespace ReasonProblem.Recognition.Description
open ReasonSpace ReasonSpace.Paper FiniteRecord
noncomputable section
variable {n : ℕ} {J X Y : Type} [Fintype J]

theorem pushed (f : X → Y) (l : List X) (i : ℕ) (d : X) :
    f (l.getD i d) = (l.map f).getD i (f d) := by
  by_cases h : i < l.length
  · have k : i < (l.map f).length := by simpa
    simp [List.getD,List.getElem?_eq_getElem h,List.getElem?_eq_getElem k]
  have k : (l.map f).length ≤ i := by simpa using not_lt.mp h
  simp [List.getD,List.getElem?_eq_none k,List.getElem?_eq_none (not_lt.mp h)]

theorem preserve (f : X → Y) (d : X) (p : Fin n → X)
    (g : X → X → X) (h : Y → Y → Y) (same : ∀ u v, f (g u v) = h (f u) (f v))
    (w : Steps n) :
    f (read d p g w) = read (f d) (fun i => f (p i)) h w := by
  have one (l : List X) (m : Option (Fin n)) :
      (act d p g l m).map f = act (f d) (fun i => f (p i)) h (l.map f) m := by
    cases m <;> simp [act,same]
  have all (l : List X) : (w.foldl (act d p g) l).map f =
      w.foldl (act (f d) (fun i => f (p i)) h) (l.map f) := by
    induction w generalizing l with
    | nil => rfl
    | cons m w ih => rw [List.foldl_cons,ih,one,List.foldl_cons]
  unfold read
  rw [pushed f,all,List.map_nil]

def label (i : Fin n) : Shares n := fun j => if i = j then (1,0) else (0,0)

theorem label_ok : Primrec (label (n := n)) := by
  apply Primrec.fin_curry.mpr
  apply Primrec₂.mk
  exact Primrec.ite (Primrec.eq.comp Primrec.fst Primrec.snd) (Primrec.const _) (Primrec.const _)

variable (e : J ≃ Fin n) (a : J)

omit [Fintype J] in
theorem single (i : Fin n) : unpack e (label i) = weights (Term.point (e.symm i)) := by
  classical
  funext j
  change weight (label i (e j)) = atom (e.symm i) j
  by_cases h : j = e.symm i
  · subst j
    simp [weight,label]
  have k : i ≠ e j := fun t => h (by rw [t,Equiv.symm_apply_apply])
  simp [weight,label,k,Ne.symm h]

omit [Fintype J] in
theorem average (u v : Shares n) :
    unpack e (join u v) = pair (unpack e u) (unpack e v) := by
  funext i
  rw [pair_apply]
  exact average_ok _ _

def shares (i : Fin n) := read (label i) label join

theorem shares_ok (i : Fin n) : Primrec (shares i) := by
  let d := label i
  let L := List (Shares n)
  let A := L × Option (Fin n)
  have step : Primrec (fun z : A => act d label join z.1 z.2) := by
    have u : Primrec (fun z : A => z.1.getD 0 d) :=
      (Primrec.list_getD d).comp Primrec.fst (Primrec.const 0)
    have v : Primrec (fun z : A => z.1.getD 1 d) :=
      (Primrec.list_getD d).comp Primrec.fst (Primrec.const 1)
    have take := Primrec.list_cons.comp (join_computable.comp u v)
      (Primrec.list_tail.comp (Primrec.list_tail.comp Primrec.fst))
    have put : Primrec₂ fun z : A => fun j : Fin n => label j :: z.1 :=
      Primrec₂.mk (Primrec.list_cons.comp (label_ok.comp Primrec.snd)
        (Primrec.fst.comp Primrec.fst))
    exact Primrec.option_casesOn Primrec.snd take put
  have run : Primrec (fun w : Steps n => w.foldl (act d label join) []) :=
    Primrec.list_foldl (h := fun _ (z : A) => act d label join z.1 z.2) Primrec.id (Primrec.const [])
      (Primrec₂.mk (step.comp Primrec.snd))
  exact (Primrec.list_getD d).comp run (Primrec.const 0)

theorem represents (w : Steps n) :
    unpack e (shares (e a) w) = weights (term e a w) := by
  unfold shares term
  rw [preserve _ _ _ _ _ (average e),preserve _ _ _ _ _ value]
  simp only [single,Equiv.symm_apply_apply]

end
end ReasonProblem.Recognition.Description
