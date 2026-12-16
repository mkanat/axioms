import ReasonProblem.Logic.Program

/-! A finite run uses only data and finite bodies with their supplied entries.
Every code has such a run. The proof produces the output and the run, without
a choice of witnesses from existence in Prop. -/
namespace ReasonProblem.Script
open Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false

inductive Data : Kind → Type where
  | unit : Data .unit
  | num (n : Count) : Data .num
  | both (x : Data s) (y : Data t) : Data (.both s t)
  | first (x : Data s) : Data (.choice s t)
  | second (x : Data t) : Data (.choice s t)
  | kept (p : Code (.both s t) u) (x : Data s) : Data (.give t u)

inductive Run : {s t : Kind} → Code s t → Data s → Data t → Type where
  | use : Run .use x x
  | thenDo : Run p x y → Run q y z → Run (.thenDo p q) x z
  | skip : Run .skip x .unit
  | pair : Run p x a → Run q x b → Run (.pair p q) x (.both a b)
  | left : Run .left (.both x y) x
  | right : Run .right (.both x y) y
  | first : Run p x a → Run (.first p) x (.first a)
  | second : Run q x b → Run (.second q) x (.second b)
  | branchL : Run r x (.first a) → Run p (.both x a) y → Run (.branch r p q) x y
  | branchR : Run r x (.second b) → Run q (.both x b) y → Run (.branch r p q) x y
  | keep : Run (.keep p) x (.kept p x)
  | fill : Run p x (.kept b w) → Run q x a → Run b (.both w a) y → Run (.fill p q) x y
  | base : Run .base x (.num zero)
  | step : Run p x (.num n) → Run (.step p) x (.num (next n))
  | start : Run r x (.num zero) → Run z x y → Run (.repeatOn r z f) x y
  | more : Run r x (.num (next i)) → Run (.repeatOn (.atValue i) z f) x u →
      Run f (.both x (.both (.num i) u)) y → Run (.repeatOn r z f) x y

variable {s t u v : Kind}

/-- At higher types only a written body with retained entries can supply
a rule. Its use must itself have a finite run on every supplied argument. -/
def Matches : (t : Kind) → Data t → Value t → Type
  | .unit,d,w => PLift (d = .unit ∧ w = ())
  | .num,d,n => PLift (d = .num n)
  | .both a b,d,w => (y : Data a) × (z : Data b) ×
      PLift (d = .both y z) × Matches a y w.1 × Matches b z w.2
  | .choice a b,d,w =>
      ((y : Data a) × (v : Value a) × PLift (d = .first y ∧ w = .inl v) × Matches a y v) ⊕
      ((y : Data b) × (v : Value b) × PLift (d = .second y ∧ w = .inr v) × Matches b y v)
  | .give a b,d,w => (h : Kind) × (p : Code (.both h a) b) × (e : Data h) ×
      PLift (d = .kept p e) ×
      ((x : Data a) → (v : Value a) → Matches a x v →
        (y : Data b) × Run p (.both e x) y × Matches b y (w v))

abbrev Works (p : Code s t) :=
  ∀ (x : Data s) (v : Value s), Matches s x v →
    (y : Data t) × Run p x y × Matches t y (eval p v)

def constant (x : Data s) : ∀ n, Run (.atValue n) x (.num n) :=
  Attach.attach (P := fun n => Run (.atValue n) x (.num n)) .base (fun _ h => .step h)

