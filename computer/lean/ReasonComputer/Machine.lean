import ReasonComputer.Observe
import ReasonComputer.Simulation

/-! One relation on displays. The page book occurs only on the line. -/
noncomputable section
namespace ReasonComputer
open ReasonSpace ReasonComputation ReasonSpace.Paper ReasonSpace.Paper.Display Relation

/-- The new place is unspecified. Only the two ties constrain it.
The drawing is a certificate of a preserving extension. -/
def Place (d : Board) (i j : d.labels) (e : Board) :=
  ∃ (z : ℝ) (s : Laws (Option d.labels)) (h : RepresentsAll (System.insert d.drawing z) s),
    Extends d.decisions s ∧ e = (⟨_,inferInstance,s,_,h⟩ : Board) ∧
    s.M (atom (some i)) (atom (some j)) (atom none)

def Choose (d : Board) (i j : d.labels) :=
  ∃ w k a, Reading (sees d) k j w ∧ tick w = some a ∧ i = k a

def Pulse (d e : Board) := ∃ i j, Choose d i j ∧ Place d i j e

def Stop (d : Board) (y : Row) :=
  ∃ w k t, Reading (sees d) k t w ∧ tick w = none ∧ read w = y

def Returns (d : Board) (y : Row) :=
  ∃ e, ReflTransGen Pulse d e ∧ Stop e y

def Ready (b : Book) (x : Row) (d : Board) := Prints d (startTape b x)

variable {d e : Board} {w z : Tape} {x y : Row} {b : Book}

