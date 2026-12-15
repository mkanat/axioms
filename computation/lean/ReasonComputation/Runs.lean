import ReasonComputation.Controller

/-! Realizing prefix tests and replacements on designated individuals. -/
noncomputable section
namespace ReasonComputation
open ReasonSpace.Paper.Display

/-- Walk two actual predecessor chains. Stop when the pattern ends. -/
inductive Match (d : Board) : ℝ → ℝ → ℝ → Prop
  | empty {u x} : top d u = none → Match d u x x
  | pair {u x v y z a} : top d u = some a → top d x = some a →
      Pop d u v → Pop d x y → Match d v y z → Match d u x z

/-- Copy the front of a replacement, working back from its empty end. -/
inductive Put : Board → ℝ → ℝ → Board → ℝ → Prop
  | empty {d u z} : top d u = none → Put d u z d z
  | pair {d e f u v z y x a} : top d u = some a → Pop d u v →
      Put d v z e y → Push e y a f x → Put d u z f x

variable {d e : Board} {u x : Word} {z : ℝ}

theorem match_iff (r : Ready d) (l : Stored d u) (s : Stored d x) :
    Match d (code u) (code x) z ↔ u <+: x ∧ z = code (rest u x) := by
  induction u generalizing x with
  | nil =>
    simp only [List.nil_prefix,true_and,rest]
    constructor
    · intro m
      cases m with
      | empty => rfl
      | pair g => rw [top_correct r l] at g; cases g
    · rintro rfl
      exact .empty (top_correct r l)
  | cons a u ih =>
    constructor
    · intro m
      cases m with
      | empty g => rw [top_correct r l] at g; cases g
      | pair h g i j t =>
        rw [top_correct r l] at h
        rw [top_correct r s] at g
        rw [pop_correct r l] at i
        rw [pop_correct r s] at j
        subst_vars
        cases x with
        | nil => cases g
        | cons b x =>
          simp only [List.head?_cons,Option.some.injEq] at h g
          subst_vars
          exact ⟨List.cons_prefix_cons.mpr ⟨rfl,((ih l.tail s.tail).mp t).1⟩,
            ((ih l.tail s.tail).mp t).2⟩
    · cases x with
      | nil => simp
      | cons b x =>
        rw [List.cons_prefix_cons]
        rintro ⟨⟨rfl,k⟩,eq⟩
        exact .pair (top_correct r l) (top_correct r s)
          ((pop_correct r l).mpr rfl) ((pop_correct r s).mpr rfl)
          ((ih l.tail s.tail).mpr ⟨k,eq⟩)

theorem put_word (r : Ready d) (l : Stored d u) (s : Stored d x) :
    (∃ e z, Put d (code u) (code x) e z) ∧
    ∀ e z, Put d (code u) (code x) e z →
      History d e ∧ Stored e (u ++ x) ∧ z = code (u ++ x) := by
  induction u generalizing d with
  | nil =>
    refine ⟨⟨_,_,.empty (top_correct r l)⟩,?_⟩
    intro e z p
    cases p with
    | empty => exact ⟨.start,s,rfl⟩
    | pair g => rw [top_correct r l] at g; cases g
  | cons a u ih =>
    obtain ⟨⟨e,y,t⟩,k⟩ := ih r l.tail s
    obtain ⟨g,m,rfl⟩ := k _ _ t
    obtain ⟨f,p⟩ := push_exists (retain g r) m a
    refine ⟨⟨_,_,.pair (top_correct r l) ((pop_correct r l).mpr rfl) t p⟩,?_⟩
    intro f z h
    cases h with
    | empty q => rw [top_correct r l] at q; cases q
    | pair q j u v =>
      rw [top_correct r l] at q
      simp only [List.head?_cons,Option.some.injEq] at q
      rw [pop_correct r l] at j
      subst_vars
      obtain ⟨g,m,rfl⟩ := k _ _ u
      obtain ⟨b,n⟩ := push_correct m v
      exact ⟨g.thenDo v.1,n,b⟩

def Holds (d : Board) (r : Row) := ∀ k, Stored d (r k)

def Written (d : Board) (b : Book) :=
  ∀ p ∈ b, Holds d p.1 ∧ Holds d p.2

theorem may_load (r : Ready d) (xs : List Word) :
    ∃ e, History d e ∧ ∀ x ∈ xs, Stored e x := by
  induction xs generalizing d with
  | nil => exact ⟨_,.start,by simp⟩
  | cons x xs ih =>
    obtain ⟨e,h,g⟩ := load r x
    obtain ⟨f,i,t⟩ := ih (retain h r)
    refine ⟨_,h.thenDo i,?_⟩
    intro y m
    rcases List.mem_cons.mp m with rfl|a
    · exact g.keep i
    · exact t _ a

