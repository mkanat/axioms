import ReasonProblem.Higher.Loop
import ReasonProblem.Continuum.Request
import ReasonProblem.Higher.Unpair

/-! One trial for a rational approximation. Scan successive numerals
as candidates for both a rational request and a prefix length. -/
namespace ReasonProblem.Higher.Loop
open Current Selection Continuum
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def unpack (u : Count) : Request :=
  ⟨(parts u).1,(parts (parts u).2).1,(parts (parts u).2).2⟩

theorem unpacked (q : Request) : unpack q.address = q := by
  unfold Request.address unpack
  rw [parts_key,parts_key]

def proposal (z : Count) := unpack (parts z).1
def depth (z : Count) := (parts z).2
def index (n : Count) (q : Request) := key n q.address

def tryAt (read : Count → Bool) (n z : Count) :=
  consult read (index n (proposal z)) (Attach.iterate initial (advance read) (depth z))

theorem tries (q : Request) (k : Count) :
    proposal (key q.address k) = q ∧ depth (key q.address k) = k := by
  unfold proposal depth
  rw [parts_key,unpacked]
  exact ⟨rfl,rfl⟩

end ReasonProblem.Higher.Loop
