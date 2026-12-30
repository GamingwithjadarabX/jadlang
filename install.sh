#!/bin/sh
set -e
curl -fsSL https://blood-lang.org/install.sh | sh
echo "JadLang ready: python3 jad.py examples/hello.jad hello-app && ./hello-app"
