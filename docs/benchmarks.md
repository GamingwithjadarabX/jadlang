# Benchmarks (measured, Dec 30 2026)

Loop summing square(i % 100), same output verified:

| Test | JadLang native | Python | Speedup |
|---|---:|---:|---:|
| 10M loop | ~9 ms | ~1,100 ms | ~120x |
| 100M loop | ~77 ms | not run | - |

Honest notes: JadLang compiles through Blood native code with release/opt3/LTO.
It does not claim 200x over Blood, Blood is already native. JadLang wins on syntax simplicity and AI-agent feedback.
