import ReasonProblem.Rules.TwoSorts

/-! External comparison with the conventional full interpretation of
set quantifiers. This file alone uses conventional numbers and arbitrary
sets to read the two-sorted formulas. -/
namespace ReasonProblem.SecondOrder
open Current Quantity CollectionOrderSyntax BinaryRule Arity Quantify
open Written (Expr bind)

variable {V S : Type}

def val (r : V → ℕ) : Expr V → ℕ
  | .var i => r i
  | .base => 0
  | .step x => Nat.succ (val r x)
  | .add x y => val r x + val r y
  | .mul x y => val r x * val r y

def ordinary : {V S : Type} → Formula V S → (V → ℕ) → (S → Set ℕ) → Prop
  | _,_,.equal x y,r,_ => val r x = val r y
  | _,_,.belongs x i,r,w => val r x ∈ w i
  | _,_,.neg p,r,w => ¬ordinary p r w
  | _,_,.conj p q,r,w => ordinary p r w ∧ ordinary q r w
  | _,_,.disj p q,r,w => ordinary p r w ∨ ordinary q r w
  | _,_,.imp p q,r,w => ordinary p r w → ordinary q r w
  | _,_,.allN n p,r,w => ∀ i < val r n, ordinary p (bind r i) w
  | _,_,.exN n p,r,w => ∃ i < val r n, ordinary p (bind r i) w
  | _,_,.allS p,r,w => ∀ g : Set ℕ, ordinary p r (bind w g)
  | _,_,.exS p,r,w => ∃ g : Set ℕ, ordinary p r (bind w g)

theorem order (i j : Count) : i <ₙ j ↔ standard i < standard j := by
  change (∃ r, plus (next i) r = j) ↔ _
  constructor
  · rintro ⟨r,rfl⟩
    rw [standard_plus,standard_next]
    omega
  intro h
  obtain ⟨r,e⟩ := standard.surjective (standard j - (standard i + 1))
  refine ⟨r,standard.injective ?_⟩
  rw [standard_plus,standard_next,e]
  omega

theorem term (r : V → Count) (x : Expr V) :
    standard (x.read r) = val (standard ∘ r) x := by
  induction x with
  | var | base => rfl
  | step _ h => exact (standard_next _).trans (congrArg Nat.succ h)
  | add _ _ h k => exact (standard_plus _ _).trans (congrArg₂ Nat.add h k)
  | mul _ _ h k => exact (standard_times _ _).trans (congrArg₂ Nat.mul h k)

def asSet (f : Count → Count) : Set ℕ := {n | f (standard.symm n) = one}

theorem contains (f : Count → Count) (i : Count) :
    standard i ∈ asSet f ↔ f i = one := by simp [asSet]

theorem covered (t : Set ℕ) : ∃ f, Binary f ∧ asSet f = t := by
  classical
  let f := fun i => if standard i ∈ t then one else zero
  refine ⟨f,?_,?_⟩
  · intro i
    unfold f
    split
    · exact le_self _
    exact first _
  ext n
  obtain ⟨i,rfl⟩ := standard.surjective n
  rw [contains]
  by_cases h : standard i ∈ t
  · exact iff_of_true (ite_eq_left h) h
  exact iff_of_false (fun e => Arithmetic.no_zero _ (e.symm.trans (ite_eq_right h))) h

theorem bind_map {X Y : Type} (u : X → Y) (a : V → X) (i : X) :
    u ∘ bind a i = bind (u ∘ a) (u i) := by
  funext j
  cases j <;> rfl

theorem comparison (p : Formula V S) (r : V → Count) (w : S → Count → Count) :
    trueAt allPatterns p r w ↔ ordinary p (standard ∘ r) (asSet ∘ w) := by
  induction p with
  | equal x y =>
    simp only [trueAt,ordinary,← term,standard.injective.eq_iff]
  | belongs x i =>
    simp only [trueAt,ordinary,Function.comp_apply,← term,contains]
  | neg p ih => exact not_congr (ih _ _)
  | conj _ _ a b => exact and_congr (a _ _) (b _ _)
  | disj _ _ a b => exact or_congr (a _ _) (b _ _)
  | imp _ _ a b => exact imp_congr (a _ _) (b _ _)
  | allN n p ih =>
    simp only [trueAt,ordinary,ih,order,term,bind_map]
    rw [standard.surjective.forall]
  | exN n p ih =>
    simp only [trueAt,ordinary,ih,order,term,bind_map]
    rw [standard.surjective.exists]
  | allS p ih =>
    simp only [trueAt,ordinary,ih,bind_map]
    constructor
    · intro h t
      obtain ⟨f,b,rfl⟩ := covered t
      exact h f b trivial
    exact fun h f _ _ => h (asSet f)
  | exS p ih =>
    simp only [trueAt,ordinary,ih,bind_map]
    constructor
    · exact fun ⟨f,_,_,g⟩ => ⟨_,g⟩
    rintro ⟨t,k⟩
    obtain ⟨f,b,rfl⟩ := covered t
    exact ⟨f,b,trivial,k⟩

theorem full_answer (p : Single) (n : Count) (c : Script.Code .num .num)
    (b : Binary (Script.eval c)) :
    execute (problem p) n c = one ↔
      ordinary p (bind Empty.elim (standard n)) (bind Empty.elim (asSet (Script.eval c))) := by
  erw [solved all_include p n c b,means,comparison,bind_map,bind_map]
  have num : standard ∘ Written.absent = (Empty.elim : Empty → ℕ) := funext fun x => x.elim
  have pred : asSet ∘ (Empty.elim : Empty → Count → Count) =
      (Empty.elim : Empty → Set ℕ) := funext fun x => x.elim
  rw [num,pred]

end ReasonProblem.SecondOrder
