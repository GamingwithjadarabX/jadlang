#!/bin/sh
set -eu
python3 jad.py examples/hello.jad /tmp/jad-hello >/dev/null
/tmp/jad-hello | grep -q "big number"
python3 jad.py examples/features.jad /tmp/jad-features >/dev/null
/tmp/jad-features JadLang | grep -q "JadLang 1.0 works"
python3 jad.py examples/bench.jad /tmp/jad-bench >/dev/null
/tmp/jad-bench | grep -q "32835000000"
echo "all JadLang tests passed"
sh tests/run_ai_tests.sh
