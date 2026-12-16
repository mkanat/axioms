import Knowing.FourierCheck
import Knowing.CliquePad

/-! # Encoding one alphabet letter by an edge between two shorter strings -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Matching
variable {v : ℕ} {I U X J : Type} (S : Finset (Fin v))

abbrev Fragment (S : Finset (Fin v)) := S → Bit
abbrev Cover (S : Finset (Fin v)) (U I J : Type) :=
  (I × U × Fragment S) ⊕ (I × U × Fragment Sᶜ) ⊕ (J × Chip)
abbrev Parts (I J : Type) := I ⊕ I ⊕ J

def piece (x : Color v) : Fragment S := fun i => x i.val

def letterOf (a : Fragment S) (b : Fragment Sᶜ) : Color v :=
  fun i => if h : i ∈ S then a ⟨i,h⟩ else b ⟨i,mem_compl.mpr h⟩

theorem reunite (x : Color v) : letterOf S (piece S x) (piece Sᶜ x) = x := by
  funext i
  simp [letterOf,piece]

theorem left_letter (a : Fragment S) (b : Fragment Sᶜ) (i : S) :
    letterOf S a b i.val = a i := by simp [letterOf,i.property]

theorem right_letter (a : Fragment S) (b : Fragment Sᶜ) (i : ↥(Sᶜ : Finset _)) :
    letterOf S a b i.val = b i := by simp [letterOf,mem_compl.mp i.property]

variable (a : Net (Port I v) J) (ask : I → Color v → Signal X)

def partOf : Cover S U I J → Parts I J
  | .inl l => .inl l.1
  | .inr (.inl r) => .inr (.inl r.1)
  | .inr (.inr g) => .inr (.inr g.1)

def agree : Graph (Cover S U I J)
  | .inl l, .inl r => l.2.1 = r.2.1
  | .inr (.inl l), .inr (.inl r) => l.2.1 = r.2.1
  | .inr (.inr (j,z)), .inr (.inr (k,w)) => a.between j z k w
  | .inr (.inr (j,z)), .inl (i,_,x) => ∀ b : S, a.output j z (i,b.val) (x b)
  | .inr (.inr (j,z)), .inr (.inl (i,_,y)) =>
    ∀ b : ↥(Sᶜ : Finset _), a.output j z (i,b.val) (y b)
  | _, _ => True

def edgeRead : Cover S U I J → Cover S U I J → Signal (U × U → X)
  | .inl (i,u,x), .inr (.inl (j,w,y)) =>
    fun z => i = j → ask i (letterOf S x y) (z (u,w))
  | .inr (.inl (j,w,y)), .inl (i,u,x) =>
    fun z => i = j → ask i (letterOf S x y) (z (u,w))
  | _, _ => fun _ => True

def graph (z : U × U → X) : Graph (Cover S U I J) :=
  fun x y => partOf S x ≠ partOf S y ∧ agree S a x y ∧ agree S a y x ∧ edgeRead S ask x y z

theorem graph_simple (z : U × U → X) : simple (graph S a ask z) := by
  refine ⟨fun x h => h.1 rfl,?_⟩
  rintro x y ⟨ne,hw,hy,edge⟩
  refine ⟨ne.symm,hy,hw,?_⟩
  rcases x with x|x|x <;> rcases y with y|y|y <;> exact edge

theorem query {B : Set (Signal X)} (w : ∀ i q, ask i q ∈ B)
    (x y : Cover S U I J) : edgeRead S ask x y ∈ bundle (U × U) B := by
  have use (i j : I) (u v : U) (b : Color _) :
      (fun z => i = j → ask i b (z (u,v))) ∈ bundle (U × U) B := by
    by_cases e : i = j
    · simp only [e,true_implies]
      exact .inr ⟨(u,v),_,w _ _,rfl⟩
    simp only [e,false_implies]
    exact .inl ⟨True,rfl⟩
  rcases x with x|x|x <;> rcases y with y|y|y <;>
    first | exact use _ _ _ _ _ | exact .inl ⟨True,rfl⟩

theorem graph_wire {B : Set (Signal X)} (w : ∀ i q, ask i q ∈ B)
    (x y : Cover S U I J) : (fun z => graph S a ask z x y) ∈ bundle (U × U) B := by
  by_cases yes : partOf S x ≠ partOf S y ∧ agree S a x y ∧ agree S a y x
  · obtain ⟨ne,r,g⟩ := yes
    rw [show (fun z => graph S a ask z x y) = edgeRead S ask x y from
      funext fun _ => propext ⟨fun e => e.2.2.2,fun m => ⟨ne,r,g,m⟩⟩]
    exact query S ask w x y
  exact .inl ⟨False,funext fun _ => propext ⟨fun e => yes ⟨e.1,e.2.1,e.2.2.1⟩,False.elim⟩⟩

end Knowing.Packing.Split
