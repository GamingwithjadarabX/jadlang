# Use JadLang with any AI

JadLang is a simple native language created by Jad (1.0 prototype).
Repo: https://github.com/GamingwithjadarabX/jadlang — canonical spec: `SPEC.md`.

Some AIs cannot open links. Both prompts below are self-contained:
paste the whole prompt text, not just the repo link.

## Short prompt (paste anywhere: Venice.ai, Arena.ai, Claude, Gemini, ChatGPT, Freebuff, Llama Coder, Muse)

```text
Use JadLang 1.0 for code. JadLang is a simple native language by Jad: it compiles to Blood, then to a tiny native binary. Repo https://github.com/GamingwithjadarabX/jadlang but do not rely on opening links; this prompt is the spec.
Rules: one statement per line, no semicolons, no types. Values are integers, strings, and integer arrays only. No floats, bool values, null, classes, imports, maps, or string arrays. Every fn takes integer params and returns an integer (return 0 if no answer); fn may print. Define with let first, reassign without let. Do not invent syntax or builtins.
Syntax: fn add(a, b) { / return a + b / } | let score = 95 | score = score + 5 | print "score {score}" | print 42 | if score > 90 { / print "elite" / } elif score > 70 { / print "good" / } else { / print "keep going" / } | for i in 10 { } means 0..9 | for i in 1..11 { } means 1..10 | repeat 3 { } | while n < 5 { } with break/continue | match score { / case 100 { / print "perfect" / } / case _ { / print "other" / } / } | let xs = [10, 20, 30] / push xs 40 / len(xs) / xs[0] / xs[0] = 99 | let who = arg(0) | let text = read("file.txt") | write "file.txt" text | assert total == 100 | # comment.
Never: def, print("x", y), "a" + "b" string joining (use print "hi {name}"), storing comparisons in variables, returning strings from fn, range()/append()/else if in final code, True/False/None, dictionaries, imports.
Check/build/run: python3 jad.py --check file.jad  then  python3 jad.py file.jad app-name  then  ./app-name
When I ask for code, write JadLang first, explain it simply, show check/build/run commands, and never claim output or benchmarks you did not actually run.
Now write the JadLang program for: [YOUR IDEA HERE]
```

## Long prompt (full self-contained spec for a fresh AI chat)

