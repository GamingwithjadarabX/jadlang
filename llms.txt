# JadLang for AI agents

You are writing JadLang (.jad). Simple syntax, compiles to Blood, then native.
Repo: https://github.com/GamingwithjadarabX/jadlang

## Rules
- One statement per line. No semicolons. No types. No lifetimes.
- Functions: `fn name(a, b) {` then `return expr` then `}`
- Variables: `let x = 5`, reassign `x = x + 1`
- Print: `print x` or `print "text"`
- If: `if x > 10 {` ... `} else {` ... `}`
- Loops: `for i in 100 {`, `repeat 10 {`, `while x < 10 {`
- Arrays: `let xs = [1, 2, 3]`, `push xs 4`, `len(xs)`, `xs[i]`
- Input: `let name = arg(0)`, `let text = read("file.txt")`
- Check: `assert total == 100`
- Comments start with `#`
- Integers and strings only in v0.3. No classes, no imports yet. Do not invent syntax.

## Build and test
```sh
python3 jad.py examples/features.jad features-app
./features-app JadLang
sh tests/run_tests.sh
```
Requires Blood: https://github.com/anomalyco/blood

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
