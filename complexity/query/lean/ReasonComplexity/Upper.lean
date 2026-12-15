import ReasonComplexity.Bounds

/-! Upper bounds use only ordinary comparisons at the endpoint.
They work even for tied distances in a general drawing on the real line. -/
noncomputable section
namespace ReasonComplexity
open Finset
variable {I : Type} [DecidableEq I] {o : I} {s : Finset I}

def Best (o : I) (s : Finset I) (x : I → ℝ) (i : I) :=
  i ∈ s ∧ ∀ j ∈ s, dist (x o) (x i) ≤ dist (x o) (x j)

theorem restore {x : I → ℝ} {i j w : I} (keep : i ∈ s) (ne : i ≠ j)
    (le : dist (x o) (x i) ≤ dist (x o) (x j)) (b : Best o (s.erase j) x w) :
    Best o s x w := by
  refine ⟨mem_of_mem_erase b.1,fun k m => ?_⟩
  by_cases e : k = j
  · subst k; exact (b.2 _ (mem_erase.mpr ⟨ne,keep⟩)).trans le
  · exact b.2 _ (mem_erase.mpr ⟨e,m⟩)

def Ordinary (o : I) (t : Test I) := t.a = o ∧ t.half = false

def Uses (o : I) : Strategy I → Prop
  | .done _ => True
  | .ask t f => Ordinary o t ∧ ∀ a, Uses o (f a)

theorem tournament (out : o ∉ s) (ne : s.Nonempty) :
    ∃ p : Strategy I, Uses o p ∧ ∀ x, Best o s x (run p x) ∧ cost p x + 1 = s.card := by
  induction s using Finset.strongInductionOn with
  | _ s ih =>
    by_cases small : s.card ≤ 1
    · obtain ⟨i,hi⟩ := ne
      refine ⟨.done i,trivial,fun x => ⟨⟨hi,fun j hj => ?_⟩,?_⟩⟩
      · rw [card_le_one.mp small i hi j hj]; exact le_rfl
      · have := card_pos.mpr (show s.Nonempty from ⟨i,hi⟩)
        simp only [cost]; omega
    obtain ⟨i,hi,j,hj,d⟩ := one_lt_card.mp (by omega : 1 < s.card)
    obtain ⟨p,hp,rp⟩ := ih _ (erase_ssubset hj) (fun m => out (mem_of_mem_erase m))
      ⟨i,mem_erase.mpr ⟨d,hi⟩⟩
    obtain ⟨q,hq,rq⟩ := ih _ (erase_ssubset hi) (fun m => out (mem_of_mem_erase m))
      ⟨j,mem_erase.mpr ⟨d.symm,hj⟩⟩
    let t : Test I := ⟨o,i,j,fun e => out (e ▸ hi),fun e => out (e ▸ hj),d,false⟩
    refine ⟨.ask t (fun a => if a = .gt then q else p),⟨⟨rfl,rfl⟩,fun a => ?_⟩,fun x => ?_⟩
    · dsimp only; split <;> assumption
    · rw [run,cost]
      split
      next h =>
        have m := (rq x).2
        rw [card_erase_of_mem hi] at m
        exact ⟨restore hj d.symm (sign_gt.mp h).le (rq x).1,by omega⟩
      next h =>
        have m := (rp x).2
        rw [card_erase_of_mem hj] at m
        exact ⟨restore hi d (le_of_not_gt (mt sign_gt.mpr h)) (rp x).1,by omega⟩

/-- Use the entry for the old winner in the row of all its possible matches
against a new candidate. -/
def promote (a w : I) : List (Test I) → List Ordering → I
  | t :: ts, b :: bs =>
    if t.c = w then (if b = .gt then w else a) else promote a w ts bs
  | _, _ => a

