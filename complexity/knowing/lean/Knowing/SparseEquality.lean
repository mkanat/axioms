import Knowing.CertifiedLabel
import Knowing.ProbeClass

/-! # Logarithmic adaptive access to a sparse set implies NP = coNP for hard problems -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

open Computability ComplexityTheory Probes

/-- No effectiveness condition is imposed on the hidden sets, and the
same address may be visited more than once on a computation path. -/
def LogProbes (D : Word → Bool) : Prop :=
  ∃ q, E unary q ∧ (∃ c, ∀ n, q n ≤ c * logWidth n) ∧
    ∃ ask : Processor, Point raw ask ∧ ∃ post : Output, Point raw post ∧
    ∃ a : ℕ → Addresses, Sized unary (fun n => (a n).card) ∧
      ∀ x : Word, D x = post x (transcript (Probes.lookup (a x.length)) ask x (q x.length))

variable {D : Word → Bool}

theorem via_log {q k : ℕ → ℕ} (h : Via D q k) (count : E unary q) (names : Sized unary k)
    (few : ∃ c, ∀ n, q n ≤ c * logWidth n) : LogProbes D := by
  obtain ⟨ask,questions,post,last,a,num,_,answers⟩ := h
  exact ⟨q,count,few,ask,questions,post,last,a,names.le num,answers⟩

set_option maxHeartbeats 600000 in
theorem lists (sparse : LogProbes D)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    CertifiedLists true := by
  obtain ⟨q,count,⟨c,few⟩,ask,questions,post,last,a,light,answers⟩ := sparse
  intro V e T U _ _ _ _ keys s v f valid read
  obtain ⟨make,fast,correct,b,sz,bound⟩ := RoundProof.compile keys s valid read hard
  obtain ⟨d,r,w,m,nr,nw,nm,small,sw,params⟩ := fit sz few light
  let j (i) := (⟨i,r i⟩ : widthArg V)
  have repr : E e (fun i => widthInput e (j i)) := ((input e).pair nr).write
  let t := fun i => lengthFor e (j i)
  have nt : E e t := need_cost repr.length
  let B := Fast.Columns T r
  let A := fun x : Sigma B => Input (r x.1) (t x.1) (alphabet (t x.1))
  let word := fun x : Sigma B => fun y : A x => make ⟨j x.1,x.2,y⟩
  have src : Point (extra e B) word :=
    fast.pull (fun y : Sigma A => ⟨j y.1.1,y.1.2,y.2⟩)
      (((repr.up B).up A).pair (((inner e B).up A).pair (inner _ _))).write
  have drop := eliminate d (nr.up B) (nt.up B) (nw.up B) (nm.up B)
    ((nw.pow_two sw).up B).bound questions last count answers src (b:=fun x => b (j x.1))
    (fun x y => bound (j x.1) (x.2,y)) (fun x => params x.1)
  apply Fast.Excludes.list (r:=r) _ keys nr (nr.masks small)
  apply drop.weaken (fun _ _ => trivial)
  rintro ⟨i,col⟩ l ⟨⟨maps,seed⟩,bad⟩ y unique same
  apply bad
  change l = Hash.value col y at same
  rw [same]
  exact unique_label col maps seed unique (correct (j i) (col,maps,seed))

theorem collapse (sparse : LogProbes D)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    NP = coNP :=
  CertifiedLists.target (lists sparse hard)

theorem sat (sparse : LogProbes FormulaSAT.sat) : NP = coNP :=
  collapse sparse (Tape.formula.complete.2 _ Book.complete.1)

end Knowing.RoundProof
