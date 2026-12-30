# JadLang

**Simple like Python. Native like Blood.**

JadLang is an experimental programming language built for humans and AI coding agents.
Write clean code with no types, no lifetime syntax, and no garbage collector in the final program.
JadLang compiles to [Blood](https://github.com/anomalyco/blood), and Blood compiles to a tiny native binary.

> Status: v1.0 prototype. Not production-ready yet. Try it, break it, tell us what to fix.
> Canonical spec: [SPEC.md](SPEC.md). AI prompts: [PROMPT.md](PROMPT.md).

## Example

```jad
fn square(n) {
return n * n
}
let sum = 0
for i in 100000000 {
sum = sum + square(i % 100)
}
print sum
```

## Benchmark

Same loop, same answer, measured Dec 30, 2026:

| Language | 10M loop | 100M loop |
|---|---:|---:|
| JadLang native | ~9 ms | ~77 ms |
| Python | ~1,100 ms | not run |

Speed today is inherited from Blood native code with `--release --opt 3 --lto full`.
Our roadmap is our own optimizer and incremental checker on top.

## Quick start

Install Blood first, then:

```sh
python3 jad.py --check examples/hello.jad
python3 jad.py examples/hello.jad hello-app
./hello-app
sh tests/run_tests.sh
```

`--check` needs no Blood and explains mistakes in plain words, for example
`JadLang error line 2: xs[5] is out of bounds, xs has 2 items`.

## What works today (verified by tests)

- `fn` with integer params/return, recursion, printing inside functions
- `let`, assignment, integers, strings with `{name}` interpolation
- `if` / `elif` / `else`, `match` / `case`
- `for i in N`, `for i in A..B`, `repeat N`, `while`, `break`, `continue`
- integer arrays: `let xs = [1, 2, 3]`, `push xs 4`, `len(xs)`, `xs[i]`, `xs[i] = 99`
- `arg(0)` command-line input, `read("file.txt")`, `write "file.txt" text`
- `assert`, `print` of literals/expressions/calls
- plain-words checker: `python3 jad.py --check file.jad`
- native binary output through Blood

Not yet: floats, bool values, classes/structs, imports/packages, maps,
string arrays/methods, HTTP, JSON, async, web target. See SPEC.md limits.

An experimental `jadc.py` backend (JadLang → C → native, no Blood) covers
only an integer subset. Use `jad.py` for the full language.

## Use it with any AI

Paste the short or long prompt in [PROMPT.md](PROMPT.md) into Venice.ai,
Arena.ai, Claude, Gemini, ChatGPT, Freebuff, Llama Coder, or Muse.
Both prompts are self-contained for AIs that cannot open links, and
PROMPT.md has per-model notes.
Agents: read [AGENTS.md](AGENTS.md) or [llms.txt](llms.txt), then [SPEC.md](SPEC.md).
Skill: [skills/jadlang/SKILL.md](skills/jadlang/SKILL.md).
AI test suite: [tests/AI-TESTS.md](tests/AI-TESTS.md).

## Safer, like Rust

JadLang checks before building and explains in plain words:
- division/modulo by literal zero is rejected
- provable array index out of bounds is rejected with the real size
- using a variable before `let` is rejected with the fix
- other-language habits (`def`, `import`, string `+`, floats, bool values)
  are rejected with the JadLang way to write it
- final program has no garbage collector; memory safety comes from Blood
  ownership checking, and run-time traps exit non-zero

## Roadmap

See [ROADMAP.md](ROADMAP.md). Next: text input, string methods, maps,
HTTP/JSON, incremental check cache, own optimizer, WebAssembly output.

## License

MIT. Created by Jad.
