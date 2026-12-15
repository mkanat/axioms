import ReasonComputer.Line

/-! Six fields, with one delimiter between fields and a different seal
between records. In a physical tape the newest symbol comes first. -/
namespace ReasonComputer
open ReasonComputation

def peel {α : Type} : List (Option α) → List α × List (Option α)
  | [] => ([],[])
  | none :: t => ([],t)
  | some a :: t => let r := peel t; (a :: r.1,r.2)

def field {α : Type} (xs : List α) (t : List (Option α)) := xs.map some ++ none :: t

@[simp] theorem split_field {α : Type} (xs : List α) (t : List (Option α)) :
    peel (field xs t) = (xs,t) := by
  induction xs with
  | nil => rfl
  | cons a xs ih => simp [field] at ih; simp [field,peel,ih]

def fields (x : Row) (t : List Data) : List Data :=
  field (x .first) <| field (x .second) <| field (x .third) <|
  field (x .fourth) <| field (x .fifth) <| field (x .sixth) t

def splitRow (p : List Data) : Row × List Data :=
  let (a,t) := peel p
  let (b,t) := peel t
  let (c,t) := peel t
  let (d,t) := peel t
  let (e,t) := peel t
  let (f,t) := peel t
  (fun | .first => a | .second => b | .third => c
       | .fourth => d | .fifth => e | .sixth => f, t)

@[simp] theorem decode (x : Row) (t : List Data) : splitRow (fields x t) = (x,t) := by
  simp only [splitRow,fields,split_field]
  congr 1
  funext i; cases i <;> rfl

def payload (x : Row) := fields x []

/-- Chronological order. Each page is two rows under one seal.
An empty entry ends the book, even when it has no pages. -/
def printBook : Book → Tape
  | [] => [none]
  | p :: ps => field (fields p.1 (payload p.2)) (printBook ps)

def parse : Tape → List Data → Book
  | [], _ => []
  | none :: w, a => if a.isEmpty then [] else
      let (u,t) := splitRow a.reverse
      (u,(splitRow t).1) :: parse w []
  | some s :: w, a => parse w (s :: a)

theorem parse_field (xs a : List Data) (t : Tape) :
    parse (field xs t) a = parse (none :: t) (xs.reverse ++ a) := by
  induction xs generalizing a with
  | nil => rfl
  | cons s xs ih =>
    change parse (field xs t) (s :: a) = _
    rw [ih]; simp

theorem book_correct (b : Book) (t : Tape) : parse (printBook b ++ t) [] = b := by
  induction b with
  | nil => rfl
  | cons p b ih =>
    have ne : fields p.1 (fields p.2 []) ≠ [] := by simp [fields,field]
    rw [printBook,show ∀ s : List Data, field s (printBook b) ++ t =
        field s (printBook b ++ t) from fun s => by simp [field],parse_field]
    simp [parse,ne,payload,ih]

def book (w : Tape) := parse w.reverse []
def draft (p : List Data) (w : Tape) : Tape := p.reverse.map some ++ w
def save (x : Row) (w : Tape) : Tape := none :: draft (payload x) w
def pending (w : Tape) := (peel w).1.reverse
def read (w : Tape) := (splitRow (peel (peel w).2).1.reverse).1

@[simp] theorem peel_draft (p : List Data) (u : Tape) :
    peel (draft p (none :: u)) = (p.reverse,u) := split_field _ _

theorem draft_snoc (p : List Data) (a : Data) (u : Tape) :
    draft (p ++ [a]) u = some a :: draft p u := by simp [draft]

def Printed (b : Book) (w : Tape) := ∃ t, w.reverse = printBook b ++ t

def Loaded (b : Book) (x : Row) (w : Tape) :=
  Printed b w ∧ ∃ t, w = save x (none :: t)

variable {b : Book} {w : Tape} {x : Row}

theorem keep (h : Printed b w) (v : Tape) : Printed b (v ++ w) := by
  obtain ⟨t,g⟩ := h
  exact ⟨t ++ v.reverse,by simp [g]⟩

theorem view (h : Loaded b x w) (p : List Data) :
    book (draft p w) = b ∧ read (draft p w) = x ∧ pending (draft p w) = p := by
  obtain ⟨t,g⟩ := keep h.1 (p.reverse.map (some : Data → Sign))
  refine ⟨by rw [book,draft,g,book_correct],?_⟩
  obtain ⟨_,u,rfl⟩ := h
  simp only [read,pending,save,peel_draft,List.reverse_reverse,payload,decode,and_self]

def startTape (b : Book) (x : Row) := save x (printBook b).reverse

theorem loaded_start (b : Book) (x : Row) : Loaded b x (startTape b x) := by
  have init : Printed b (printBook b).reverse := ⟨[],by simp⟩
  refine ⟨keep init (none :: (payload x).reverse.map some),?_⟩
  have ending (b : Book) : ∃ t, printBook b = t ++ [none] := by
    induction b with
    | nil => exact ⟨[],rfl⟩
    | cons p q ih =>
      obtain ⟨u,g⟩ := ih
      exact ⟨field (fields p.1 (payload p.2)) u,by simp [printBook,field,g]⟩
  obtain ⟨u,g⟩ := ending b
  exact ⟨u.reverse,by simp [startTape,g]⟩

/-- Pair off existing draft marks with candidate letters. The outer none
means no match. The inner none calls for the seal. -/
def tick (w : Tape) : Option Sign :=
  (next (book w) (read w)).map fun y => (rest (pending w) (payload y)).head?

def Tick (w z : Tape) := ∃ a, tick w = some a ∧ z = a :: w

end ReasonComputer
