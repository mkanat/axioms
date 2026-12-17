import ReasonProof.Selection

/-! Finitely supported rules for derivations. Claims and their meanings
belong to the proof. Only an assumption actually used needs to be supplied. -/
namespace ReasonProof.Finitary
open ReasonProblem.Structural Reuse
universe u v
variable {C : Type u} {X : Type v} {R : (C → Prop) → C → Prop}
variable {B D S : C → Prop}

theorem rename (h : Listed B) (e : ∀ c, B c ↔ D c) : Listed D := by
  rcases (forced_fits list_positive _).mp h with k|⟨c, T, t, a⟩
  · exact closed list_positive _ (.inl (fun i b => k i ((e i).mpr b)))
  exact insert c t (fun i => (e i).symm.trans (a i))

theorem merge (h : Listed B) (k : Listed D) : Listed (fun c => B c ∨ D c) := by
  refine invariant list_positive (P := fun S => Listed (fun c => B c ∨ S c)) ?_ D k
  rintro T (none|⟨i, U, e, a⟩)
  · exact rename h fun c => ⟨Or.inl, fun q => q.elim id (fun w => (none c w).elim)⟩
  exact insert i e (fun c => (or_congr Iff.rfl (a c)).trans or_assoc.symm)

def localStep (R : (C → Prop) → C → Prop) (B P : C → Prop) (c : C) := B c ∨ R P c

theorem positive (pos : Positive R) (B : C → Prop) : Positive (localStep R B) :=
  fun {_ _} sub c h => h.elim Or.inl (fun r => .inr (pos sub c r))

abbrev Derived (R : (C → Prop) → C → Prop) (B : C → Prop) := Forced (localStep R B)

theorem given (pos : Positive R) : Below B (Derived R B) :=
  fun _ b => closed (positive pos _) _ (.inl b)

theorem infer (pos : Positive R) : Below (R (Derived R B)) (Derived R B) :=
  fun _ b => closed (positive pos _) _ (.inr b)

theorem least (pos : Positive R) (a : Below B D) (closedD : Below (R D) D) :
    Below (Derived R B) D :=
  invariant (positive pos _) (fun c h => h.elim (a c) (closedD c))

theorem weaken (pos : Positive R) (h : Below B D) :
    Below (Derived R B) (Derived R D) :=
  least pos (fun c k => given pos c (h c k)) (infer pos)

/-- A derived line can be retained and used in another derivation. -/
theorem cut (pos : Positive R) (h : Below B (Derived R D)) :
    Below (Derived R B) (Derived R D) := least pos h (infer pos)

def Sound (R : (C → Prop) → C → Prop) (trueAt : X → C → Prop) :=
  ∀ B x, Below B (trueAt x) → Below (Derived R B) (trueAt x)

theorem sound_iff (pos : Positive R) (trueAt : X → C → Prop) :
    Sound R trueAt ↔ ∀ x, Below (R (trueAt x)) (trueAt x) := by
  refine ⟨?_, fun h _ x sub => least pos sub (h x)⟩
  intro h x c r
  exact h _ x (fun _ => id) c (infer pos c (pos (given pos) c r))

/-- A rule may have arbitrarily many instances. Each successful instance
needs only a finite selection of premises. -/
def FiniteUse (R : (C → Prop) → C → Prop) :=
  ∀ P c, R P c → ∃ T, Listed T ∧ Below T P ∧ R T c

def Small (R : (C → Prop) → C → Prop) (B : C → Prop) (c : C) :=
  ∃ T, Listed T ∧ Below T B ∧ Derived R T c

theorem bundle (pos : Positive R) (h : Listed S) (sub : Below S (Small R B)) :
    ∃ T, Listed T ∧ Below T B ∧ Below S (Derived R T) := by
  refine invariant list_positive (P := fun Q => Below Q (Small R B) →
    ∃ T, Listed T ∧ Below T B ∧ Below Q (Derived R T)) ?_ S h sub
  rintro Q (none|⟨i, U, ih, e⟩) all
  · exact ⟨_, empty, fun _ k => k.elim, fun c k => (none c k).elim⟩
  obtain ⟨T, t, b, d⟩ := ih fun c k => all c ((e c).mpr (.inl k))
  obtain ⟨V, v, a, g⟩ := all i ((e i).mpr (.inr rfl))
  refine ⟨_, merge t v, fun c f => f.elim (b c) (a c), ?_⟩
  intro c q
  exact ((e c).mp q).elim (fun k => weaken pos (fun _ => Or.inl) c (d c k))
    (fun eq => eq.symm ▸ weaken pos (fun _ => Or.inr) i g)

theorem finite (pos : Positive R) (use : FiniteUse R) :
    Below (Derived R B) (Small R B) := by
  refine invariant (positive pos B) ?_
  rintro c (b|step)
  · refine ⟨_, added c empty, ?_, given pos c (.inr rfl)⟩
    exact fun _ h => h.elim False.elim (fun e => e.symm ▸ b)
  obtain ⟨S, s, a, r⟩ := use _ _ step
  obtain ⟨T, t, p, d⟩ := bundle pos s a
  exact ⟨T, t, p, infer pos c (pos d c r)⟩

theorem finite_iff (pos : Positive R) (use : FiniteUse R) (c : C) :
    Derived R B c ↔ Small R B c :=
  ⟨finite pos use c, fun ⟨_, _, sub, h⟩ => weaken pos sub c h⟩

end ReasonProof.Finitary
