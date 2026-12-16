import ReasonProblem.Foundations.Endpoint
import ReasonProblem.Formation.Tally

/-! Recognition with an opaque argument. No questions are asked about its
syntax. The result on A and on every non-numeral writing is rejection. -/
namespace ReasonProblem.Inscription
open ReasonSpace Paper Current
variable {I : Type} [Fintype I] {a b c : I} {u : W I}

theorem between (a b : I) : ∀ x, Between a b (weights (useAt a b x)) := by
  intro x
  exact ⟨valid_weights _,fun i ai bi => Numerals.other ai bi (Spelling.names a b x)⟩

variable (s : Laws I)

def OpenNumber (a b c : I) (u : W I) (result : Option Count) :=
  Allowed a b c u ∧
    ((atStart s a b c u ∧ result = none) ∨
      (¬atStart s a b c u ∧ Numerals.Formed (pair (atom a) u) ∧
        ∃ w, Read s a b c (pair (atom a) u) [] w ∧ Formation.tally w = result))

theorem total_number (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : Between a b u) :
    ∃! result, OpenNumber s a b c u result := by
  by_cases e : atStart s a b c u
  · refine ⟨none,⟨allowed ab ac bc h,.inl ⟨e,rfl⟩⟩,?_⟩
    intro r g
    exact (g.2.resolve_right (fun k => k.1 e)).2
  obtain ⟨f,t⟩ := h.interior ab (mt (atStart_iff s ab ac bc h).mpr e)
  obtain ⟨w,r,k⟩ := read_every s ab ac bc t
  refine ⟨Formation.tally w,⟨allowed ab ac bc h,.inr ⟨e,f,_,r,rfl⟩⟩,?_⟩
  intro z g
  obtain ⟨_,_,v,p,rfl⟩ := g.2.resolve_left (fun d => e d.1)
  exact congrArg Formation.tally (k v p)

theorem opened (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : Between a b u) (n : Count) :
    OpenNumber s a b c u (some n) ↔ weights (useAt a b n) = u := by
  have more : pair (atom a) (weights (useAt a b n)) = weights (spell a b (Formation.row n)) :=
    congrArg weights (Formation.extra a b n)
  constructor
  · rintro ⟨_,g|⟨e,f,w,r,t⟩⟩
    · exact (Option.some_ne_none n g.2).elim
    have k := (h.interior ab (mt (atStart_iff s ab ac bc h).mpr e)).2
    obtain ⟨z,j⟩ := (precisely ab).mp k
    rw [← j] at r
    have q := (read_iff s ab ac bc _ _).mp r
    apply Numerals.cancel (a := a)
    rw [more,← (Formation.tally_iff w n).mp t,q,j]
  rintro rfl
  have e : weights (useAt a b n) ≠ atom a := by
    intro t
    exact (Numerals.contribution ab (Spelling.names a b n)).1.ne ((h.endpoint ab).mpr t).symm
  refine ⟨allowed ab ac bc h,.inr ⟨mt (atStart_iff s ab ac bc h).mp e,
    (h.interior ab e).1,_,?_,Formation.tally_row n⟩⟩
  rw [more]
  exact (read_iff s ab ac bc _ _).mpr rfl

theorem rejected (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : Between a b u) :
    OpenNumber s a b c u none ↔ ∀ n, weights (useAt a b n) ≠ u := by
  obtain ⟨r,f,k⟩ := total_number s ab ac bc h
  constructor
  · intro g n t
    exact Option.some_ne_none n ((k _ ((opened s ab ac bc h _).mpr t)).trans (k _ g).symm)
  intro z
  cases r with
  | none => exact f
  | some n => exact (z n ((opened s ab ac bc h n).mp f)).elim

end ReasonProblem.Inscription
