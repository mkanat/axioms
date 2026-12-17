import ReasonProblem.Higher.Names

/-! Test the range of the full catalogue of permissible questions in
the surrounding proof. Consistent prefixes alone miss Stability. -/
namespace ReasonProblem.Quantifiers
open ReasonSpace.Paper Completions Evidence Possibility
variable {J : Type} [Fintype J] {p r t : Replies} {n : ℕ}

theorem cut (h : Prefix p r n) {m : ℕ} (k : m ≤ n) : Prefix p r m :=
  fun i u => h i (u.trans_le k)

theorem reverse (h : Prefix p r n) : Prefix r p n := fun i m => (h i m).symm

theorem link (h : Prefix p r n) (k : Prefix r t n) : Prefix p t n :=
  fun i u => (h i u).trans (k i u)

def PossibleAt (J : Type) [Fintype J] (p : Replies) (n : ℕ) :=
  ∃ s : Laws J, Prefix p (Higher.all s) n

def Witnessed (q : Question J) (p : Replies) :=
  ∃ b n, ∀ s : Laws J, Prefix p (Higher.all s) n → By s.r q b

theorem prefix_failure (p : Replies) (n : ℕ) :
    Observable answer (fun s : Laws J => ¬Prefix p (Higher.all s) n) := by
  intro s no
  obtain ⟨l,h⟩ := Higher.forward (Higher.catalogue (Question J)) answer n
  exact ⟨l,fun r e g => no (link g (reverse (h s r e)))⟩

theorem at_system (q : Question J) (s : Laws J) : Witnessed q (Higher.all s) := by
  obtain ⟨b,g⟩ := has_bound s
  obtain ⟨l,r⟩ := by_open q (b q) s (g q)
  obtain ⟨n,h⟩ := Higher.backward (Higher.catalogue _) answer l
  exact ⟨_,n,fun t k => r t (h s t k)⟩

private theorem fit {D : ℕ → Laws J → Prop} {b : Question J → ℕ}
    (h : ∀ d, ∃ n, ∀ s : Laws J, Prefix p (Higher.all s) n → requests D b d s)
    (w : ∀ n, PossibleAt J p n) : BoundedFit D := by
  choose length succeeds using h
  refine ⟨b,fun ds => ?_⟩
  let ns := ds.map length
  obtain ⟨s,g⟩ := w ns.sum
  exact ⟨s,trivial,fun d m => succeeds d s (cut g
    (List.single_le_sum (fun i _ => Nat.zero_le i) _ (List.mem_map_of_mem m)))⟩

theorem admitted (J : Type) [Fintype J] (p : Replies) :
    (∃ s : Laws J, Higher.all s = p) ↔
      (∀ n, PossibleAt J p n) ∧ ∀ q : Question J, Witnessed q p := by
  constructor
  · rintro ⟨s,rfl⟩
    exact ⟨fun _ => ⟨s,fun _ _ => rfl⟩,fun q => at_system q s⟩
  rintro ⟨w,h⟩
  choose b n g using h
  let D := fun k (s : Laws J) => Prefix p (Higher.all s) k
  have f : BoundedFit D := by
    apply fit (b := b) _ w
    rintro (k|q)
    · exact ⟨k,fun _ e => e⟩
    exact ⟨n q,g q⟩
  obtain ⟨s,h⟩ := (consistent_iff (D := D) (prefix_failure p)).mpr f
  exact ⟨s,funext fun i => (h (i+1) i (by omega)).symm⟩

end ReasonProblem.Quantifiers
