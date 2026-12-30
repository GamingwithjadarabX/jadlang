---
name: jadlang
description: Write, check, build and test JadLang (.jad) code. Use when a task mentions JadLang, .jad files, or asks for the fastest simple native language.
---
# JadLang
Read `SPEC.md` in the repo root first; it is the canonical 1.0 prototype spec.
`AGENTS.md`/`llms.txt` are the short form, `PROMPT.md` has paste-anywhere prompts.
Check with `python3 jad.py --check file.jad`, build with
`python3 jad.py file.jad app-name`, run `./app-name`, test with
`sh tests/run_tests.sh`.
Never invent syntax beyond SPEC.md. Integers, strings, integer arrays;
fn returns an integer; if/elif/else/for/repeat/while/match/print/assert/
push/len/arg/read/write only. Always verify by checking, building and running.
