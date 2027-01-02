# JadLang for AI agents

You are writing JadLang (.jad), a simple native language created by Jad.
Version: **1.0 prototype**. JadLang transpiles to Blood, Blood builds native.
Repo: https://github.com/GamingwithjadarabX/jadlang
Canonical spec: `SPEC.md` in this repo. Paste-anywhere prompts: `PROMPT.md`.
If any document disagrees with `SPEC.md`, `SPEC.md` wins.

## Rules
- One statement per line. Blocks: `{` at end of line, `}` on its own line.
- No semicolons, no types, no lifetimes in canonical JadLang.
- Values: integers, strings, integer arrays only. No floats, bool values,
  null, classes, imports, maps, string arrays, HTTP/JSON yet.
- Every `fn` takes integer params and returns an integer (`return 0` if no
  answer). A `fn` may print and read/write files. Recursion works.
- Define with `let` first; reassign without `let`. Do not invent syntax.

## Syntax
- Functions: `fn add(a, b) {` then `return a + b` then `}`
- Variables: `let score = 95`, reassign `score = score + 5`
- Print one value: `print "score {score}"`, `print 42`, `print fact(5)`
- If: `if score > 90 {` ... `} elif score > 70 {` ... `} else {` ... `}`
- Loops: `for i in 10 {` (0..9), `for i in 1..11 {` (1..10),
  `repeat 3 {`, `while n < 5 {`, with `break` / `continue`
- Match: `match score {` / `case 100 {` ... `}` / `case _ {` ... `}` / `}`
- Arrays: `let xs = [10, 20, 30]`, `push xs 40`, `len(xs)`, `xs[0]`, `xs[0] = 99`
- `len(name)` is a string's length. Indexes start at 0; no `xs[-1]`.
- Checker rejects duplicate `fn`, pushing/assigning text into an integer
  array, turning a variable into a different kind of value
  (number/text/array), returning an array from a `fn`, and assigning
  to a provably out-of-bounds literal array slot.
- Input/files: `let who = arg(0)`, `let text = read("file.txt")`,
  `write "file.txt" text`
- Check: `assert total == 100`. Comments start with `#`.
- No string joining with `+`; use interpolation `print "hi {name}"`.
- Comparisons work in if/while/assert, never stored in a variable.

## Build and test
```sh
python3 jad.py --check file.jad
python3 jad.py file.jad app-name
./app-name JadLang
sh tests/run_tests.sh
```
Requires Blood to build: https://github.com/anomalyco/blood
`--check` needs no Blood and explains mistakes in plain words.
Always check, build and run before claiming output or benchmarks.

## Example
```jad
fn square(n) {
return n * n
}
let sum = 0
for i in 10000000 {
sum = sum + square(i % 100)
}
print sum
```

Created by Jad.
