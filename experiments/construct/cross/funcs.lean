import Wcag.Built
/-! The small string tests of Built.lean, run over every short string of a
small alphabet and over every Unicode character, so that funcs_check.py can
compare them with check.py's regular expressions and its blank test. -/
open Wcag.Built
namespace CrossFuncs
def cat {α : Type} : List (List α) → List α
  | [] => []
  | x :: xs => x ++ cat xs
/-- Every string of exactly `n` characters, first character varying slowest. -/
def exact (alpha : List Char) : Nat → List (List Char)
  | 0 => [[]]
  | n + 1 => cat (alpha.map fun c => (exact alpha n).map fun s => c :: s)
def upTo (alpha : List Char) (n : Nat) : List (List Char) := cat ((List.range (n + 1)).map (exact alpha))
def bits (f : String → Bool) (l : List (List Char)) : String :=
  String.mk (l.map fun cs => if f (String.mk cs) then '1' else '0')
def small : List Char := ['a', 'x', '1', '-', '_', '.', '/', 'A', '\n', 'é', ' ']
def langA : List Char := ['a', '1', '-']
def langB : List Char := ['a', 'Z', '9', '-', '_', '\n', 'é']
#eval IO.println s!"ANCHOR {bits anchorOk (upTo small 4)}"
#eval IO.println s!"FIELD {bits fieldNameOk (upTo small 4)}"
#eval IO.println s!"PATH {bits pathOk (upTo small 4)}"
#eval IO.println s!"LANGA {bits langOk (upTo langA 10)}"
#eval IO.println s!"LANGB {bits langOk (upTo langB 5)}"
#eval IO.println s!"INVISIBLE {(List.range 0x110000).filter fun n => (n < 0xD800 || n > 0xDFFF) && !visible (Char.ofNat n)}"
#eval IO.println s!"LOWER {(List.range 0x110000).filter fun n => (n < 0xD800 || n > 0xDFFF) && (Char.ofNat n).isLower}"
#eval IO.println s!"ALNUM {(List.range 0x110000).filter fun n => (n < 0xD800 || n > 0xDFFF) && (Char.ofNat n).isAlphanum}"
end CrossFuncs
