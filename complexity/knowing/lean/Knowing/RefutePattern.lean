import Knowing.CertifiedClasses
import Knowing.PatternQueries

/-!
# A sound refutation is needed only on batches of negative instances

Supplying a polynomial certificate and finding one in polynomial time
are separate hypotheses. A successful reply must be sound on every
batch, including batches with any mix of answers.
-/

noncomputable section
namespace Knowing
open Blocks Fast Finset Batch Hash
open scoped Classical

def RefutePattern (cert : Bool) (D : Word → Bool) (H : Patterns) :=
  ∃ r : ℕ → ℕ, E unary r ∧ Sized unary (fun n => 2^r n) ∧
    Can cert (extra unary (fun n => WalshBatch (r n)))
      (fun x => (∀ z, (x.2 z).length ≤ x.1) ∧ (∀ z, D (x.2 z) = false))
      (A:=fun x => Masks (r x.1))
      (fun x y => (∀ z, (x.2 z).length ≤ x.1) → ∃ z, D (x.2 z) ≠ H (r x.1) (z,y))

variable {cert : Bool} {H : Patterns}

theorem RefutePattern.lists (h : RefutePattern cert Book.counter H)
    (bit : Point unary H) : CertifiedLists cert := by
  intro I e T U _ _ _ _ d s v f valid read
  obtain ⟨q,cost,eq,b,size,bound⟩ := d.compilePatterns s valid read bit
  obtain ⟨r,a,small,refute⟩ := h
  obtain ⟨n,clk,fits⟩ := size.fit a small
  have w := a.pull n clk.write
  have m : Small e (fun i => Masks (r (n i))) := (a.masks small).sets.pull n clk.write
  let B := fun i => T i → Masks (r (n i))
  let ask := fun i (c : B i) (z : Masks (r (n i))) => q ⟨⟨i,r (n i)⟩,c,z⟩
  let tag := fun x : Sigma B =>
    (⟨n x.1,ask x.1 x.2⟩ : Σ n, WalshBatch (r n))
  have raw : Point e ask := Small.patternBatch cost w m
  have program := refute.pull tag (((clk.write.up B).pair raw).write)
  have le (i : I) (c : B i) (z) : (ask i c z).length ≤ n i :=
    (bound i _ c z).trans (fits i)
  apply Excludes.list (r:=fun i => r (n i)) _ d w m
  apply program.weaken
  · rintro ⟨i,c⟩ none
    refine ⟨le i c,fun z => Bool.eq_false_iff.mpr ?_⟩
    intro yes
    obtain ⟨a,ok,_⟩ := (eq i _ c z).mp yes
    exact none ⟨a,ok⟩
  rintro ⟨i,c⟩ reply ok y unique same
  obtain ⟨z,no⟩ := ok (le i c)
  apply no
  change Book.counter (q ⟨⟨i,r (n i)⟩,c,z⟩) = H _ (z,reply)
  change reply = value c y at same
  rw [same,Bool.eq_iff_iff,eq]
  constructor
  · rintro ⟨w,good,yes⟩
    have same := (unique (f i w)).mp ⟨w,good,rfl⟩
    rwa [same] at yes
  intro yes
  obtain ⟨w,good,same⟩ := (unique y).mpr rfl
  exact ⟨w,good,by rwa [same]⟩

theorem RefutePattern.target (h : RefutePattern cert Book.counter H)
    (bit : Point unary H) : Target cert :=
  CertifiedLists.target (h.lists bit)

end Knowing