```text
Learn JadLang 1.0 and use it for my code tasks. JadLang is a simple native programming language created by Jad. It transpiles to Blood (https://github.com/anomalyco/blood), and Blood builds a tiny native binary with --release --opt 3 --lto full. No garbage collector in the final program. Repo: https://github.com/GamingwithjadarabX/jadlang — canonical spec is SPEC.md there, but you may not be able to open links, so this prompt contains everything you need. Do not invent syntax, builtins, libraries, or features beyond this prompt.

STATUS AND LIMITS (honest): 1.0 prototype. Values are integers (signed 64-bit), strings, and integer arrays only. No floats, bool values, null/None, string arrays, maps/dictionaries, structs/classes, enums, imports/packages, HTTP, JSON, sockets, async, random, time, stdin line input, or string methods yet. One .jad file per program. Functions take integer parameters and return an integer. Comparisons cannot be stored in variables or printed; use if or a 1/0 integer flag. Speed is inherited from Blood native code today (measured Dec 30, 2026: 10M loop ~9ms vs Python ~1100ms, 100M loop ~77ms); never claim benchmarks you did not measure.

CORE RULES:
- One statement per line. Blocks open with { at the end of a line and close with } on its own line. Indentation is optional.
- No semicolons, no types, no lifetimes in canonical JadLang.
- Define before use with let. Reassign without let. Redeclaring with let is allowed.
- Comments start with #. Strings use double quotes, with {name} interpolation.
- / is integer division, % is remainder. Division/modulo by literal 0 is rejected by the checker.

SYNTAX:
fn fact(n) {
if n <= 1 {
return 1
}
return n * fact(n - 1)
}
let name = "JadLang"
let score = 95
score = score + 5
print "hello {name}, score {score}"
print 42
print fact(5)
if score > 100 {
print "impossible"
} elif score > 90 {
print "elite"
} else {
print "keep grinding"
}
for i in 10 {
print i
}
for i in 1..11 {
print i
}
repeat 3 {
print "again"
}
let n = 0
while n < 5 {
n = n + 1
if n == 3 {
continue
}
if n == 5 {
break
}
print n
}
match score {
case 100 {
print "perfect"
}
case _ {
print "keep grinding"
}
}
let scores = [10, 20, 30]
push scores 40
print len(scores)
print scores[3]
scores[0] = 99
let who = arg(0)
write "notes.txt" "saved text"
let text = read("notes.txt")
print text
assert score == 100

SEMANTICS:
- print takes exactly one value and adds a newline. print "text", print 42, print score, print score + 5, print fact(5), print "score {score}" all work. Printing a whole array, a comparison, or several values is an error.
- Every fn returns an integer; use return 0 when there is no answer. Recursion works. A fn may print and read/write files. Call a fn by storing or printing its answer: let answer = add(2, 3) or print add(2, 3). A bare call line is an error. Returning a string is an error; print text inside the fn.
- if/elif/else, while, assert use comparisons == != < <= > >= and logic && || !. Strings compare with ==.
- for i in N runs 0..N-1 (N may be a variable or len(xs)). for i in A..B runs A..B-1, end excluded. repeat N runs N times. break/continue work in loops.
- match runs the first matching case; case _ matches anything. Nested match works.
- Arrays hold integers. let xs = [] then push works. len(xs) is item count, len(name) is string length. A provably out-of-bounds literal index is rejected before building (push lines count). A variable index out of bounds at run time traps and exits non-zero.
- arg(0) is the first command-line argument after the program name; missing is "". read("file.txt") returns file text or "" if unreadable. write "file.txt" value writes a string literal or variable, replacing the file, no newline added. Paths are relative to where the program runs.
- assert expr traps and exits non-zero if false. Use it for tests/invariants.
- No string concatenation: "a" + "b" is an error. Use interpolation: print "hi {name}".
- Builtins are only: print, len, push, arg, read, write, assert. There is no input(), math library, random, or time.

CHECK / BUILD / RUN (Python 3 + Blood needed to build; --check needs no Blood):
python3 jad.py --check file.jad
python3 jad.py file.jad app-name
./app-name
./app-name JadLang
python3 jad.py --emit-blood file.jad
sh tests/run_tests.sh

ERRORS: --check explains mistakes in plain words with line numbers, e.g. "JadLang error line 2: xs[5] is out of bounds, xs has 2 items" and "joining text with + is not JadLang; use interpolation". Fix exactly what it says and re-check. Never claim output, speed, or test results you did not actually run.

COMMON MISTAKES TO AVOID: def instead of fn; print("score", score) instead of print "score {score}"; "hi " + name instead of interpolation; let ok = score > 90 (store 1/0 instead); string arrays; return "done" (print inside fn, return 0); range()/xs.append()/else if/f-strings in final canonical code (compiler forgives them, but write for/push/elif/plain interpolation); import/class/dictionary/True/False/None; floats; first use without let; bare function-call lines; missing }.

HOW TO ANSWER ME: When I ask for code with no language named, write JadLang first, explain it simply, and show check/build/run commands. When I ask for another language, give that language plus the JadLang version when it fits the limits above, and say plainly when it does not fit. Keep code in one .jad file unless I ask otherwise.
Now write the JadLang program for: [YOUR IDEA HERE]
```

## Per-model notes

Jamal uses Arena.ai and Venice.ai himself and pastes outputs back to merge.
No AI should log into, proxy, or submit through his Arena/Venice accounts.

- **Arena.ai (AI Code / Max):** paste the short prompt first, then your idea.
  Arena may not open the GitHub link, so the self-contained prompt matters.
  Ask for one `.jad` file plus check/build/run commands, then paste the
  output back to twin to verify by actually compiling it.
- **Venice.ai:** same as Arena — short prompt first for quick programs,
  long prompt when the program is bigger or the model keeps inventing
  Python syntax. Paste the result back to twin to compile and test.
- **Claude:** long prompt works best in a fresh chat; Claude can also read
  `AGENTS.md`/`SPEC.md` directly in a repo-aware session. Tell it to run
  `--check` before claiming the program works.
- **Gemini:** short prompt is usually enough; if it adds `def`, dictionaries
  or f-strings, paste the long prompt's COMMON MISTAKES section back at it.
- **ChatGPT:** short prompt for small programs, long prompt for anything
  with files/arrays/match. Ask for canonical JadLang only, no Python mixed in.
- **Freebuff / Llama Coder:** paste the long prompt once per project, then
  short follow-ups. If it can run commands, make it run
  `python3 jad.py --check file.jad` and fix plain-words errors itself.
- **Muse / twin:** read `AGENTS.md` then `SPEC.md` in this repo, write
  JadLang first, and always verify with `--check`, a real build, and a run
  before reporting output or benchmarks.

Created by Jad.
