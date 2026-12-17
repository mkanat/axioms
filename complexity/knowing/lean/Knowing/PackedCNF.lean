import Knowing.SumTables

/-! # Printing clauses on named variables as standard 3-SAT -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability

abbrev Triple (X : Type) := X × X × X
abbrev Lit (X : Type) := X × Bool
abbrev Clause (X : Type) := Triple (Lit X)
abbrev CNF (X : Type) := Finset (Clause X)

variable {X : Type}

def holds (w : X → Bool) (c : Clause X) :=
  w c.1.1 = c.1.2 ∨ w c.2.1.1 = c.2.1.2 ∨ w c.2.2.1 = c.2.2.2

def models (w : X → Bool) (s : CNF X) :=
  ∀ c ∈ s, holds w c

def it (a : X) (b : Bool) : Clause X := ((a,b),(a,b),(a,b))

theorem unit (w : X → Bool) (a : X) (b : Bool) : holds w (it a b) ↔ w a = b := by
  simp [it,holds]

variable [Code X] [Fintype X]

def numberLit (a : Lit X) : ThreeSATLiteral (Fintype.card X) :=
  ((orderAll X).symm a.1,a.2)

def numberClause (c : Clause X) : ThreeSATClause (Fintype.card X) :=
  (numberLit c.1,numberLit c.2.1,numberLit c.2.2)

def formula (s : CNF X) : ThreeSATInstance :=
  ⟨Fintype.card X,(ordered s).map numberClause⟩

theorem formula_iff (s : CNF X) : (formula s).IsSatisfiable ↔ ∃ w, models w s := by
  simp only [formula,ThreeSATInstance.isSatisfiable_iff,List.forall_mem_map,mem_ordered]
  constructor
  · rintro ⟨w,ok⟩
    exact ⟨w ∘ (orderAll X).symm,ok⟩
  rintro ⟨w,ok⟩
  refine ⟨w ∘ orderAll X,fun c hc => ?_⟩
  simpa only [ThreeSATClause.satisfies_iff,numberClause,numberLit,Function.comp_apply,
    Equiv.apply_symm_apply,holds] using (show holds w c from ok c hc)

section Cost

variable {V : Type} {e : V → Word} {A : V → Type} [∀ i, Code (A i)] [∀ i, Fintype (A i)]
    {s : ∀ i, CNF (A i)}

theorem number_cost (keys : Small e A) {a : ∀ i, Lit (A i)} (h : E e a) :
    E e (fun i => numberLit (a i)) :=
  (keys.indexOf h.fst).pair h.snd

theorem rows_cost (keys : Small e A) (h : E e s) :
    Rows e (fun i => (formula (s i)).clauses) := by
  have x := h.ordered.entry
  let n := fun i => (ordered (s i)).length
  have k : Small (indexed e n) (fun x => A x.1) := keys.sets.ix n
  exact h.ordered.map (f:=fun _ => numberClause)
    ((number_cost k x.fst).pair ((number_cost k x.snd.fst).pair (number_cost k x.snd.snd)))

theorem writeNat {n : V → ℕ} (h : E e n) : E e (fun i => encodeUnaryNat (n i)) :=
  (h.nat.map computableInPolyTime_encodeUnaryNat).word

theorem writeSign {b : V → Bool} (h : E e b) :
    E e (fun i => encodeUnaryNat (cond (b i) 1 0)) := by
  obtain ⟨w,t,ok⟩ := h.bool
  exact ⟨_,Tape.signP t,fun i => by rw [ok]; rfl⟩

theorem print_cost {F : V → ThreeSATInstance} (size : E e (fun i => (F i).numVars))
    (rows : Rows e (fun i => (F i).clauses)) :
    E e (fun i => encodeThreeSAT (F i)) := by
  have c := rows.entry
  let a := (writeNat c.fst.fst.val).concat (writeSign c.fst.snd)
  let b := a.concat (writeNat c.snd.fst.fst.val)
  let d := b.concat (writeSign c.snd.fst.snd)
  let f := (d.concat (writeNat c.snd.snd.fst.val)).concat (writeSign c.snd.snd.snd)
  have body := flat (f:=fun i j =>
    let l := (F i).clauses.get j
    encodeUnaryNat l.1.1.val ++ encodeUnaryNat (cond l.1.2 1 0) ++
      encodeUnaryNat l.2.1.1.val ++ encodeUnaryNat (cond l.2.1.2 1 0) ++
      encodeUnaryNat l.2.2.1.val ++ encodeUnaryNat (cond l.2.2.2 1 0)) rows.size f
  apply ((writeNat size).concat body).congr
  intro i
  have h (P : Type) (f : P → Word) (l : List P) :
      l.map f = List.ofFn (fun j => f (l.get j)) := by
    simpa only [List.map_ofFn,Function.comp_def] using
      congrArg (List.map f) (List.ofFn_get l).symm
  rw [encodeThreeSAT_def,List.flatMap_def,h]

theorem explicit (keys : Small e A) (h : E e s) :
    E e (fun i => encodeThreeSAT (formula (s i))) :=
  print_cost (F:=fun i => formula (s i)) keys.card (rows_cost keys h)

end Cost

end Knowing.SATBits
