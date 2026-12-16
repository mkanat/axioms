import ReasonProblem.Approximation.Inverse

/-! Instructions producing exactly the two entries of a ratio.
No fraction operation is a primitive of the language. -/
namespace ReasonProblem.Measure
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Two := Kind.both .num .num
def describe (r : Ratio) : Value Two := (r.num,r.tail)
def ratio (x : Value Two) : Ratio := ⟨x.1,x.2⟩
abbrev Writes (s : Kind) (r : Value s → Ratio) := Gives s Two (fun x => describe (r x))
variable {s t : Kind} {a b : Value s → Ratio} {i j : Value s → Count}

def write (n : Makes s i) (d : Makes s j) : Writes s (fun x => ⟨i x,j x⟩) :=
  n.withOther d

def num (p : Writes s a) : Makes s (fun x => (a x).num) := (previous _ _).after p
def tail (p : Writes s a) : Makes s (fun x => (a x).tail) := (last _ _).after p
def den (p : Writes s a) : Makes s (fun x => (a x).den) := more (tail p)
def literal (s : Kind) (x : Ratio) : Writes s (fun _ => x) := write (value s x.num) (value s x.tail)
def whole (p : Makes s i) : Writes s (fun x => Ratio.whole (i x)) := write p (value s zero)
def eps (p : Makes s i) : Writes s (fun x => Ratio.eps (i x)) := write (more (value s zero)) p

def scale (p : Makes s i) (q : Makes s j) : Makes s (fun x => Ratio.scale (i x) (j x)) :=
  add p (multiply q (more p))

def half (p : Makes s i) : Makes s (fun x => Ratio.half (i x)) :=
  scale p (value s (next zero))
def third (p : Makes s i) : Makes s (fun x => Ratio.third (i x)) :=
  scale p (value s (next (next zero)))

def cross (p : Writes s a) (q : Writes s b) :
    Makes s (fun x => (a x).num *ₙ (b x).den) :=
  multiply (num p) (den q)

def denominator (p : Writes s a) (q : Writes s b) :
    Makes s (fun x => Ratio.productTail (a x).tail (b x).tail) :=
  scale (tail q) (tail p)

def plus (p : Writes s a) (q : Writes s b) : Writes s (fun x => a x +ᵣ b x) :=
  write (add (cross p q) (cross q p)) (denominator p q)

def times (p : Writes s a) (q : Writes s b) : Writes s (fun x => a x *ᵣ b x) :=
  write (multiply (num p) (num q)) (denominator p q)

def minus (p : Writes s a) (q : Writes s b) : Writes s (fun x => a x -ᵣ b x) :=
  write (reduce (cross p q) (cross q p)) (denominator p q)

def swap (p : Writes s a) : Writes s (fun x => Ratio.swap (a x)) :=
  write (den p) (previousNumber (num p))

def test (p : Writes s a) (q : Writes s b) : Asks s (fun x => Ratio.test (a x) (b x)) :=
  le (cross p q) (cross q p)

def select {u : Value s → Bool} (b₀ : Asks s u) (p : Writes s a) (q : Writes s b) :
    Writes s (fun x => if u x then a x else b x) :=
  (conditional b₀ p q).also (fun x => by dsimp only; cases u x <;> rfl)

def larger (p : Writes s a) (q : Writes s b) : Writes s (fun x => Ratio.max (a x) (b x)) :=
  select (test p q) q p
def smaller (p : Writes s a) (q : Writes s b) : Writes s (fun x => Ratio.min (a x) (b x)) :=
  select (test p q) p q

def between (p : Writes s a) (q : Writes s b) :
    Makes s (fun x => Ratio.between (a x) (b x)) := more (denominator q p)

structure Band where
  low : Ratio
  high : Ratio

abbrev Report := Kind.both Two Two
def showBand (a : Band) : Value Report := (describe a.low,describe a.high)
def band (x : Value Report) : Band := ⟨ratio x.1,ratio x.2⟩
abbrev Sends (s : Kind) (f : Value s → Band) := Gives s Report (fun x => showBand (f x))
variable {f : Value s → Band}
def both (p : Writes s a) (q : Writes s b) : Sends s (fun x => ⟨a x,b x⟩) := p.withOther q
def low (p : Sends s f) : Writes s (fun x => (f x).low) := (previous _ _).after p
def high (p : Sends s f) : Writes s (fun x => (f x).high) := (last _ _).after p

def choose {u : Value s → Bool} {g : Value s → Band} (b₀ : Asks s u)
    (p : Sends s f) (q : Sends s g) :
    Sends s (fun x => if u x then f x else g x) :=
  (conditional b₀ p q).also (fun x => by dsimp only; cases u x <;> rfl)

end ReasonProblem.Measure
