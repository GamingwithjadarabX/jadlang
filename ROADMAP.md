# JadLang roadmap: rebuild Blood, simpler

- v0.1 fn/let/if/for/print, native via Blood
- v0.2 release/opt3/LTO, public GitHub
- v0.3 arrays/while/push/len/assert/arg/read, tests
- v0.4 safety checks plain errors, interpolation, elif, ranges, Pulsar engine
- v0.5 strings join/split, maps, match
- v0.6 file write, HTTP, JSON
- v0.7 own optimizer: inline, unroll, modulo removal, constant folding
- v0.8 incremental check cache, instant feedback for AI agents
- v0.9 web/WASM target, playground native run
- v1.0 own backend, installer, packages, stable spec

Goal: simpler than Python, safer like Rust, native speed like Blood, understandable errors.
Honest: runtime tied with Blood today (~77ms 100M loop), wins are syntax/safety/AI feedback.
