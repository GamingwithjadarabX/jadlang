# JadLang AI test suite

Use this to test whether an AI model (Venice.ai, Arena.ai, Claude, Gemini,
ChatGPT, Freebuff, Llama Coder, Muse) can actually write JadLang.
Paste the short or long prompt from `../PROMPT.md`, then give one task at
a time. A pass means the model's program checks, builds, runs, and prints
exactly the expected output. Reference solutions live in `ai/solutions/`,
expected output in `ai/expected/`, and `run_ai_tests.sh` verifies all of
them against the real compiler.

Run everything:

```sh
sh tests/run_ai_tests.sh
sh tests/run_tests.sh
```

## Tasks

| # | Prompt task | Solution | Expected output |
|---|---|---|---|
| 1 | Print hello from JadLang, a score of 95 with interpolation, and the number 42 | `ai/solutions/01-hello.jad` | `ai/expected/01-hello.txt` |
| 2 | Write a recursive factorial fn and a greet fn that prints; print fact(5) | `ai/solutions/02-functions.jad` | `ai/expected/02-functions.txt` |
| 3 | Sum an array with push/len/while, assert the total is 100 | `ai/solutions/03-arrays.jad` | `ai/expected/03-arrays.txt` |
| 4 | Sum 1..5 with a range loop, repeat a line 3 times, while loop with continue/break | `ai/solutions/04-loops.jad` | `ai/expected/04-loops.txt` |
| 5 | Grade a score of 95 with if/elif/else and again with match/case | `ai/solutions/05-elif-match.jad` | `ai/expected/05-elif-match.txt` |
| 6 | Print arg(0), write a file, read it back, read a missing file | `ai/solutions/06-files-args.jad` | `ai/expected/06-files-args.txt` |
| 7 | Integer division/remainder of 17 by 5, print (2+3)*4, assert | `ai/solutions/07-math-assert.jad` | `ai/expected/07-math-assert.txt` |
| 8 | FizzBuzz for 1..15 | `ai/solutions/08-fizzbuzz.jad` | `ai/expected/08-fizzbuzz.txt` |

Task 6 is run with the argument `JadLang` and writes
`jadlang-ai-test.txt` in the run directory.

## Error cases

Each file in `ai/errors/` must fail `python3 jad.py --check` with a
plain-words `JadLang error line ...` message:

- `div-zero.jad` — division by literal zero
- `out-of-bounds.jad` — literal index past the array size
- `undefined.jad` — variable used before `let`
- `python-def.jad` — Python `def` instead of `fn`
- `import.jad` — imports do not exist yet
- `float.jad` — floats do not exist yet
- `string-concat.jad` — `"a" + "b"` instead of interpolation
- `bool.jad` — `true` instead of a 1/0 flag
- `missing-brace.jad` — unclosed block
- `class.jad` — classes do not exist yet
- `wrong-args.jad` — calling a `fn` with the wrong number of arguments
- `duplicate-fn.jad` — defining the same `fn` twice
- `push-string.jad` — pushing text into an integer array
- `negative-index.jad` — `xs[-1]` instead of starting at `xs[0]`
- `type-flip.jad` — turning a number variable into text
- `array-type-flip.jad` — turning a number variable into an array
- `return-array.jad` — returning an array from a `fn` (fn returns an integer)
- `assign-out-of-bounds.jad` — assigning to a literal slot past the array size

## Scoring an AI

- 8/8 solutions exact output: the model can use JadLang reliably.
- Any invented syntax, Python habits, or claimed-but-unrun output: paste
  the long prompt from `../PROMPT.md` and retest.
- Always verify pasted-back code by compiling it for real; never trust
  an AI's claimed output or benchmarks without running them.
