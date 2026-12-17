import ReasonProblem.Freedom.Batch

/-! A batch with an actual finite rule to obtain the answer,
and a sharp lower bound even for an arbitrary use of the replies. -/
namespace ReasonProblem.Freedom
open ReasonSpace ReasonSpace.Paper Possibility Reader Completions Evidence
noncomputable section
variable {J K : Type} [Fintype J] {C : Laws J → Prop} {p : Path C}
  {d : Triple J} {w : PairOf J} {u : Span}

theorem listing (h : Represents d w u) (n : Term K) :
    (Read.batch n w).length + 1 = 2^(Numerals.number n + 1) ∧
    ∀ t ∈ Read.batch n w, permitted d t := by
  induction n generalizing w u with
  | point => exact ⟨rfl,fun t a => (List.mem_singleton.mp a).symm ▸ h.legal⟩
  | joint x n _ ih =>
    obtain ⟨l,a⟩ := ih (h.keep false)
    obtain ⟨r,b⟩ := ih (h.keep true)
    rw [Read.batch]
    constructor
    · rw [List.length_cons,List.length_append,
        show Numerals.number (.joint x n) = Numerals.number n+1 from rfl,pow_succ]
      omega
    intro t m
    rcases List.mem_cons.mp m with rfl|g
    · exact h.legal
    exact (List.mem_append.mp g).elim (a t) (b t)

def BatchUpper (d : Triple J) (w : PairOf J) :=
  ∀ i : Current.Count,
    let n := Current.useAt d.a d.b i
    let qs := Read.batch n w
    qs.length + 1 = 2^(Current.standard i + 1) ∧ (∀ t ∈ qs, permitted d t) ∧
      ∀ s, Read.select n (qs.map (ask d s)) = ((observe d w s i).1,[])

theorem batch_upper (h : Represents d w u) : BatchUpper d w := by
  intro i
  obtain ⟨a,b⟩ := listing h (Current.useAt d.a d.b i)
  rw [(Current.placed _ _ _).2] at a
  refine ⟨a,b,fun s => ?_⟩
  simpa only [observe,List.append_nil] using Read.reconstruct (ask d s) (Current.useAt d.a d.b i) w []

def Sufficient (C : Laws J → Prop) (d : Triple J) (w : PairOf J) (n : ℕ)
    (qs : List (Question J)) :=
  ∀ s t, C s → C t → Agree answer qs s t → digits d w s n = digits d w t n

def BatchLower (C : Laws J → Prop) (d : Triple J) (w : PairOf J) :=
  ∀ n qs, Sufficient C d w n qs → 2^(n+1) ≤ qs.length + 1

theorem together (h : Prescribed C) (a : Multiple C) :
    ∃ d w, Universal C d w ∧ Upper d w ∧ Optimal C d w ∧
      BatchUpper d w ∧ BatchLower C d w := by
  obtain ⟨p⟩ := path h a
  obtain ⟨w,u,g,m⟩ := Freedom.beginAt p
  refine ⟨p.d,w,⟨ready g,fun z => ?_⟩,upper g,optimal g m,batch_upper g,?_⟩
  · obtain ⟨r,k,e⟩ := all_digits g m z
    exact ⟨p.f r,p.valid _ (m.contains k),e⟩
  intro n qs c
  exact batch_lower g m fun _ _ i j => c _ _ (p.valid _ (m.contains i)) (p.valid _ (m.contains j))

end
end ReasonProblem.Freedom
