import Reverse.Basic
import Inference.IndividualLaws

/-! Shortest reconstructions among complete systems satisfying the Space axioms.
Only agreement on the specified questions matters. Two systems may give
different answers on other questions, including questions about Collections. -/

namespace Reverse
open Finset Inference.Individual ReasonSpace.Paper

abbrev System (n : ℕ) := Laws ↥(range n)

def Reconstructs (n : ℕ) (s t : System n) (T K : Finset Q) : Prop :=
  K ⊆ questions (diffs n) \ T ∧ Match s t T ∧ Determines t K T

def UniqueShortest (n : ℕ) (s : System n) (T K : Finset Q) : Prop :=
  Reconstructs n s s T K ∧
  ∀ (t : System n) (L : Finset Q), Reconstructs n s t T L →
    L.card ≤ K.card → L = K ∧ Match s t K

def Possible (n k : ℕ) : Prop :=
  ∃ (T K : Finset Q) (s : System n), T ⊆ questions (diffs n) ∧ T.card = k ∧ UniqueShortest n s T K

variable {n k : ℕ} {s t : System n} {r v : V → ℝ} {T K : Finset Q}

theorem questions_legal (n : ℕ) : questions (diffs n) ⊆ menu (range n) := by
  rintro ⟨x,y⟩ h
  obtain ⟨hx,hy⟩ := ends h
  obtain ⟨a,ax,ay⟩ := not_disjoint_iff.mp (mem_filter.mp h).2.2
  apply (legal _).mpr
  exact ⟨a,(mem_powersetCard.mp hx).1 ax,mem_filter.mpr ⟨hx,ax⟩,mem_filter.mpr ⟨hy,ay⟩,
    fun e => (mem_filter.mp h).2.1.ne (congrArg (fun z : V => z.sort (· ≤ ·)) e)⟩

private theorem priors (sub : K ⊆ questions (diffs n) \ T) : K ⊆ menu (range n) :=
  fun _ h => questions_legal n (mem_sdiff.mp (sub h)).1

theorem reconstructs_iff (hs : Reads s r) (ht : Reads t v) (sub : T ⊆ questions (diffs n)) :
    Reconstructs n s t T K ↔ RankReconstructs n r v T K := by
  have h := sub.trans (questions_legal n)
  exact and_congr_right fun hk =>
    and_congr (hs.match_iff ht h) (ht.determines_iff (priors hk) h)

theorem unique_iff (hs : Reads s r) (sub : T ⊆ questions (diffs n)) :
    UniqueShortest n s T K ↔ RankUniqueShortest n r T K := by
  constructor
  · rintro ⟨base,h⟩
    refine ⟨(reconstructs_iff hs hs sub).mp base, fun v L recn size => ?_⟩
    obtain ⟨t,ht⟩ := exists_laws (range n) v
    obtain ⟨eq,same⟩ := h t L ((reconstructs_iff hs ht sub).mpr recn) size
    exact ⟨eq,(hs.match_iff ht (priors base.1)).mp same⟩
  · rintro ⟨base,h⟩
    refine ⟨(reconstructs_iff hs hs sub).mpr base, fun t L recn size => ?_⟩
    obtain ⟨v,ht⟩ := exists_rank t
    obtain ⟨eq,same⟩ := h v L ((reconstructs_iff hs ht sub).mp recn) size
    exact ⟨eq,(hs.match_iff ht (priors base.1)).mpr same⟩

theorem possible_iff_rank : Possible n k ↔ RankPossible n k := by
  constructor
  · rintro ⟨T,K,s,sub,size,h⟩
    obtain ⟨r,hs⟩ := exists_rank s
    exact ⟨T,K,r,sub,size,(unique_iff hs sub).mp h⟩
  · rintro ⟨T,K,r,sub,size,h⟩
    obtain ⟨s,hs⟩ := exists_laws (range n) r
    exact ⟨T,K,s,sub,size,(unique_iff hs sub).mpr h⟩

end Reverse
