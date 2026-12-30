# JadLang

**Simple like Python. Native like Blood.**

JadLang is an experimental programming language built for humans and AI coding agents.
Write clean code with no types, no lifetime syntax, and no garbage collector in the final program.
JadLang compiles to [Blood](https://github.com/anomalyco/blood), and Blood compiles to a tiny native binary.

> Status: v0.2 prototype. Not production-ready yet. Try it, break it, tell us what to fix.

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
python3 jad.py examples/bench.jad bench-app
./bench-app
```

## What works today

- `fn`, `let`, assignment
- `if` / `else`
- `for i in N`, `repeat N`
- `print`, integers, strings
- native binary output through Blood

## Roadmap

- Arrays and text input
- Files and HTTP
- Plain-words error messages for AI agents
- Incremental check cache
- Own optimizer, then direct native backend
- WebAssembly output

## License

MIT. Created by Jad.
