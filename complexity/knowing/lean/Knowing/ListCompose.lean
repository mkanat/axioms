import Knowing.LocalSample

/-! # Composing word-valued lists that can be wrong on most inputs -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {A B X Y Z : Type} [Fintype A] [Fintype B]

/-- A is the type of possible choices of local constants. The
guarantee is for each input separately, averaged over A. -/
def answers (P : X → A → Finset Y) (f : X → Y) (x : X) :=
  univ.filter (fun a => f x ∈ P x a)

structure Performance (P : X → A → Finset Y) (f : X → Y) (G F : ℕ) : Prop where
  hits : ∀ x, G ≤ (answers P f x).card
  total : ∀ x, ∑ a, (P x a).card ≤ F

def chain (P : X → A → Finset Y) (Q : Y → B → Finset Z) (x : X) (c : A × B) :=
  (P x c.1).biUnion (fun y => Q y c.2)

theorem Performance.chain {P : X → A → Finset Y} {Q : Y → B → Finset Z}
    {f : X → Y} {g : Y → Z} {G F H L : ℕ}
    (first : Performance P f G F) (second : Performance Q g H L) :
    Performance (Routing.chain P Q) (g ∘ f) (G*H) (F*L) := by
  constructor
  · intro x
    refine (Nat.mul_le_mul (first.hits x) (second.hits (f x))).trans ?_
    rw [← card_product]
    refine card_le_card fun z hz => ?_
    obtain ⟨h₁,h₂⟩ := mem_product.mp hz
    exact mem_filter.mpr ⟨mem_univ _,mem_biUnion.mpr
      ⟨f x,(mem_filter.mp h₁).2,(mem_filter.mp h₂).2⟩⟩
  · intro x
    rw [Fintype.sum_prod_type]
    refine le_trans ?_ (Nat.mul_le_mul_right L (first.total x))
    rw [sum_mul]
    apply sum_le_sum
    intro a _
    refine (sum_le_sum (fun b _ => card_biUnion_le (s:=P x a) (t:=fun y => Q y b))).trans ?_
    rw [sum_comm]
    simpa using sum_le_sum (s:=P x a) fun y _ => second.total y

omit [Fintype B] in
/-- Deterministic operations between calls can be arbitrary.
For example, an intermediate value can be split into radix digits. -/
theorem Performance.map {P : X → A → Finset Y} {f : X → Y} {G F : ℕ}
    (perf : Performance P f G F) (g : Y → Z) :
    Performance (fun x a => (P x a).image g) (g ∘ f) G F := by
  constructor
  · intro x
    exact (perf.hits x).trans (card_le_card (fun a ha =>
      mem_filter.mpr ⟨mem_univ _,mem_image_of_mem g (mem_filter.mp ha).2⟩))
  · intro x
    exact (sum_le_sum fun _ _ => card_image_le).trans (perf.total x)

omit [Fintype B] in
theorem Performance.pre {P : X → A → Finset Y} {f : X → Y} {G F : ℕ}
    (perf : Performance P f G F) (g : Z → X) :
    Performance (P ∘ g) (f ∘ g) G F :=
  ⟨fun z => perf.hits (g z),fun z => perf.total (g z)⟩


variable [Fintype X]

def successful (P : X → A → Finset Y) (f : X → Y) (a : A) :=
  univ.filter fun x => f x ∈ P x a

def outputMass (P : X → A → Finset Y) (a : A) := ∑ x, (P x a).card

/-- Fix the same schedule on all inputs and get both bounds. -/
theorem Performance.retain [Nonempty A]
    {P : X → A → Finset Y} {f : X → Y} {G F S H : ℕ}
    (perf : Performance P f G F) (pg : 0 < G) (pf : 0 < F)
    (many : 2*Fintype.card A*S ≤ Fintype.card X*G)
    (few : 2*Fintype.card X*F ≤ G*H) :
    ∃ a, S ≤ (successful P f a).card ∧ outputMass P a ≤ H := by
  have h₁ : Fintype.card X*G ≤ ∑ a, (successful P f a).card := by
    have t := sum_le_sum (s:=univ) fun x _ => perf.hits x
    rw [sum_const,card_univ,smul_eq_mul] at t
    simp only [answers,successful,card_filter] at t ⊢
    rw [sum_comm]
    exact t
  have h₂ : ∑ a, outputMass P a ≤ Fintype.card X*F := by
    unfold outputMass
    rw [sum_comm]
    simpa using sum_le_sum (s:=univ) fun x _ => perf.total x
  obtain ⟨a,ha⟩ := one_setting
    (fun a => 2*F*S + G*outputMass P a)
    (fun a => 2*F*(successful P f a).card) (by
      rw [sum_add_distrib,sum_const,card_univ,smul_eq_mul,← mul_sum,← mul_sum]
      linarith [Nat.mul_le_mul_left F many,Nat.mul_le_mul_left G h₂,
        Nat.mul_le_mul_left (2*F) h₁])
  refine ⟨a,Nat.le_of_mul_le_mul_left ((Nat.le_add_right ..).trans ha) (by positivity),?_⟩
  exact Nat.le_of_mul_le_mul_left ((Nat.le_add_left ..).trans (ha.trans
    ((Nat.mul_le_mul_left (2*F) (card_le_univ _)).trans
      ((le_of_eq (by ring : 2*F*Fintype.card X = 2*Fintype.card X*F)).trans few)))) pg


omit [Fintype X] in
theorem mem_answers {P : X → A → Finset Y} {f : X → Y} {x : X} {a : A} :
    a ∈ answers P f x ↔ f x ∈ P x a :=
  ⟨fun h => (mem_filter.mp h).2,fun h => mem_filter.mpr ⟨mem_univ _,h⟩⟩

end Knowing.Routing
