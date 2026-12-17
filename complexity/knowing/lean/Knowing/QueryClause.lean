import Knowing.OppositeClauses

/-! # Recovering a whole table of monochromatic clauses by restrictions -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

variable {V : Type} [DecidableEq V] {k n w : ℕ} {b : Bool} {F G : Formula V}
    {T S : Finset V} {σ : V → Option Bool}

def trim (σ : V → Option Bool) (C : Line V) := C.filter fun l => σ l.1 = none

def residual (σ : V → Option Bool) (F : Formula V) :=
  (F.filter (fun C => ¬sat σ C)).image (trim σ)

theorem mem_residual {D : Line V} :
    D ∈ residual σ F ↔ ∃ C ∈ F, ¬sat σ C ∧ trim σ C = D := by
  simp [residual,and_assoc]

def uniform (T : Finset V) (b : Bool) : Line V := T.image fun x => (x,b)

def query (T : Finset V) (b : Bool) (x : V) : Option Bool :=
  if x ∈ T then some (!b) else none

def UniformClauses (F : Formula V) (k : ℕ) :=
  ∀ C ∈ F, ∃ S : Finset V, S.card = k ∧ ∃ t, uniform S t = C

theorem hit (present : uniform T b ∈ F) :
    Proves (residual (query T b) F) ∅ 0 1 := by
  have h : ∅ ∈ residual (query T b) F := by
    refine mem_residual.mpr ⟨_,present,?_,?_⟩
    · rintro ⟨l,hl,eq⟩
      obtain ⟨x,hx,rfl⟩ := mem_image.mp hl
      cases b <;> simp [query,hx] at eq
    · apply eq_empty_of_forall_notMem
      intro l hl
      obtain ⟨mem,free⟩ := mem_filter.mp hl
      obtain ⟨x,hx,rfl⟩ := mem_image.mp mem
      simp [query,hx] at free
  exact ⟨1,_,le_rfl,Run.start.get h (by simp),mem_insert_self _ _⟩

theorem miss_query (shape : UniformClauses F k) (size : T.card = k)
    (absent : uniform T b ∉ F) (proof : Proves (residual (query T b) F) ∅ w n) :
    2*k+1 ≤ n := by
  refine missing_clause (b:=b) ?_ proof
  intro D hd
  obtain ⟨C,hC,still,rfl⟩ := mem_residual.mp hd
  obtain ⟨S,hs,t,rfl⟩ := shape C hC
  by_cases eq : t = b
  · subst t
    have diff : ¬S ⊆ T := by
      intro sub
      exact absent ((eq_of_subset_of_card_le sub (by omega) : S = T) ▸ hC)
    obtain ⟨x,hx,other⟩ := not_subset.mp diff
    exact .inl ⟨x,mem_filter.mpr ⟨mem_image_of_mem _ hx,by simp [query,other]⟩⟩
  · right
    have no (x) (hx : x ∈ S) : x ∉ T := by
      intro u
      apply still
      refine ⟨(x,t),mem_image_of_mem _ hx,?_⟩
      cases t <;> cases b <;> simp_all [query]
    have all : trim (query T b) (uniform S t) = uniform S t := by
      apply filter_true_of_mem
      intro l h
      obtain ⟨x,hx,rfl⟩ := mem_image.mp h
      simp [query,no x hx]
    rw [all]
    constructor
    · unfold uniform
      rw [card_image_of_injective _ (show Function.Injective (fun x : V => (x,t)) by
        intro x y e; exact (Prod.mk.inj e).1),hs]
    · intro l h
      obtain ⟨_,_,rfl⟩ := mem_image.mp h
      exact eq

theorem query_iff (shape : UniformClauses F k) (size : T.card = k)
    (pos : 0 < k) :
    uniform T b ∈ F ↔ ∃ w, Proves (residual (query T b) F) ∅ w (2*k) := by
  constructor
  · intro h
    obtain ⟨m,U,le,p,ok⟩ := hit h
    exact ⟨0,m,U,by omega,p,ok⟩
  · rintro ⟨v,h⟩
    by_contra absent
    have := miss_query shape size absent h
    omega

end Knowing.ProofCode
