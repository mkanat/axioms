import Knowing.RoundCertificate

/-! # Separated groups on a finite address space force an identical tuple -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

open RoundProof
variable {A I J X Z : Type} [Fintype A] [Fintype I] [Fintype J] [Fintype Z]

theorem identical {f : I → X → A} {R : J → Finset X}
    (sep : ∀ i, separated (f i) univ R)
    (many : Fintype.card I * Fintype.card A < Fintype.card J) :
    ∃ j, ∀ x ∈ R j, ∀ y ∈ R j, ∀ i, f i x = f i y := by
  by_contra! bad
  choose x hx y hy i diff using bad
  let a := fun j => f (i j) (x j)
  have change (j) : changes (f (i j)) (R j) (a j) :=
    ⟨⟨x j,hx j,rfl⟩,y j,hy j,Ne.symm (diff j)⟩
  have inj : Function.Injective fun j => (i j,a j) := by
    intro j l eq
    apply sep (i j) j (mem_univ _) l (mem_univ _) _ (change j)
    rw [show i j = i l from congrArg Prod.fst eq,show a j = a l from congrArg Prod.snd eq]
    exact change l
  have bound := Fintype.card_le_of_injective _ inj
  rw [Fintype.card_prod] at bound
  exact many.not_ge bound

/-- A reply word contributes one bit, for example its parity. The history
keeps the current block number and the sum of earlier contributions. -/
def protocol (a : ℕ → I → X → A) (part : Z → Bool) : Protocol X A I Z (ℕ × Bool) where
  query h := a h.1
  advance h z := (h.1+1,Bool.xor h.2 (part z))
  answer h _ := h.2

def agree (a : ℕ → I → X → A) (t d : ℕ) (x y : X) :=
  ∀ j < d, ∀ i, a (t+j) i x = a (t+j) i y

variable {a : ℕ → I → X → A} {part : Z → Bool} {b : X → Bool}
    {t d : ℕ} {u : Bool}

theorem collision (both : Function.Surjective part)
    (many : Fintype.card I * Fintype.card A < Fintype.card J)
    {T : RoundProof.Tree J Z X (d+1)}
    (ok : Valid (protocol a part) b (t,u) T) :
    ∃ x ∈ rows T, ∃ y ∈ rows T, agree a t (d+1) x y ∧ b x ≠ b y := by
  obtain ⟨zero,hz⟩ := both false
  obtain ⟨one,ho⟩ := both true
  induction d generalizing t u with
  | zero =>
    obtain ⟨sep,all⟩ := ok
    obtain ⟨j,fix⟩ := identical sep many
    have member (z) : T (j,z) ∈ group (d:=0) T j :=
      rows_join T j z (mem_singleton_self _)
    refine ⟨_,rows_all T j (member zero),_,rows_all T j (member one),?_,?_⟩
    · intro l hl
      have : l = 0 := by omega
      subst l
      exact fix _ (member zero) _ (member one)
    · have h0 := all (j,zero)
      have h1 := all (j,one)
      change Bool.xor u (part zero) ≠ b (T (j,zero)) at h0
      change Bool.xor u (part one) ≠ b (T (j,one)) at h1
      rw [hz] at h0
      rw [ho] at h1
      intro eq
      rw [eq] at h0
      cases u <;> cases e : b (T (j,one)) <;> simp_all
  | succ d ih =>
    obtain ⟨sep,all⟩ := ok
    obtain ⟨j,fix⟩ := identical sep many
    obtain ⟨x,hx,y,hy,next,diff⟩ := ih (t:=t+1) (u:=Bool.xor u (part zero))
      (T:=T (j,zero)) (all (j,zero))
    have mx := rows_join T j zero hx
    have my := rows_join T j zero hy
    refine ⟨x,rows_all T j mx,y,rows_all T j my,?_,diff⟩
    rintro (_|l) hl
    · exact fix _ mx _ my
    · rw [show t+(l+1) = t+1+l by omega]
      exact next l (by omega)


omit [Fintype A] [Fintype I] in
theorem from_pair (J : Type) [Fintype J] (part : Z → Bool) {x y : X}
    (same : agree a t d x y) (diff : b x ≠ b y) (u : Bool) :
    ∃ T : RoundProof.Tree J Z X d, Valid (protocol a part) b (t,u) T ∧
      rows T ⊆ ({x,y} : Finset X) := by
  induction d generalizing t u with
  | zero =>
    by_cases e : u = b x
    · refine ⟨y,show u ≠ b y from e ▸ diff,?_⟩
      intro p hp
      rw [mem_singleton.mp hp]
      simp
    · refine ⟨x,show u ≠ b x from e,?_⟩
      intro p hp
      rw [mem_singleton.mp hp]
      simp
  | succ d ih =>
    have after : agree a (t+1) d x y := by
      intro l hl
      rw [show t+1+l = t+(l+1) by omega]
      exact same _ (by omega)
    choose U ok sub using fun z => ih after (Bool.xor u (part z))
    let T : J × Z → RoundProof.Tree J Z X d := fun e => U e.2
    have inc : rows (d:=d+1) T ⊆ ({x,y} : Finset X) := by
      intro p hp
      obtain ⟨e,_,he⟩ := mem_biUnion.mp hp
      exact sub e.2 he
    refine ⟨T,⟨?_,fun e => ok e.2⟩,inc⟩
    intro i j _ l _ v var _
    have fixed (p) (hp : p ∈ group T j) : a t i p = a t i y := by
      rcases mem_insert.mp (inc (rows_all T j hp)) with rfl|m
      · exact same 0 (by omega) i
      rw [mem_singleton.mp m]
    obtain ⟨⟨p,hp,ep⟩,w,hw,ew⟩ := var
    exact False.elim (ew (((fixed w hw).trans (fixed p hp).symm).trans ep))

end Knowing.RowSearch
