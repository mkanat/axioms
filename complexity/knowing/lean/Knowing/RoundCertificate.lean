import Knowing.SeparateSlots

/-! # A short refutation for a protocol with a fixed number of rounds -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

/-- There is one leaf for every sequence of group choices and reply words. -/
def Tree (J Z X : Type) : ℕ → Type
  | 0 => X
  | n+1 => J × Z → Tree J Z X n

variable {I X Y Z H J : Type} {d : ℕ}

instance treeCode [Code J] [Code Z] [Code X] [Fintype J] [Fintype Z] :
    ∀ n, Code (Tree J Z X n)
  | 0 => inferInstanceAs (Code X)
  | n+1 =>
    letI := treeCode n
    inferInstanceAs (Code (J × Z → Tree J Z X n))

structure Protocol (X Y I Z H : Type) where
  query : H → I → X → Y
  advance : H → Z → H
  answer : H → X → Bool

variable [Fintype J] [Fintype I] [Fintype Z]

def rows : ∀ {d : ℕ}, Tree J Z X d → Finset X
  | 0,x => {x}
  | _+1,T => univ.biUnion fun e => rows (T e)

def group (T : J × Z → Tree J Z X d) (j : J) :=
  univ.biUnion fun z => rows (T (j,z))

theorem rows_join (T : J × Z → Tree J Z X d) (j : J) (z : Z) :
    rows (T (j,z)) ⊆ group T j :=
  subset_biUnion_of_mem (fun u => rows (T (j,u))) (mem_univ z)

theorem rows_all (T : J × Z → Tree J Z X d) (j : J) :
    group T j ⊆ rows (d:=d+1) T := by
  intro x hx
  obtain ⟨z,_,hz⟩ := mem_biUnion.mp hx
  exact mem_biUnion.mpr ⟨(j,z),mem_univ _,hz⟩

variable (P : Protocol X Y I Z H)

def Valid (target : X → Bool) : ∀ {d : ℕ}, H → Tree J Z X d → Prop
  | 0,h,x => P.answer h x ≠ target x
  | _+1,h,T =>
    (∀ i, separated (P.query h i) univ (group T)) ∧
    ∀ e, Valid target (P.advance h e.2) (T e)

/-- The protocol only uses the membership bits at its stated slots. -/
def consistent (A : Finset Y) (reply : H → X → Z) :=
  ∀ h x y, (∀ i, P.query h i x ∈ A ↔ P.query h i y ∈ A) → reply h x = reply h y

def run (reply : H → X → Z) : ℕ → H → X → Bool
  | 0,h,x => P.answer h x
  | n+1,h,x => run reply n (P.advance h (reply h x)) x

variable {P} {target : X → Bool} {A : Finset Y} {reply : H → X → Z} {h : H}

theorem live [Nonempty J] [Nonempty Z] (T : Tree J Z X d) : (rows T).Nonempty := by
  induction d with
  | zero => exact singleton_nonempty _
  | succ n ih =>
    let j := Classical.arbitrary J
    let z := Classical.arbitrary Z
    exact (ih (T (j,z))).mono ((rows_join T j z).trans (rows_all T j))

theorem sound [Nonempty J] [Nonempty Z] (honest : consistent P A reply)
    (many : Fintype.card I * A.card < Fintype.card J)
    {T : Tree J Z X d} (ok : Valid P target h T) :
    ∃ x ∈ rows T, run P reply d h x ≠ target x := by
  induction d generalizing h with
  | zero => exact ⟨T,mem_singleton_self _,ok⟩
  | succ n ih =>
    obtain ⟨sep,all⟩ := ok
    obtain ⟨j,fix⟩ := common sep A many
    let z := Classical.arbitrary Z
    obtain ⟨x,hx⟩ := live (T (j,z))
    let u := reply h x
    obtain ⟨y,hy,bad⟩ := ih (all (j,u))
    have incl := rows_join T j u hy
    have same : reply h y = u := honest h y x (fix y incl x (rows_join T j z hx))
    exact ⟨y,rows_all T j incl,by rw [run,same]; exact bad⟩

end Knowing.RoundProof
