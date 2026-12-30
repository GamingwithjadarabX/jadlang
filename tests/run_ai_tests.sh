#!/bin/sh
# JadLang AI test suite: every solution an AI is asked to write must
# check, build, run, and match its expected output exactly.
# Every error case must fail --check with a plain-words message.
set -eu
cd "$(dirname "$0")/.."
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
pass=0
for solution in tests/ai/solutions/*.jad; do
  name="$(basename "$solution" .jad)"
  python3 jad.py --check "$solution" >/dev/null
  python3 jad.py "$solution" "$TMP/$name" >/dev/null
  (cd "$TMP" && "./$name" JadLang > "$name.out")
  if ! diff -u "tests/ai/expected/$name.txt" "$TMP/$name.out"; then
    echo "FAIL $name: output does not match tests/ai/expected/$name.txt"
    exit 1
  fi
  pass=$((pass + 1))
  echo "ok $name"
done
errors=0
for bad in tests/ai/errors/*.jad; do
  name="$(basename "$bad" .jad)"
  if python3 jad.py --check "$bad" >"$TMP/$name.log" 2>&1; then
    echo "FAIL $name: --check should have rejected this file"
    exit 1
  fi
  if ! grep -q "JadLang error line" "$TMP/$name.log"; then
    echo "FAIL $name: error message is not plain-words JadLang style:"
    cat "$TMP/$name.log"
    exit 1
  fi
  errors=$((errors + 1))
  echo "ok error-case $name"
done
echo "JadLang AI tests passed: $pass solutions, $errors error cases"