def repeats (r : Code s .num) (z : Code s t) (f : Code (.both s (.both .num t)) t)
    (hr : Works r) (hz : Works z) (hf : Works f) : Works (.repeatOn r z f) := by
  intro x v ok
  obtain ⟨out,trial,m⟩ := hr x v ok
  let result := Attach.recOn (eval z v) (fun i y => eval f (v,(i,y)))
  /- Carry the literal and semantic value as well as the actual output.
  Reconstructing either previous computation at every step can be expensive
  when a rule itself builds another rule. The equalities are erased. -/
  let need := fun n => (p : Code s .num) × PLift (p = .atValue n) × Run p x (.num n) ×
    (w : Value t) × PLift (w = result n) ×
    ((q : Code s .num) → Run q x (.num n) →
      (y : Data t) × Run (.repeatOn q z f) x y × Matches t y w)
  have initial : need zero := by
    obtain ⟨y,run,k⟩ := hz x v ok
    exact ⟨.base,⟨rfl⟩,.base,eval z v,⟨rfl⟩,fun _ b => ⟨y,.start b run,k⟩⟩
  have step : ∀ i, need i → need (next i) := by
    rintro i ⟨p,⟨ep⟩,hp,w,⟨ew⟩,ih⟩
    obtain ⟨y,run,k⟩ := ih p hp
    obtain ⟨u,last,j⟩ := hf (.both x (.both (.num i) y)) (v,(i,w))
      ⟨_,_,⟨rfl⟩,ok,_,_,⟨rfl⟩,⟨rfl⟩,k⟩
    have eq : result (next i) = eval f (v,(i,result i)) :=
      Attach.continue_at (P := fun _ => Value t) _ (fun a u => eval f (v,(a,u))) i
    have law : eval f (v,(i,w)) = result (next i) := by rw [ew,eq]
    exact ⟨.step p,⟨congrArg Code.step ep⟩,.step hp,_,⟨law⟩,
      fun _ b => ⟨u,.more b (ep ▸ run) last,j⟩⟩
  have e : out = .num (eval r v) := m.down
  obtain ⟨_,_,_,w,⟨ew⟩,finish⟩ := Attach.attach (P := need) initial step (eval r v)
  obtain ⟨y,k,l⟩ := finish r (e ▸ trial)
  exact ⟨y,k,Eq.mp (congrArg (Matches t y) ew) l⟩

def execution : {s t : Kind} → (p : Code s t) → Works p
  | _,_, .use => by exact fun x _ h => ⟨x,.use,h⟩
  | _,_, .thenDo p q => by
    intro x v h
    obtain ⟨y,r,k⟩ := execution p x v h
    obtain ⟨z,s,g⟩ := execution q y _ k
    exact ⟨z,.thenDo r s,g⟩
  | _,_, .skip => by exact fun _ _ _ => ⟨_,.skip,⟨rfl,rfl⟩⟩
  | _,_, .pair p q => by
    intro x v h
    obtain ⟨y,r,k⟩ := execution p x v h
    obtain ⟨z,s,g⟩ := execution q x v h
    exact ⟨_,.pair r s,_,_,⟨rfl⟩,k,g⟩
  | _,_, .left => by
    rintro x v ⟨a,b,⟨e⟩,h,_⟩
    cases e
    exact ⟨a,.left,h⟩
  | _,_, .right => by
    rintro x v ⟨a,b,⟨e⟩,_,h⟩
    cases e
    exact ⟨b,.right,h⟩
  | _,_, .first p => by
    intro x v h
    obtain ⟨y,r,k⟩ := execution p x v h
    exact ⟨_,.first r,.inl ⟨_,_,⟨rfl,rfl⟩,k⟩⟩
  | _,_, .second q => by
    intro x v h
    obtain ⟨y,r,k⟩ := execution q x v h
    exact ⟨_,.second r,.inr ⟨_,_,⟨rfl,rfl⟩,k⟩⟩
  | _,_, @Code.branch s t u v test p q => by
    intro x w h
    obtain ⟨y,r,k⟩ := execution test x w h
    change (_ ⊕ _) at k
    change (z : Data v) × _ × Matches v z
      (Sum.elim (fun l => eval p (w,l)) (fun l => eval q (w,l)) (eval test w))
    cases k with
    | inl k =>
      obtain ⟨y',v',⟨e,f⟩,g⟩ := k
      obtain ⟨z,run,j⟩ := execution p (.both x y') (w,v') ⟨_,_,⟨rfl⟩,h,g⟩
      rw [f]
      exact ⟨_,.branchL (e ▸ r) run,j⟩
    | inr k =>
      obtain ⟨y',v',⟨e,f⟩,g⟩ := k
      obtain ⟨z,run,j⟩ := execution q (.both x y') (w,v') ⟨_,_,⟨rfl⟩,h,g⟩
      rw [f]
      exact ⟨_,.branchR (e ▸ r) run,j⟩
  | _,_, .keep p => by
    intro x v h
    exact ⟨_,.keep,_,_,_,⟨rfl⟩,fun y u k => execution p (.both x y) (v,u) ⟨_,_,⟨rfl⟩,h,k⟩⟩
  | _,_, .fill p q => by
    intro x v h
    obtain ⟨y,r,_,body,env,⟨e⟩,g⟩ := execution p x v h
    obtain ⟨z,s,j⟩ := execution q x v h
    obtain ⟨w,t,k⟩ := g z _ j
    exact ⟨_,.fill (e ▸ r) s t,k⟩
  | _,_, .base => by exact fun _ _ _ => ⟨_,.base,⟨rfl⟩⟩
  | _,_, .step p => by
    intro x v h
    obtain ⟨y,r,⟨e⟩⟩ := execution p x v h
    exact ⟨_,.step (e ▸ r),⟨rfl⟩⟩
  | _,_, .repeatOn n z f => by exact repeats n z f (execution n) (execution z) (execution f)

