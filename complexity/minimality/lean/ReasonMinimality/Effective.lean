import ReasonComputation.Universal

/-! Computability and cost of translation. Every observation includes the
program number, input and budget. No effectiveness condition is imposed
on the choice of a replacement algorithm in the lower bound. -/
noncomputable section
namespace ReasonMinimality
open ReasonComputation Denumerable Nat.Partrec.Code

abbrev Request := ℕ × ℕ × ℕ

structure Model where
  observe : Request → Option ℕ
  effective : Computable observe
  stable : ∀ {p n t u y : ℕ}, t ≤ u → observe (p,n,t) = some y →
    observe (p,n,u) = some y

def Model.run (M : Model) (p n : ℕ) := Nat.rfindOpt fun t => M.observe (p,n,t)

theorem result (M : Model) (p n y : ℕ) :
    y ∈ M.run p n ↔ ∃ t, M.observe (p,n,t) = some y :=
  Nat.rfindOpt_mono (fun le h => M.stable le h)

theorem run_partrec (M : Model) : Partrec₂ M.run := by
  apply Partrec.rfindOpt (f := fun a : ℕ × ℕ => fun t => M.observe (a.1,a.2,t))
  exact M.effective.comp ((Computable.fst.comp Computable.fst).pair
    ((Computable.snd.comp Computable.fst).pair Computable.snd))

/-- The index is translated once, independently of the data. -/
theorem specialize (M : Model) :
    ∃ tr : ℕ → ℕ, Computable tr ∧ ∀ p n, interpret (tr p) n = M.run p n := by
  have h : Partrec (fun z : ℕ => M.run z.unpair.1 z.unpair.2) :=
    (run_partrec M).comp (Computable.fst.comp Computable.unpair)
      (Computable.snd.comp Computable.unpair)
  obtain ⟨c,hc⟩ := Nat.Partrec.Code.exists_code.mp (Partrec.nat_iff.mp h)
  refine ⟨fun p => Encodable.encode (c.curry p),
    Computable.encode.comp (primrec₂_curry.to_comp.comp (Computable.const c) Computable.id),?_⟩
  intro p n
  simp only [interpret,ofNat_encode,eval_curry,hc,Nat.unpair_pair]

theorem one_book :
    ∃ c : Program, ∀ M : Model, ∃ tr : ℕ → ℕ, Computable tr ∧
      ∀ p n w, Result (compile c) (input c (tr p) n) w ↔
        ∃ t y, M.observe (p,n,t) = some y ∧ output c y = w := by
  obtain ⟨c,hc⟩ := fixed_table
  refine ⟨c,fun M => ?_⟩
  obtain ⟨tr,ct,ht⟩ := specialize M
  refine ⟨tr,ct,fun p n w => ?_⟩
  rw [execute hc,ht]
  simp only [result]
  exact ⟨fun ⟨y,⟨t,h⟩,e⟩ => ⟨t,y,h,e⟩,fun ⟨t,y,h,e⟩ => ⟨y,⟨t,h⟩,e⟩⟩

/-- A concrete effective model. Fuel here is mathlib evaluation fuel,
not a count of steps of the compiled book. -/
def reference : Model where
  observe a := evaln a.2.2 (ofNat Index a.1) a.2.1
  effective := primrec_evaln.to_comp.comp
    (((Computable.snd.comp Computable.snd).pair
      ((Computable.ofNat Index).comp Computable.fst)).pair (Computable.fst.comp Computable.snd))
  stable le h := evaln_mono le h

theorem reference_correct (p n : ℕ) : reference.run p n = interpret p n := by
  exact (eval_eq_rfindOpt (ofNat Index p) n).symm

/-- No special numbering for the target is needed beyond an effective
implementation of the universal function. -/
def Universal (T : Model) :=
  ∃ code : ℕ → ℕ, Computable code ∧ ∀ p n, T.run (code p) n = interpret p n

theorem reference_universal : Universal reference :=
  ⟨id,Computable.id,reference_correct⟩

def Implements (S T : Model) (tr : ℕ → ℕ) :=
  ∀ p n, T.run (tr p) n = S.run p n