theorem choice_iff (h : Prints d w) (i j : d.labels) :
    Choose d i j ↔ ∃ a, tick w = some a ∧ d.drawing i = key a ∧ d.drawing j = tip w := by
  constructor
  · rintro ⟨u,k,a,r,g,rfl⟩
    obtain ⟨rfl,f,t⟩ := reading_sound h r
    exact ⟨a,g,f a,t⟩
  · rintro ⟨a,g,f,t⟩
    obtain ⟨k,u,r⟩ := reading_exists h
    obtain ⟨_,a',m⟩ := reading_sound h r
    have eq := d.verifies.1 (m.trans t.symm)
    subst u
    exact ⟨_,k,a,r,g,d.verifies.1 (f.trans (a' a).symm)⟩

theorem unique_choice (h : Prints d w) {i j i' j' : d.labels}
    (l : Choose d i j) (r : Choose d i' j') : i = i' ∧ j = j' := by
  obtain ⟨a,g,f,t⟩ := (choice_iff h _ _).mp l
  obtain ⟨a',g',f',t'⟩ := (choice_iff h _ _).mp r
  cases Option.some.inj (g.symm.trans g')
  exact ⟨d.verifies.1 (f.trans f'.symm),d.verifies.1 (t.trans t'.symm)⟩

theorem one_pulse (h : Prints d w) (step : Pulse d e) :
    ∃ a, tick w = some a ∧ History d e ∧ Prints e (a :: w) := by
  obtain ⟨i,j,q,z,s,hv,k,rfl,m⟩ := step
  obtain ⟨a,g,f,t⟩ := (choice_iff h _ _).mp q
  have ne : i ≠ j := by
    intro eq
    rw [eq,t] at f
    linarith [big w,key_range a]
  have eq := (hv.midpoint_test (by simp [ne]) (by simp) (by simp)).mp m
  rw [extend_iff] at eq
  simp only [System.insert,f,t] at eq
  refine ⟨a,g,History.start.step k hv i j (.inr m),fun x => ?_⟩
  rw [marks,List.mem_cons,tip,← h]
  constructor
  · rintro ⟨_|u,rfl⟩
    · exact .inl eq
    · exact .inr ⟨u,rfl⟩
  · rintro (rfl|⟨u,rfl⟩)
    · exact ⟨none,eq⟩
    · exact ⟨some u,rfl⟩

theorem lift_tick (h : Prints d w) {a} (m : tick w = some a) :
    ∃ e, Pulse d e ∧ Prints e (a :: w) := by
  obtain ⟨e,⟨s,hv,l,rfl,i,j,f,t,g⟩,_,n⟩ := append h a
  exact ⟨_,⟨i,j,(choice_iff h _ _).mpr ⟨a,m,f,t⟩,_,s,hv,l,rfl,g⟩,n⟩

theorem progress (h : Prints d w) (live : tick w ≠ none) : ∃ e, Pulse d e := by
  obtain ⟨_,m⟩ := Option.ne_none_iff_exists'.mp live
  obtain ⟨e,g,_⟩ := lift_tick h m
  exact ⟨e,g⟩

theorem lift_path (h : Prints d w) (path : ReflTransGen Tick w z) :
    ∃ e, ReflTransGen Pulse d e ∧ Prints e z := by
  induction path with
  | refl => exact ⟨d,.refl,h⟩
  | tail _ step ih =>
    obtain ⟨b,r,g⟩ := ih
    obtain ⟨a,m,rfl⟩ := step
    obtain ⟨e,t,k⟩ := lift_tick g m
    exact ⟨e,r.tail t,k⟩

theorem project_path (h : Prints d w) (path : ReflTransGen Pulse d e) :
    History d e ∧ ∃ z, ReflTransGen Tick w z ∧ Prints e z := by
  induction path with
  | refl => exact ⟨.start,w,.refl,h⟩
  | tail _ step ih =>
    obtain ⟨k,u,r,g⟩ := ih
    obtain ⟨a,m,t,b⟩ := one_pulse g step
    exact ⟨k.thenDo t,_,r.tail ⟨a,m,rfl⟩,b⟩

theorem runs (h : Prints d w) : Returns d y ↔ Closed w y := by
  constructor
  · rintro ⟨e,path,z,_,_,g,stop,rfl⟩
    obtain ⟨_,u,r,k⟩ := project_path h path
    cases (reading_sound k g).1
    exact ⟨_,r,stop,rfl⟩
  · rintro ⟨z,path,stop,rfl⟩
    obtain ⟨e,t,g⟩ := lift_path h path
    obtain ⟨a,i,p⟩ := reading_exists g
    exact ⟨e,t,z,a,i,p,stop,rfl⟩


theorem prepare (b : Book) (x : Row) : ∃ d, History seed d ∧ Ready b x d :=
  construct (startTape b x)

theorem execution (h : Ready b x d) : Returns d y ↔ Result b x y :=
  (runs h).trans (simulation (loaded_start ..))

/-- A pulse count is external to the machine. -/
inductive Pulses (d : Board) : ℕ → Board → Prop
  | start : Pulses d 0 d
  | next {n e b} : Pulses d n e → Pulse e b → Pulses d (n+1) b

theorem Pulses.path {k} (h : Pulses d k e) : ReflTransGen Pulse d e := by
  induction h with
  | start => exact .refl
  | next _ m ih => exact ih.tail m

theorem exact_size {k} (h : Pulses d k e) :
    Fintype.card e.labels = Fintype.card d.labels + k := by
  induction h with
  | start => rfl
  | next _ m ih =>
    obtain ⟨_,_,_,_,_,_,_,rfl,_⟩ := m
    change Fintype.card (Option _) = _
    rw [Fintype.card_option,ih,Nat.add_assoc]

theorem after_tick (s : Tick w z) : Closed w y ↔ Closed z y := by
  obtain ⟨a,h,rfl⟩ := s
  constructor
  · rintro ⟨t,r,b,m⟩
    rcases r.cases_head with rfl|⟨u,⟨g,k,rfl⟩,r⟩
    · simp [h] at b
    · cases Option.some.inj (h.symm.trans k)
      exact ⟨_,r,b,m⟩
  · rintro ⟨t,r,b,m⟩
    exact ⟨_,r.head ⟨a,h,rfl⟩,b,m⟩

/-- Replacing the Observer after any number of placements preserves
the entire set of eventual answers, including the empty set. -/
theorem restart (h : Prints d w) (path : ReflTransGen Pulse d e) :
    Returns d y ↔ Returns e y := by
  induction path with
  | refl => rfl
  | tail path step ih =>
    obtain ⟨_,u,_,m⟩ := project_path h path
    obtain ⟨a,g,_,b⟩ := one_pulse m step
    exact ih.trans ((runs m).trans ((after_tick ⟨a,g,rfl⟩).trans (runs b).symm))

end ReasonComputer