def content : {s : Kind} → Data s → Value s
  | _,.unit => ()
  | _,.num n => n
  | _,.both x y => (content x,content y)
  | _,.first x => Sum.inl (content x)
  | _,.second y => Sum.inr (content y)
  | _,.kept p x => fun a => eval p (content x,a)

def supplies : {s : Kind} → (x : Data s) → Matches s x (content x)
  | _,.unit => ⟨rfl,rfl⟩
  | _,.num _ => ⟨rfl⟩
  | _,.both x y => ⟨_,_,⟨rfl⟩,supplies x,supplies y⟩
  | _,.first x => .inl ⟨_,_,⟨rfl,rfl⟩,supplies x⟩
  | _,.second y => .inr ⟨_,_,⟨rfl,rfl⟩,supplies y⟩
  | _,.kept p x =>
    ⟨_,_,_,⟨rfl⟩,fun y v h =>
      execution p (.both x y) (content x,v) ⟨_,_,⟨rfl⟩,supplies x,h⟩⟩

def run (p : Code s t) (x : Data s) : (y : Data t) × Run p x y :=
  let out := execution p x (content x) (supplies x)
  ⟨out.1,out.2.1⟩

theorem correct {p : Code s t} {x : Data s} {y : Data t} (r : Run p x y) :
    eval p (content x) = content y := by
  induction r with
  | use | skip | left | right | keep | base => rfl
  | thenDo a b i j => exact (congrArg _ i).trans j
  | pair a b i j => exact congrArg₂ Prod.mk i j
  | first a i => exact congrArg Sum.inl i
  | second b i => exact congrArg Sum.inr i
  | @branchL _ _ _ _ r x a p y q _ _ i j =>
    change Sum.elim (fun v => eval p (content x,v)) (fun v => eval q (content x,v))
      (eval r (content x)) = _
    rw [i]
    exact j
  | @branchR _ _ _ _ r x b q y p _ _ i j =>
    change Sum.elim (fun v => eval p (content x,v)) (fun v => eval q (content x,v))
      (eval r (content x)) = _
    rw [i]
    exact j
  | @fill _ _ _ p x _ b w q a y _ _ _ i j k =>
    change eval p (content x) (eval q (content x)) = _
    rw [i,j]
    exact k
  | step _ i => exact congrArg next i
  | @start _ _ r x z y f _ _ i j =>
    change Attach.recOn (eval z (content x)) (fun n v => eval f (content x,(n,v)))
      (eval r (content x)) = _
    rw [i]
    exact j
  | @more _ _ r x n z f u y _ _ _ i j k =>
    let step := fun n v => eval f (content x,(n,v))
    let result := Attach.recOn (eval z (content x)) step
    have ih : result n = content u := by
      change result (eval (.atValue n) (content x)) = _ at j
      rw [Code.literal] at j
      exact j
    have eq : result (next n) = step n (result n) :=
      Attach.continue_at (P := fun _ => _) _ _ n
    exact (congrArg result i).trans (eq.trans ((congrArg (step n) ih).trans k))

theorem answer (p : Code s .num) (x : Data s) :
    content (run p x).1 = eval p (content x) := (correct (run p x).2).symm

end ReasonProblem.Script