theorem prepare (b : Book) (x : Row) :
    ∃ d, History seed d ∧ Ready d ∧ Written d b ∧ Holds d x := by
  obtain ⟨d,h,r⟩ := setup (d := seed) ⟨false,rfl⟩ ⟨true,rfl⟩
  let rows := x :: (b.map Prod.fst ++ b.map Prod.snd)
  obtain ⟨e,g,s⟩ := may_load r (rows.flatMap fun w => Finset.univ.toList.map w)
  have all (w) (m : w ∈ rows) : Holds e w := fun k =>
    s _ (List.mem_flatMap.mpr ⟨w,m,List.mem_map.mpr ⟨k,by simp,rfl⟩⟩)
  refine ⟨_,h.thenDo g,retain g r,fun p m => ⟨all _ ?_,all _ ?_⟩,all x (List.mem_cons_self ..)⟩
  · exact List.mem_cons_of_mem _ (List.mem_append_left _ (List.mem_map.mpr ⟨p,m,rfl⟩))
  · exact List.mem_cons_of_mem _ (List.mem_append_right _ (List.mem_map.mpr ⟨p,m,rfl⟩))

theorem depth_bound {d : Board} {w : List Letter} (s : Stored d w) :
    w.length + 1 ≤ Fintype.card d.labels := by
  have suffix (j : ℕ) : Stored d (w.drop j) := by
    induction j with
    | zero => simpa using s
    | succ j prev => simpa using prev.tail
  have has (i : Fin (w.length + 1)) : ∃ l, d.drawing l = code (w.drop i.val) :=
    (suffix i.val).point
  choose f hf using has
  have inj : Function.Injective f := by
    intro i j eq
    have same := congrArg d.drawing eq
    rw [hf,hf] at same
    have len := congrArg List.length (code_injective same)
    simp only [List.length_drop] at len
    exact Fin.ext (by omega)
  simpa using Fintype.card_le_of_injective f inj


theorem check_page {p : Page} {w : Row} (r : Ready d) (u : Holds d p.1) (s : Holds d w) :
    Fits p w ↔ ∀ k, ∃ z, Match d (code (p.1 k)) (code (w k)) z := by
  constructor
  · exact fun m k => ⟨_,(match_iff r (u k) (s k)).mpr ⟨m k,rfl⟩⟩
  · intro m k
    obtain ⟨_,t⟩ := m k
    exact ((match_iff r (u k) (s k)).mp t).1

theorem copy_all {p : Page} {w : Row} (r : Ready d) (u : Holds d p.2) (s : Holds d w)
    (m : Fits p w) (ks : List Slot) :
    ∃ e, History d e ∧ ∀ k ∈ ks, Stored e (copy p w k) := by
  induction ks generalizing d with
  | nil => exact ⟨_,.start,by simp⟩
  | cons k ks ih =>
    have rem : Stored d (rest (p.1 k) (w k)) := by
      have drop (a x : Word) (h : Stored d x) : Stored d (rest a x) := by
        induction a generalizing x with
        | nil => exact h
        | cons _ _ i => exact i _ h.tail
      have held := s k
      rw [match_page m k] at held
      simpa using drop (p.1 k) _ held
    obtain ⟨⟨e,z,t⟩,correct⟩ := put_word r (u k) rem
    obtain ⟨g,h,_⟩ := correct e z t
    obtain ⟨f,l,b⟩ := ih (retain g r) (fun j => (u j).keep g) (fun j => (s j).keep g)
    refine ⟨_,g.thenDo l,?_⟩
    intro i a
    rcases List.mem_cons.mp a with rfl|a
    · exact h.keep l
    · exact b i a

theorem realize {b : Book} {w y : Row} (r : Ready d) (u : Written d b) (s : Holds d w)
    (path : Relation.ReflTransGen (fun i j => next b i = some j) w y) :
    ∃ e, History d e ∧ Written e b ∧ Holds e y := by
  induction path with
  | refl => exact ⟨_,.start,u,s⟩
  | tail _ m ih =>
    obtain ⟨e,h,t,g⟩ := ih
    obtain ⟨p,v,fit,rfl⟩ := next_some m
    obtain ⟨f,l,k⟩ := copy_all (retain h r) (t p v).2 g fit Finset.univ.toList
    exact ⟨_,h.thenDo l,fun a i => ⟨fun j => ((t a i).1 j).keep l,fun j =>
      ((t a i).2 j).keep l⟩,fun j => k j (by simp)⟩

end ReasonComputation