theorem translate (S T : Model) (h : Universal T) :
    ∃ tr, Computable tr ∧ Implements S T tr := by
  obtain ⟨f,hf,e⟩ := specialize S
  obtain ⟨g,hg,hg'⟩ := h
  exact ⟨_,hg.comp hf,fun p n => (hg' (f p) n).trans (e p n)⟩

/-- If the source has not finished by t there is no obligation.
Otherwise search for a sufficient target budget. -/
def watch (S T : Model) (tr : ℕ → ℕ) (a : Request) (s : ℕ) : Option ℕ :=
  (S.observe a).casesOn (some 0) (fun _ => (T.observe (tr a.1,a.2.1,s)).map (fun _ => s))

theorem watch_effective (S T : Model) {tr : ℕ → ℕ} (ct : Computable tr) :
    Computable₂ (watch S T tr) := by
  have evalT : Computable (fun z : (Request × ℕ) × ℕ =>
      T.observe (tr z.1.1.1,z.1.1.2.1,z.1.2)) := by
    have a : Computable (fun z : (Request × ℕ) × ℕ => z.1.1) :=
      Computable.fst.comp Computable.fst
    exact T.effective.comp ((ct.comp (Computable.fst.comp a)).pair
      ((Computable.fst.comp (Computable.snd.comp a)).pair (Computable.snd.comp Computable.fst)))
  exact (S.effective.comp Computable.fst).option_casesOn (Computable.const (some 0))
    (g := fun z : Request × ℕ => fun _ : ℕ =>
      (T.observe (tr z.1.1,z.1.2.1,z.2)).map (fun _ => z.2))
    (evalT.option_map (g := fun z : (Request × ℕ) × ℕ => fun _ : ℕ => z.1.2)
      ((Computable.snd.comp Computable.fst).comp Computable.fst))

theorem overhead {S T : Model} {tr : ℕ → ℕ} (ct : Computable tr) (ok : Implements S T tr) :
    ∃ g : Request → ℕ, Computable g ∧ ∀ p n t y,
      S.observe (p,n,t) = some y → T.observe (tr p,n,g (p,n,t)) = some y := by
  let search (a : Request) := Nat.rfindOpt (watch S T tr a)
  have total (a : Request) : (search a).Dom := by
    rcases a with ⟨p,n,t⟩
    apply Nat.rfindOpt_dom.mpr
    cases h : S.observe (p,n,t) with
    | none => exact ⟨0,0,by simp [watch,h]⟩
    | some y =>
      have hy : y ∈ T.run (tr p) n := by rw [ok]; exact (result S p n y).mpr ⟨t,h⟩
      obtain ⟨s,hs⟩ := (result T _ _ _).mp hy
      exact ⟨s,s,by simp [watch,h,hs]⟩
  refine ⟨fun a => (search a).get (total a),?_,?_⟩
  · exact (Partrec.rfindOpt (watch_effective S T ct)).of_eq
      (fun a => (Part.some_get (total a)).symm)
  · intro p n t y h
    have hit := Nat.rfindOpt_spec (Part.get_mem (total (p,n,t)))
    obtain ⟨s,hs⟩ := hit
    simp only [watch,h,Option.mem_def,Option.map_eq_some_iff] at hs
    obtain ⟨z,hz,e⟩ := hs
    dsimp only
    rw [← e]
    have hy : y ∈ T.run (tr p) n := by rw [ok]; exact (result S p n y).mpr ⟨t,h⟩
    rw [← Part.mem_unique ((result T _ _ _).mpr ⟨s,hz⟩) hy]
    exact hz

/-- List a program, a proposed bound and a padding parameter in the input. -/
def challenge (p k r : ℕ) := Nat.pair p (Nat.pair k r)

def flipZero (x : ℕ) : ℕ := Nat.casesOn x 1 (fun _ => 0)

def escape (T : Model) (g : ℕ → ℕ → ℕ) (n : ℕ) :=
  flipZero ((T.observe (n.unpair.1,n,g n.unpair.2.unpair.1 n)).getD 0)

theorem escape_effective (T : Model) {g : ℕ → ℕ → ℕ} (cg : Computable₂ g) :
    Computable (escape T g) := by
  have p := Computable.fst.comp Computable.unpair
  have k := p.comp (Computable.snd.comp Computable.unpair)
  have a := T.effective.comp (p.pair (Computable.id.pair (cg.comp k Computable.id)))
  exact (a.option_getD (Computable.const 0)).nat_casesOn (Computable.const 1)
    (h := fun _ _ => 0) (Computable.const 0)

theorem bit (T : Model) (g : ℕ → ℕ → ℕ) (n : ℕ) :
    escape T g n = 0 ∨ escape T g n = 1 := by
  unfold escape flipZero
  cases (T.observe _).getD 0 <;> simp

def Computes (T : Model) (p : ℕ) (f : ℕ → ℕ) := ∀ n, T.run p n = Part.some (f n)

/-- Every correct algorithm, without any constraint on how it was found,
misses each proposed bound at arbitrarily large inputs. -/
theorem missed {T : Model} {g : ℕ → ℕ → ℕ} {p : ℕ} (ok : Computes T p (escape T g))
    (k r : ℕ) : ∃ n ≥ r, T.observe (p,n,g k n) = none := by
  let n := challenge p k r
  refine ⟨n,(Nat.right_le_pair k r).trans (Nat.right_le_pair p _),?_⟩
  cases h : T.observe (p,n,g k n) with
  | none => rfl
  | some y =>
    have e := (result T p n y).mpr ⟨g k n,h⟩
    rw [ok] at e
    have un : n.unpair = (p,Nat.pair k r) := Nat.unpair_pair _ _
    simp only [Part.mem_some_iff,escape,un,Nat.unpair_pair,h,Option.getD_some] at e
    cases y <;> simp [flipZero] at e

theorem realized {T : Model} (u : Universal T) {f : ℕ → ℕ} (cf : Computable f) :
    ∃ p, Computes T p f := by
  obtain ⟨code,_,sim⟩ := u
  obtain ⟨c,hc⟩ := Nat.Partrec.Code.exists_code.mp (Partrec.nat_iff.mp cf.partrec)
  refine ⟨code (Encodable.encode c),fun n => ?_⟩
  rw [sim,interpret,ofNat_encode,hc]
  rfl

/-- One new total instruction. All old programs and their costs remain. -/
def extend (T : Model) {f : ℕ → ℕ} (cf : Computable f) : Model where
  observe a := Nat.casesOn a.1
    (Nat.casesOn a.2.2 none (fun _ => some (f a.2.1)))
    (fun p => T.observe (p,a.2))
  effective := by
    have old : Computable₂ (fun a : Request => fun p => T.observe (p,a.2)) :=
      T.effective.comp (Computable.snd.pair (Computable.snd.comp Computable.fst))
    have new : Computable (fun a : Request =>
        Nat.casesOn (motive := fun _ => Option ℕ) a.2.2 (none : Option ℕ) (fun _ => some (f a.2.1))) :=
      (Computable.snd.comp Computable.snd).nat_casesOn (Computable.const none)
        (h := fun (a : Request) (_ : ℕ) => some (f a.2.1))
        (Computable.option_some_iff.mpr
          (cf.comp ((Computable.fst.comp Computable.snd).comp Computable.fst)))
    exact Computable.fst.nat_casesOn new old
  stable := by
    intro p n t u y le h
    cases p with
    | succ p => exact T.stable le h
    | zero =>
      cases t <;> cases u <;> simp_all

theorem retains (T : Model) {f : ℕ → ℕ} (cf : Computable f) (p n t : ℕ) :
    (extend T cf).observe (p+1,n,t) = T.observe (p,n,t) := rfl

theorem extend_universal {T : Model} (u : Universal T) {f : ℕ → ℕ} (cf : Computable f) :
    Universal (extend T cf) := by
  obtain ⟨code,c,h⟩ := u
  exact ⟨_,Computable.succ.comp c,fun p n => h p n⟩

theorem no_uniform_rate {T : Model} (u : Universal T) {g : ℕ → ℕ → ℕ} (cg : Computable₂ g) :
    ∃ (S : Model) (f : ℕ → ℕ), Universal S ∧ Computable f ∧
      (∀ p n t, S.observe (p+1,n,t) = T.observe (p,n,t)) ∧
      (∀ n, (f n = 0 ∨ f n = 1) ∧ S.observe (0,n,0) = none ∧
        S.observe (0,n,1) = some (f n)) ∧
      (∃ p, Computes T p f) ∧
      ∀ p, Computes T p f → ∀ k r, ∃ n ≥ r, T.observe (p,n,g k n) = none := by
  have c := escape_effective T cg
  exact ⟨extend T c,escape T g,extend_universal u c,c,retains T c,
    fun n => ⟨bit T g n,rfl,rfl⟩,realized u c,fun _ h => missed h⟩

theorem polynomial_budgets :
    Computable₂ (fun k n : ℕ => (n+2)^k) := by
  have a : Computable (fun z : ℕ × ℕ => z.2 + 2) :=
    Primrec.nat_add.to_comp.comp Computable.snd (Computable.const 2)
  have power : Computable (fun z : ℕ × ℕ =>
      Nat.rec (motive := fun _ => ℕ) 1 (fun _ x => x*(z.2+2)) z.1) :=
    Computable.fst.nat_rec (Computable.const 1)
      (h := fun z x => x.2 * (z.2+2))
      (Primrec.nat_mul.to_comp.comp (Computable.snd.comp Computable.snd)
        (a.comp Computable.fst))
  apply power.of_eq
  rintro ⟨k,n⟩
  change Nat.rec (motive := fun _ => ℕ) 1 (fun _ x => x*(n+2)) k = (n+2)^k
  induction k <;> simp_all [pow_succ]

/-- Remove dependence on the particular data by covering a finite box of
requests. A sum is sufficient here, and makes no efficiency claim. -/
def cover (f : ℕ → ℕ) (k : ℕ) : ℕ :=
  Nat.rec (motive := fun _ => ℕ) (f 0) (fun i acc => acc + f (i+1)) k

theorem cover_effective {f : ℕ → ℕ} (cf : Computable f) : Computable (cover f) :=
  Computable.id.nat_rec (Computable.const (f 0))
    (h := fun _ z => z.2 + f (z.1+1))
    (Primrec.nat_add.to_comp.comp (Computable.snd.comp Computable.snd)
      (cf.comp (Computable.succ.comp (Computable.fst.comp Computable.snd))))

theorem covered (f : ℕ → ℕ) {i k : ℕ} (le : i ≤ k) : f i ≤ cover f k := by
  induction le with
  | refl =>
    cases i with
    | zero => exact le_refl _
    | succ i => exact Nat.le_add_left _ (cover f i)
  | @step k _ ih => exact ih.trans (Nat.le_add_right (cover f k) _)

theorem pair_mono {a b c d : ℕ} (x : a ≤ c) (y : b ≤ d) : Nat.pair a b ≤ Nat.pair c d := by
  apply le_trans (b := Nat.pair c b)
  · rcases x.eq_or_lt with rfl | h
    · exact le_refl _
    · exact (Nat.pair_lt_pair_left _ h).le
  · rcases y.eq_or_lt with rfl | h
    · exact le_refl _
    · exact (Nat.pair_lt_pair_right _ h).le

theorem uniform_box {S T : Model} {tr : ℕ → ℕ} (ct : Computable tr) (ok : Implements S T tr) :
    ∃ H : Request → ℕ, Computable H ∧ ∀ P N B p n t y, p ≤ P → n ≤ N → t ≤ B →
      S.observe (p,n,t) = some y → T.observe (tr p,n,H (P,N,B)) = some y := by
  obtain ⟨g,cg,h⟩ := overhead ct ok
  let f := fun i : ℕ => g (i.unpair.1,i.unpair.2.unpair)
  have cf : Computable f := cg.comp ((Computable.fst.comp Computable.unpair).pair
    (Computable.unpair.comp (Computable.snd.comp Computable.unpair)))
  refine ⟨fun z => cover f (Nat.pair z.1 (Nat.pair z.2.1 z.2.2)),
    (cover_effective cf).comp (Primrec₂.natPair.to_comp.comp Computable.fst
      (Primrec₂.natPair.to_comp.comp (Computable.fst.comp Computable.snd)
        (Computable.snd.comp Computable.snd))),?_⟩
  intro P N B p n t y hp hn ht e
  apply T.stable _ (h p n t y e)
  simpa only [f,Nat.unpair_pair] using covered f (pair_mono hp (pair_mono hn ht))

end ReasonMinimality
