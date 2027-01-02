import Inference.Heights
import ReasonSpace.Representation.Theorem
import ReasonSpace.Foundations.Entries
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Basic.Sign.Basic

/-! A finite record has a completion precisely when its signed scores can
be realized in coordinates. Participation is checked by Question.legal. -/

noncomputable section
namespace Inference.Consequences
open Heights ReasonSpace ReasonSpace.Paper
open SignType (sign)

variable {I D : Type} [Fintype I] [Fintype D]

abbrev Answers (I : Type) := List (Question I × SignType)

/-- Negative favors the first alternative. A zero records both weak answers. -/
def entry (q : Question I) (τ : SignType) : Entry I where
  subject := weights q.judge
  first := weights q.left
  second := weights q.right
  legal := (permitted_iff ..).mp q.legal
  forward := decide (τ ≠ 1)
  backward := decide (τ ≠ -1)
  answer := by cases τ <;> decide

def Consistent (K : Answers I) : Prop :=
  ∃ s : Laws I, Fits s.r (K.map fun c => entry c.1 c.2)

def Possible (K : Answers I) (q : Question I) (τ : SignType) : Prop :=
  Consistent ((q,τ) :: K)

/-- Read the record directly on descriptions, before the encoding by shares. -/
theorem consistent_iff_rules (K : Answers I) :
    Consistent K ↔ ∃ r : Paper.Answers I, Rules r ∧ ∀ c ∈ K,
      (c.2 ≠ 1 ↔ r c.1.judge c.1.left c.1.right) ∧
      (c.2 ≠ -1 ↔ r c.1.judge c.1.right c.1.left) := by
  have read (s : Laws I) (q : Question I) (τ : SignType) :
      (entry q τ).holds s.r ↔
        (τ ≠ 1 ↔ s.answers q.judge q.left q.right) ∧
        (τ ≠ -1 ↔ s.answers q.judge q.right q.left) := by
    simp only [Entry.holds,entry,decide_eq_true_eq,Laws.answers]
  constructor
  · rintro ⟨s,hs⟩
    exact ⟨_,s.rules,fun c hc => (read s _ _).mp (hs _ (List.mem_map_of_mem hc))⟩
  · rintro ⟨r,h,hr⟩
    refine ⟨h.toLaws,fun e he => ?_⟩
    obtain ⟨c,hc,rfl⟩ := List.mem_map.mp he
    rw [read,h.answers_toLaws]
    exact hr c hc

def Holds (p : D → I → ℝ) (K : Answers I) : Prop :=
  ∀ c ∈ K, sign (score p c.1) = c.2

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

omit [Fintype I] in
/-- Evaluating a nested Collection commutes with reading its coordinates. -/
theorem coord_eval (p : I → V) (f : V ≃ₗᵢ[ℝ] EuclideanSpace ℝ D) (d : D) (a : Term I) :
    coord a (fun i => f (p i) d) = f (a.eval (midpoint ℝ) p) d := by
  induction a with
  | point => rfl
  | joint a b ha hb =>
    simp [coord,Term.eval,midpoint_eq_smul_add,invOf_eq_inv,ha,hb]

theorem squared_dist (p : I → V) (f : V ≃ₗᵢ[ℝ] EuclideanSpace ℝ D) (a b : Term I) :
    squared (fun d i => f (p i) d) a b = dist (mark p (weights a)) (mark p (weights b)) ^ 2 := by
  rw [mark_weights,mark_weights,← f.dist_map,dist_eq_norm,EuclideanSpace.real_norm_sq_eq]
  simp only [squared,coord_eval,PiLp.sub_apply]

def Represents (s : Laws I) (p : D → I → ℝ) :=
  ∀ (q : Question I) (τ : SignType), (entry q τ).holds s.r ↔ sign (score p q) = τ

theorem represents {s : Laws I} {p : I → V} (hp : RepresentsAll p s)
    (f : V ≃ₗᵢ[ℝ] EuclideanSpace ℝ D) : Represents s (fun d i => f (p i) d) := by
  intro q τ
  have h := (permitted_iff ..).mp q.legal
  simp only [Entry.holds,entry,decide_eq_true_eq,hp.weak h,hp.weak h.rev,score,squared_dist,
    sign_apply,sub_pos,sub_neg,sq_lt_sq₀ dist_nonneg dist_nonneg]
  cases τ <;> split_ifs <;> simp_all
  grind

theorem coordinates (s : Laws I) :
    ∃ (D : Type) (_ : Fintype D) (p : D → I → ℝ),
      Function.Injective (fun i d => p d i) ∧ Represents s p := by
  obtain ⟨V,_,_,_,_,p,hp⟩ := s.representation
  let f := (stdOrthonormalBasis ℝ V).repr
  refine ⟨_,inferInstance,_,?_,represents hp f⟩
  exact fun _ _ e => hp.1 (f.injective (WithLp.ofLp_injective 2 e))

theorem laws_of_coordinates {p : D → I → ℝ} (inj : Function.Injective fun i d => p d i) :
    ∃ s : Laws I, Represents s p := by
  let x (i : I) : EuclideanSpace ℝ D := WithLp.toLp 2 (fun d => p d i)
  have hx : Function.Injective x := fun _ _ h => inj (congrArg WithLp.ofLp h)
  exact ⟨_,represents (converse x hx) (LinearIsometryEquiv.refl ℝ _)⟩

theorem consistent_iff {K : Answers I} : Consistent K ↔
    ∃ (D : Type) (_ : Fintype D) (p : D → I → ℝ),
      Function.Injective (fun i d => p d i) ∧ Holds p K := by
  constructor
  · rintro ⟨s,hs⟩
    obtain ⟨D,_,p,inj,h⟩ := coordinates s
    exact ⟨D,_,p,inj,fun c hc => (h _ _).mp (hs _ (List.mem_map_of_mem hc))⟩
  · rintro ⟨D,_,p,inj,hp⟩
    obtain ⟨s,h⟩ := laws_of_coordinates inj
    refine ⟨s,fun e he => ?_⟩
    obtain ⟨c,hc,rfl⟩ := List.mem_map.mp he
    exact (h _ _).mpr (hp c hc)

theorem possible_iff {K : Answers I} {q : Question I} {τ : SignType} : Possible K q τ ↔
    ∃ (D : Type) (_ : Fintype D) (p : D → I → ℝ),
      Function.Injective (fun i d => p d i) ∧ Holds p K ∧ sign (score p q) = τ := by
  rw [Possible,consistent_iff]
  simp only [Holds,List.forall_mem_cons,and_comm]

end Inference.Consequences
