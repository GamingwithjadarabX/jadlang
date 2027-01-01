# JadLang roadmap: rebuild Blood, simpler

Done:
- v0.1 fn/let/if/for/print, native via Blood
- v0.2 release/opt3/LTO, public GitHub
- v0.3 arrays/while/push/len/assert/arg/read, tests
- v0.4 safety checks plain errors, interpolation, elif, ranges
- v0.5 match/case, nested match
- v0.6 file write/read
- v1.0 prototype: canonical SPEC.md, AI compatibility pack (short/long
  paste-anywhere prompts, per-model notes), `--check` plain-words checker,
  print literals/expressions, print inside fn, AI test suite
  (8 solutions + 11 error cases), experimental jadc.py C backend subset

Next:
- string methods (split/join/upper/lower), maps, structs
- text/stdin input, HTTP, JSON
- incremental check cache, instant feedback for AI agents
- own optimizer: inline, unroll, modulo removal, constant folding
- web/WASM target, playground native run
- own full backend, installer, packages, stable spec

Goal: simpler than Python, safer like Rust, native speed like Blood,
understandable errors, reliable for AI models to write.
Honest: runtime tied with Blood today (~77ms 100M loop), wins are
syntax/safety/AI feedback. See SPEC.md for the verified 1.0 feature set.
