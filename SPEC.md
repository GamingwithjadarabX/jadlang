# JadLang 1.0 spec
One statement per line. No semicolons, types, lifetimes.
fn/let/if/elif/else/for/repeat/while/match/print/assert/write
Arrays [1,2,3], push xs 4, len(xs), xs[i]
Input arg(0), read("file"), write "file" "text"
Interpolation print "hi {name}"
Safety: plain errors, no div0, no out-of-bounds, no undefined vars.
Build: python3 jad.py file.jad app-name