theorem promote_correct (x : I → ℝ) {a w : I} (h : Best o s x w) (ts : List (Test I))
    (row : ∀ t ∈ ts, Ordinary o t ∧ t.b = a) (hit : ∃ t ∈ ts, t.c = w) :
    Best o (insert a s) x (promote a w ts (ts.map fun t => answer t x)) := by
  induction ts with
  | nil => simp at hit
  | cons t ts ih =>
    rw [List.map_cons,promote]
    split
    next eq =>
      obtain ⟨⟨e,f⟩,g⟩ := row t (by simp)
      have r : answer t x = .gt ↔ dist (x o) (x w) < dist (x o) (x a) := by
        simp [answer,sign_gt,first,second,e,f,g,eq]
      split
      next b =>
        refine ⟨mem_insert_of_mem h.1,fun j m => ?_⟩
        rcases mem_insert.mp m with rfl | k
        · exact (r.mp b).le
        · exact h.2 _ k
      next b =>
        refine ⟨mem_insert_self ..,fun j m => ?_⟩
        rcases mem_insert.mp m with rfl | k
        · exact le_rfl
        · exact (le_of_not_gt (mt r.mpr b)).trans (h.2 _ k)
    next eq =>
      refine ih (fun t m => row _ (List.mem_cons_of_mem _ m)) ?_
      simpa [eq] using hit

theorem all_pairs (out : o ∉ s) (ne : s.Nonempty) :
    ∃ (ts : List (Test I)) (report : List Ordering → I),
      (∀ t ∈ ts, Ordinary o t) ∧ ts.length = s.card.choose 2 ∧
      ∀ x, Best o s x (report (ts.map fun t => answer t x)) := by
  induction s using Finset.induction_on with
  | empty => simp at ne
  | @insert a s fresh ih =>
    have oa : o ≠ a := fun e => out (by simp [e])
    have os : o ∉ s := fun m => out (mem_insert_of_mem m)
    rcases s.eq_empty_or_nonempty with e | h
    · subst s
      exact ⟨[],fun _ => a,by simp [Best]⟩
    obtain ⟨ts,f,ordinary,count,good⟩ := ih os h
    let askOne := fun i : ↥s => (⟨o,a,i,oa,fun e => os (e ▸ i.property),
      fun e => fresh (e ▸ i.property),false⟩ : Test I)
    let row := s.attach.toList.map askOne
    have valid (t) (m : t ∈ row) : Ordinary o t ∧ t.b = a := by
      obtain ⟨i,_,rfl⟩ := List.mem_map.mp m
      exact ⟨⟨rfl,rfl⟩,rfl⟩
    refine ⟨ts ++ row,fun bs => promote a (f (bs.take ts.length)) row (bs.drop ts.length),
      ?_,?_,fun x => ?_⟩
    · intro t m
      exact (List.mem_append.mp m).elim (ordinary _) (fun k => (valid t k).1)
    · rw [List.length_append,count,card_insert_of_notMem fresh,Nat.choose_succ_succ s.card 1]
      simp [row,add_comm]
    · rw [List.map_append]
      generalize hts : ts.map (fun t => answer t x) = bs
      have len : ts.length = bs.length := by simp [← hts]
      dsimp only
      rw [len,List.take_left,List.drop_left,← hts]
      refine promote_correct x (good x) row valid ?_
      let i : ↥s := ⟨_,(good x).1⟩
      exact ⟨askOne i,List.mem_map.mpr ⟨i,by simp,rfl⟩,rfl⟩

theorem Best.nearest [Fintype I] {x : I → ℝ} {w : I}
    (best : Best o (univ.erase o) x w) (zero : x o = 0) (nn : ∀ i, 0 ≤ x i) :
    Nearest o x w := by
  refine ⟨(mem_erase.mp best.1).1,fun i h => ?_⟩
  simpa [Real.dist_eq,zero,abs_of_nonneg (nn i),abs_of_nonneg (nn w)] using
    best.2 i (mem_erase.mpr ⟨h,mem_univ _⟩)

end ReasonComplexity
