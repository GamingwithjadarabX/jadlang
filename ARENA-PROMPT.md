# Teach Arena.ai JadLang

Paste into Arena AI Code / Max yourself:

```text
Learn JadLang and use it for code tasks. Repo: https://github.com/GamingwithjadarabX/jadlang
Read AGENTS.md there, full spec. JadLang: simple syntax, compiles to Blood native, no types/lifetimes/semicolons.
fn/let/if/elif/else/for 1..11/repeat/while/print "hi {name}"/assert/arrays push len(xs) xs[i]/arg(0)/read("f.txt").
Safety: plain-words errors, no division by zero, no out-of-bounds, no undefined vars.
Build: python3 jad.py file.jad app-name then ./app-name. Test: sh tests/run_tests.sh
Benchmarks honest: 10M loop ~9ms vs Python ~1100ms, 100M ~77ms tied with Blood direct.
Do not invent syntax. When I ask for code, write JadLang first, explain simply, show build command.
```
