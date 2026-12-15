import ReasonComputation.Controller

/-! Only finite paths count as completed runs. The finite set of control
locations depends on the interpreter alone, never on its inputs. -/
noncomputable section
namespace ReasonComputation
open ReasonSpace.Paper.Display Turing Turing.PartrecToTM2 StateTransition Relation

abbrev Program := ToPartrec.Code
abbrev World := Board × State

def table (c : Program) := codeSupp c Cont'.halt

def Step (c : Program) (u v : World) :=
  ∃ l ∈ table c, u.2.pc = some l ∧
    Block (tr l) u.1 u.2.localStore u.2.ptr v.1 v.2

def Matches (c : Program) (x : Source) (u : World) :=
  x.l ∈ Finset.insertNone (table c) ∧ Fits u.1 x.stk ∧ u.2 = encode x

variable {c : Program} {x y : Source} {u v : World}

theorem advance (h : Matches c x u) (m : y ∈ TM2.step tr x) :
    ∃ v, Step c u v ∧ History u.1 v.1 ∧ Matches c y v := by
  let : Inhabited Λ' := ⟨trNormal c Cont'.halt⟩
  have mem := TM2.step_supports tr (tr_supports c Cont'.halt) m h.1
  rcases u with ⟨d,z⟩
  obtain ⟨l,s,eq⟩ := h
  change z = _ at eq
  subst z
  rcases x with ⟨_|l',v,w⟩
  · cases m
  simp only [TM2.step,Option.mem_def,Option.some.injEq] at m
  subst y
  obtain ⟨e,t,b⟩ := (block (tr l') v s).1
  obtain ⟨k,g,a⟩ := (block (tr l') v s).2 e t b
  exact ⟨⟨e,t⟩,⟨l',Finset.some_mem_insertNone.mp l,rfl,b⟩,k,mem,g,a⟩

theorem reflect_step (h : Matches c x u) (step : Step c u v) :
    ∃ y, y ∈ TM2.step tr x ∧ History u.1 v.1 ∧ Matches c y v := by
  let : Inhabited Λ' := ⟨trNormal c Cont'.halt⟩
  obtain ⟨l,_,eq,b⟩ := step
  rw [h.2.2] at eq b
  change x.l = some l at eq
  rcases x with ⟨pc,t,w⟩
  change pc = some l at eq
  subst pc
  have m : TM2.stepAux (tr l) t w ∈ TM2.step tr (⟨some l,t,w⟩ : Source) := rfl
  obtain ⟨k,g,a⟩ := (block (tr l) t h.2.1).2 _ _ b
  exact ⟨_,m,k,TM2.step_supports tr (tr_supports c Cont'.halt) m h.1,g,a⟩

theorem forward (h : Matches c x u) (p : Reaches (TM2.step tr) x y) :
    ∃ v, ReflTransGen (Step c) u v ∧ Matches c y v := by
  induction p with
  | refl => exact ⟨_,.refl,h⟩
  | tail _ m ih =>
    obtain ⟨z,t,e⟩ := ih
    obtain ⟨v,b,_,g⟩ := advance e m
    exact ⟨v,t.tail b,g⟩

theorem backward (h : Matches c x u) (p : ReflTransGen (Step c) u v) :
    ∃ y, Reaches (TM2.step tr) x y ∧ History u.1 v.1 ∧ Matches c y v := by
  induction p with
  | refl => exact ⟨_,.refl,.start,h⟩
  | tail _ m ih =>
    obtain ⟨z,t,f,e⟩ := ih
    obtain ⟨y,b,k,g⟩ := reflect_step e m
    exact ⟨y,t.tail b,f.thenDo k,g⟩

theorem progress (h : Matches c x u) (live : u.2.pc ≠ none) :
    ∃ v, Step c u v := by
  rw [h.2.2] at live
  rcases x with ⟨_|l,v,w⟩
  · exact (live rfl).elim
  have m : TM2.stepAux (tr l) v w ∈ TM2.step tr (⟨some l,v,w⟩ : Source) := rfl
  obtain ⟨v,k,_⟩ := advance h m
  exact ⟨v,k⟩

def Start (c : Program) (input : List ℕ) (u : World) :=
  Fits u.1 (init c input).stk ∧ u.2 = encode (init c input)

theorem initial {input} (h : Start c input u) : Matches c (init c input) u :=
  ⟨Finset.some_mem_insertNone.mpr (tr_supports c Cont'.halt).1,h⟩

theorem prepare (c : Program) (input : List ℕ) {d : Board} (zero : d.Has 0) (one : d.Has 1) :
    ∃ u, History d u.1 ∧ Start c input u := by
  obtain ⟨f,h,r⟩ := setup zero one
  obtain ⟨e,k,s⟩ := load r (trList input)
  have g := retain k r
  refine ⟨⟨e,encode (init c input)⟩,h.thenDo k,⟨g,?_⟩,rfl⟩
  rintro (_|_|_|_)
  · exact s
  all_goals exact g.2

def Finishes (c : Program) (u : World) (z : State) :=
  ∃ v, ReflTransGen (Step c) u v ∧ v.2 = z ∧ z.pc = none

theorem execution {input z} (h : Start c input u) :
    Finishes c u z ↔ ∃ output ∈ c.eval input, encode (halt output) = z := by
  constructor
  · rintro ⟨v,p,rfl,done⟩
    obtain ⟨y,m,_,e⟩ := backward (initial h) p
    have endstep : TM2.step tr y = none := by
      rw [e.2.2] at done
      rcases y with ⟨_|l,t,w⟩
      · rfl
      · cases done
    have hy := mem_eval.mpr ⟨m,endstep⟩
    erw [PartrecToTM2.tr_eval,Part.map_eq_map,Part.mem_map_iff] at hy
    obtain ⟨o,a,rfl⟩ := hy
    exact ⟨o,a,e.2.2.symm⟩
  · rintro ⟨o,a,rfl⟩
    have m : halt o ∈ eval (TM2.step tr) (init c input) := by
      erw [PartrecToTM2.tr_eval,Part.map_eq_map,Part.mem_map_iff]
      exact ⟨o,a,rfl⟩
    obtain ⟨v,p,e⟩ := forward (initial h) (mem_eval.mp m).1
    exact ⟨v,p,e.2.2,rfl⟩

end ReasonComputation
