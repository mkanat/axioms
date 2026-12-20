import ReasonProblem.Possibility.Decode

/-! Dependence on finitely many answers in both directions. No
finite record can isolate a member of this particular family. -/
namespace ReasonProblem.Possibility
open ReasonSpace ReasonSpace.Paper StabilitySearch Filter Reader
open Completions Evidence
noncomputable section

theorem finite_direction {a x y : W I} (ok : Ask a x y) :
    ∃ n, ∀ p q, Prefix p q n → ((system p).r a x y ↔ (system q).r a x y) := by
  obtain ⟨u,r⟩ := LineTests.encode ok.subject
  obtain ⟨v,s⟩ := LineTests.encode ok.first
  obtain ⟨w,t⟩ := LineTests.encode ok.second
  refine ⟨depth (diff u w) (diff u v),fun p q same =>
    (decided p ok r s t).trans (Iff.trans ?_ (decided q ok r s t).symm)⟩
  rw [check_prefix _ _ same le_rfl]

theorem finite_record (qs : List (Question I)) :
    ∃ n, ∀ p q, Prefix p q n → Agree answer qs (system p) (system q) := by
  induction qs with
  | nil => exact ⟨0,by simp [Agree]⟩
  | cons z qs ih =>
    obtain ⟨n,g⟩ := ih
    obtain ⟨i,h⟩ := finite_direction z.ok
    obtain ⟨j,k⟩ := finite_direction z.ok.rev
    refine ⟨n+i+j,?_⟩
    intro p q same a m
    rcases List.mem_cons.mp m with rfl|e
    · exact Prod.ext (propext (h p q fun b l => same b (by omega)))
        (propext (k p q fun b l => same b (by omega)))
    exact g p q (fun b l => same b (by omega)) a e

def splice (p : Replies) (n : ℕ) (q : Replies) : Replies :=
  fun j => if j < n then p j else q (j-n)

theorem early (p q : Replies) (n : ℕ) : Prefix p (splice p n q) n :=
  fun i h => by simp [splice,h]

theorem late (p q : Replies) (n i : ℕ) : splice p n q (n+i) = q i := by
  simp [splice]

theorem many (p : Replies) (qs : List (Question I)) :
    ∃ n, ∀ q, Agree answer qs (system p) (system (splice p n q)) ∧
      ∀ i, decode (system (splice p n q)) (n+i) = q i := by
  obtain ⟨n,e⟩ := finite_record qs
  exact ⟨n,fun q => ⟨e _ _ (early _ _ _),fun i => by rw [recovered,late]⟩⟩

theorem never_alone (p : Replies) (qs : List (Question I)) :
    ∃ q, Agree answer qs (system p) (system q) ∧ system p ≠ system q := by
  obtain ⟨n,e⟩ := finite_record qs
  let q := splice p n fun _ => !(p n)
  refine ⟨q,e _ _ (early _ _ _),fun h => ?_⟩
  have d := congrFun (injective h) n
  simp [q,splice] at d

/-- Earlier replies may affect which expressions the reader will form.
If the replies on its actual trace agree, that trace can be repeated. -/
theorem same_walk {s t : World} {K : Type} (n : Term K) (w : PairOf I)
    (h : ∀ a ∈ (walk (turn s) n w).2, turn s a = turn t a) :
    walk (turn s) n w = walk (turn t) n w := by
  induction n generalizing w with
  | point =>
    simp only [walk]
    rw [h _ (List.mem_singleton.mpr rfl)]
  | joint _ n _ ih =>
    let b := turn s (middle w)
    let v := middle (side w b)
    let c := turn s v
    have l : turn s (middle w) = turn t (middle w) := h _ (List.mem_cons_self ..)
    have r : turn s v = turn t v := h _ (List.mem_cons_of_mem _ (List.mem_cons_self ..))
    have k := ih (step w b c) fun a m =>
      h a (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ m))
    simp only [walk,← l]
    dsimp [v,b] at r
    simp only [← r]
    dsimp [b,c,v] at k
    rw [k]

def per (s : World) (n : Current.Count) : List (Question I) :=
  let ls := (walk (turn s) (Current.useAt (0:I) 1 n) (beginAt 0 1)).2
  ls.attach.map fun a => ⟨_,_,_,(permitted_iff ..).mp ((cost s n).2 a.val a.property).2⟩

theorem evidence {s t : World} (n : Current.Count) (h : Agree answer (per s n) s t) :
    look s n = look t n := by
  apply congrArg Prod.fst
  apply same_walk
  intro a m
  let k := (permitted_iff ..).mp ((cost s n).2 a m).2
  have e := congrArg Prod.fst (h ⟨_,_,_,k⟩
    (List.mem_map.mpr ⟨⟨a,m⟩,List.mem_attach ..,rfl⟩))
  change s.answers (.point 0) (.point 2) a = t.answers (.point 0) (.point 2) a at e
  unfold turn
  split_ifs <;> simp_all

end
end ReasonProblem.Possibility
