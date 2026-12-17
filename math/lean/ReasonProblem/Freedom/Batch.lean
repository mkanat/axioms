import ReasonProblem.Freedom.Across

/-! A batch sufficient for one digit has to cover the central gap
and both smaller tasks. The gap costs an extra question. -/
namespace ReasonProblem.Freedom
open ReasonSpace.Paper Possibility Reader Completions Evidence Classical
noncomputable section
variable {J : Type} [Fintype J] {C : Laws J → Prop} {p : Path C}
    {u : Span} {w : PairOf J} {qs : List (Question J)} {n : ℕ}

def Determines (p : Path C) (u : Span) (w : PairOf J) (n : ℕ) (qs : List (Question J)) :=
  ∀ x y, In u x → In u y → Agree answer qs (p.f x) (p.f y) →
    digits p.d w (p.f x) n = digits p.d w (p.f y) n

def retain (p : Path C) (u : Span) (qs : List (Question J)) :=
  qs.filter (fun q => decide (¬Constant p u q))

theorem reduced (h : Represents p.d w u) (m : Within p u)
    (g : Determines p u w (n+1) qs) (b : Bool) :
    Determines p (child u b) (Read.keep w b) n (retain p (child u b) qs) := by
  have pick (r) (a : In (child u b) r) : ask p.d (p.f r) (middle w) = b :=
    choose_side h (by rw [p.reads r ((m.more h.live b).contains a)]; exact a)
  intro x y a c same
  have d := (next h.live b).2.2
  have e : Agree answer qs (p.f x) (p.f y) := by
    intro q k
    by_cases f : Constant p (child u b) q
    · exact f _ _ a c
    exact same q (List.mem_filter.mpr ⟨k,decide_eq_true_eq.mpr f⟩)
  have v := g x y (d.encloses a) (d.encloses c) e
  rwa [after,after,pick x a,pick y c] at v

theorem central (h : Represents p.d w u) (m : Within p u)
    (g : Determines p u w n qs) :
    ∃ q ∈ qs, Constant p (child u false) q ∧ Constant p (child u true) q := by
  obtain ⟨x,y,a,b,l,k,e,r,f⟩ := unlike h m
  have bad : ¬Agree answer qs (p.f x) (p.f y) := fun same => f n (g x y a b same)
  unfold Agree at bad
  push Not at bad
  obtain ⟨q,t,ne⟩ := bad
  have z := outer h.live m q a b ne
  exact ⟨q,t,z false (.inl (lt_min l (l.trans (k.trans e)))),
    z true (.inr (max_lt ((k.trans e).trans r) r))⟩

theorem each (h : Live u) (m : Within p u) (q : Question J) :
    Constant p (child u false) q ∨ Constant p (child u true) q := by
  obtain ⟨b,y,v⟩ := constant_side m h q
  have t : Constant p (child u b) q :=
    fun x z a c => (v x a).trans (v z c).symm
  cases b
  · exact .inl t
  exact .inr t

theorem shares (h : Live u) (m : Within p u) (qs : List (Question J)) :
    (retain p (child u false) qs).length + (retain p (child u true) qs).length ≤ qs.length ∧
    ((∃ q ∈ qs, Constant p (child u false) q ∧ Constant p (child u true) q) →
      (retain p (child u false) qs).length + (retain p (child u true) qs).length < qs.length) := by
  induction qs with
  | nil => simp [retain]
  | cons q qs ih =>
    simp only [retain,List.filter_cons,List.length_cons,List.mem_cons] at *
    have d := each h m q
    by_cases l : Constant p (child u false) q
    · by_cases k : Constant p (child u true) q
      · simp only [l,k,not_true_eq_false,decide_false,Bool.false_eq_true,ite_false]
        exact ⟨by omega,fun _ => by omega⟩
      simp only [l,k,not_true_eq_false,not_false_eq_true,decide_false,decide_true,
        Bool.false_eq_true,ite_false,ite_true,List.length_cons]
      refine ⟨by omega,fun ⟨v,a,b,c⟩ => ?_⟩
      rcases a with rfl|e
      · contradiction
      have := ih.2 ⟨v,e,b,c⟩
      omega
    have k := d.resolve_left l
    simp only [l,k,not_true_eq_false,not_false_eq_true,decide_false,decide_true,
      Bool.false_eq_true,ite_false,ite_true,List.length_cons]
    refine ⟨by omega,fun ⟨v,a,b,c⟩ => ?_⟩
    rcases a with rfl|e
    · contradiction
    have := ih.2 ⟨v,e,b,c⟩
    omega

theorem batch_lower (h : Represents p.d w u) (m : Within p u)
    (g : Determines p u w n qs) : 2^(n+1) ≤ qs.length + 1 := by
  have c := (shares h.live m qs).2 (central h m g)
  induction n generalizing u w qs with
  | zero => omega
  | succ n ih =>
    have l (b : Bool) : 2^(n+1) ≤ (retain p (child u b) qs).length + 1 := by
      have f := h.keep b
      have v := m.more h.live b
      have g' := reduced h m g b
      exact ih f v g' ((shares f.live v _).2 (central f v g'))
    rw [pow_succ]
    have := l true
    specialize l false
    omega

end
end ReasonProblem.Freedom
