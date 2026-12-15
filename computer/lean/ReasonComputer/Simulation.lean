import ReasonComputer.Record

/-! An unfinished record still denotes the last sealed configuration.
One seal corresponds to exactly one transition of the book. -/
noncomputable section
namespace ReasonComputer
open ReasonComputation Relation

def Current (c : Book) (x : Row) (z : Tape) :=
  ∃ w p, Loaded c x w ∧ z = draft p w ∧
    ∀ y ∈ next c x, ∃ r, payload y = p ++ r

variable {c : Book} {x y : Row} {w z : Tape} {p r : List Data}

theorem at_seal (h : Loaded c x w) : Current c x w :=
  ⟨w,[],h,rfl,fun y _ => ⟨payload y,rfl⟩⟩

theorem status (h : Current c x w) :
    read w = x ∧ (tick w = none ↔ next c x = none) := by
  obtain ⟨u,p,h,rfl,_⟩ := h
  obtain ⟨g,m,_⟩ := view h p
  exact ⟨m,by simp [tick,g,m]⟩

theorem next_sign (h : Loaded c x w) (m : y ∈ next c x)
    (split : payload y = p ++ r) :
    tick (draft p w) = some r.head? := by
  obtain ⟨g,u,v⟩ := view h p
  rw [tick,g,u,v,Option.mem_def.mp m,Option.map_some,split,rest_append]

theorem sealed (h : Loaded c x w) (_m : y ∈ next c x) :
    Loaded c y (save y w) := by
  obtain ⟨v,t,rfl⟩ := h
  exact ⟨keep v (none :: (payload y).reverse.map some),_,rfl⟩

theorem reflect_tick (h : Current c x w) (step : Tick w z) :
    Current c x z ∨ ∃ y ∈ next c x, Loaded c y z := by
  obtain ⟨u,p,h,rfl,pre⟩ := h
  obtain ⟨a,hz,rfl⟩ := step
  cases m : next c x with
  | none => simp [tick,(view h p).1,(view h p).2.1,m] at hz
  | some y =>
    obtain ⟨r,split⟩ := pre y m
    have ha := Option.some.inj (hz.symm.trans (next_sign h m split))
    subst a
    cases r with
    | nil =>
      rw [List.append_nil] at split
      subst p
      exact .inr ⟨y,rfl,sealed h m⟩
    | cons b r =>
      refine .inl ⟨u,p ++ [b],h,(draft_snoc p b u).symm,?_⟩
      intro t ht
      have eq := Option.some.inj (m.symm.trans ht)
      subst t
      exact ⟨r,by simpa using split⟩

/-- Even a fresh reader part way through the record can finish it. -/
theorem finish_row (h : Loaded c x w) (m : y ∈ next c x)
    (split : payload y = p ++ r) :
    ReflTransGen Tick (draft p w) (save y w) := by
  induction r generalizing p with
  | nil =>
    refine .single ⟨_,next_sign h m split,?_⟩
    simp [save,split]
  | cons b r ih =>
    refine .head ⟨_,next_sign h m split,(draft_snoc p b w)⟩ (ih (p := p ++ [b]) ?_)
    simpa using split

theorem simulate (h : Loaded c x w) (path : ReflTransGen (fun i j => next c i = some j) x y) :
    ∃ z, ReflTransGen Tick w z ∧ Loaded c y z := by
  induction path with
  | refl => exact ⟨w,.refl,h⟩
  | @tail s t _ step ih =>
    obtain ⟨u,r,k⟩ := ih
    have a := finish_row k step (p := []) (r := payload t) rfl
    exact ⟨_,r.trans a,sealed k step⟩

theorem trace (h : Loaded c x w) (path : ReflTransGen Tick w z) :
    ∃ y, ReflTransGen (fun i j => next c i = some j) x y ∧ Current c y z := by
  induction path with
  | refl => exact ⟨_,.refl,at_seal h⟩
  | tail _ step ih =>
    obtain ⟨t,r,k⟩ := ih
    rcases reflect_tick k step with a|⟨b,g,a⟩
    · exact ⟨_,r,a⟩
    · exact ⟨_,r.tail g,at_seal a⟩

def Closed (w : Tape) (y : Row) :=
  ∃ z, ReflTransGen Tick w z ∧ tick z = none ∧ read z = y

theorem simulation (h : Loaded c x w) :
    Closed w y ↔ Result c x y := by
  unfold Result
  constructor
  · rintro ⟨z,path,stop,rfl⟩
    obtain ⟨t,r,k⟩ := trace h path
    rw [(status k).1]
    exact ⟨r,(status k).2.mp stop⟩
  · rintro ⟨path,stop⟩
    obtain ⟨z,r,k⟩ := simulate h path
    obtain ⟨g,a⟩ := status (at_seal k)
    exact ⟨z,r,a.mpr stop,g⟩

end ReasonComputer
