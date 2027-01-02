#!/usr/bin/env python3
"""JadLang 1.0 prototype - simple syntax, compiles to Blood, Blood compiles to native.

AI-friendly entry points:
  python3 jad.py --check file.jad       plain-words check, no build
  python3 jad.py --emit-blood file.jad  show generated Blood
  python3 jad.py file.jad app-name      build native app
"""
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).parent
VERSION = "1.0"
KEYWORDS = {
    "fn", "let", "if", "elif", "else", "for", "in", "repeat", "while",
    "match", "case", "print", "assert", "push", "write", "return",
    "break", "continue", "len", "arg", "read",
}
UNSUPPORTED = {
    "def": "use fn name(a, b) { ... } instead of def",
    "class": "classes/structs are not in JadLang 1.0 yet; use variables, arrays and fn",
    "import": "imports are not in JadLang 1.0 yet; write one .jad file",
    "from": "imports are not in JadLang 1.0 yet; write one .jad file",
    "struct": "structs are not in JadLang 1.0 yet; use variables and arrays",
    "interface": "interfaces are not in JadLang 1.0 yet",
    "async": "async is not in JadLang 1.0 yet",
    "await": "await is not in JadLang 1.0 yet",
    "try": "try/catch is not in JadLang 1.0 yet; check values with if/assert",
    "catch": "try/catch is not in JadLang 1.0 yet; check values with if/assert",
    "lambda": "lambda is not in JadLang 1.0 yet; use a named fn",
    "function": "use fn name(a, b) { ... } instead of function",
    "func": "use fn name(a, b) { ... } instead of func",
    "public": "public is not JadLang; just write fn name(a, b) { ... }",
    "private": "private is not JadLang; just write fn name(a, b) { ... }",
    "static": "static is not JadLang; just write fn name(a, b) { ... }",
    "void": "void is not JadLang; every fn returns an integer, use return 0",
    "int": "types are not written in JadLang; use let x = 5",
    "str": "types are not written in JadLang; use let name = \"Jad\"",
    "string": "types are not written in JadLang; use let name = \"Jad\"",
    "bool": "bool variables are not in JadLang 1.0; use an integer 1/0 flag and if",
    "float": "floats are not in JadLang 1.0; use integers",
    "double": "floats are not in JadLang 1.0; use integers",
    "null": "null is not in JadLang 1.0; use 0 or \"\" for empty",
    "None": "None is not in JadLang 1.0; use 0 or \"\" for empty",
    "nil": "nil is not in JadLang 1.0; use 0 or \"\" for empty",
    "true": "true/false values are not in JadLang 1.0; use 1/0 and if x == 1",
    "false": "true/false values are not in JadLang 1.0; use 1/0 and if x == 1",
    "True": "True/False values are not in JadLang 1.0; use 1/0 and if x == 1",
    "False": "True/False values are not in JadLang 1.0; use 1/0 and if x == 1",
}


def fail(line_no, message):
    raise SystemExit(f"JadLang error line {line_no}: {message}")


def strip_strings(text):
    """Replace string contents with spaces, keeping positions roughly stable."""
    return re.sub(r'"(?:\\.|[^"\\])*"', lambda m: '""' + " " * max(0, len(m.group(0)) - 2), text)


def strip_comment(line):
    in_string = False
    escaped = False
    for i, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_string:
            escaped = True
            continue
        if ch == '"':
            in_string = not in_string
        elif ch == "#" and not in_string:
            return line[:i].rstrip()
    return line


def split_top_level(text, separator=","):
    parts, depth, in_string, escaped, start = [], 0, False, False, 0
    for i, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_string:
            escaped = True
            continue
        if ch == '"':
            in_string = not in_string
        elif not in_string:
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                depth -= 1
            elif ch == separator and depth == 0:
                parts.append(text[start:i].strip())
                start = i + 1
    parts.append(text[start:].strip())
    return parts


def normalize_line(raw):
    """Accept a few common AI spellings; canonical JadLang is in SPEC.md.

    One input line stays one output line so error line numbers stay true.
    """
    line = raw.strip()
    if not line or line.startswith("#"):
        return line
    # Whole-line and trailing // comments (outside strings).
    no_strings = strip_strings(line)
    if "//" in no_strings:
        line = line[: no_strings.index("//")].rstrip()
        if not line:
            return ""
    # Trailing semicolon outside a string.
    if line.endswith(";") and strip_strings(line).rstrip().endswith(";"):
        line = line[:-1].rstrip()
    line = re.sub(r"^\}\s*else\s+if\s+(.+)\s*\{$", r"} elif \1 {", line)
    line = re.sub(r"^let\s+mut\s+", "let ", line)
    line = re.sub(r"^(?:var|const)\s+(?=\w+\s*=)", "let ", line)
    # xs.append(expr) / xs.push(expr) -> push xs expr
    m = re.match(r"^(\w+)\.(?:append|push)\((.*)\)$", line)
    if m:
        line = f"push {m.group(1)} {m.group(2).strip()}"
    # for i in range(N) / range(A, B)
    m = re.match(r"^for\s+(\w+)\s+in\s+range\((.*)\)\s*\{$", line)
    if m:
        args = split_top_level(m.group(2))
        if len(args) == 1:
            line = f"for {m.group(1)} in {args[0]} {{"
        elif len(args) == 2:
            line = f"for {m.group(1)} in {args[0]}..{args[1]} {{"
    # write("file", text) -> write "file" text
    m = re.match(r"^write\((.*)\)$", line)
    if m:
        args = split_top_level(m.group(1))
        if len(args) == 2:
            line = f"write {args[0]} {args[1]}"
    # print(expr) / print f"..." -> print expr / print "..."
    m = re.match(r"^print\s*\(\s*(.*)\s*\)$", line)
    if m and len(split_top_level(m.group(1))) == 1:
        line = f"print {m.group(1).strip()}"
    line = re.sub(r'^print\s+f"', 'print "', line)
    return line


def normalized_lines(src):
    return [normalize_line(raw) for raw in src.splitlines()]


def function_info(lines):
    """Return {name: {params, needs, fails}} by scanning fn bodies."""
    info = {}
    current = None
    depth = 0
    for line in lines:
        clean = strip_comment(line).strip()
        m = re.match(r"fn\s+(\w+)\s*\(([^)]*)\)\s*\{$", clean)
        if m and current is None:
            current = m.group(1)
            depth = 1
            info[current] = {
                "params": [p.strip() for p in m.group(2).split(",") if p.strip()],
                "needs": set(),
                "fails": False,
            }
            continue
        if current is not None:
            body = strip_strings(clean)
            if re.match(r"print\b", clean) or re.match(r"write\b", clean):
                info[current]["needs"].add("std.sys.Stdio" if clean.startswith("print") else "std.sys.Fs")
                info[current]["fails"] = True
            if re.search(r"\bread\s*\(", body):
                info[current]["needs"].add("std.sys.Fs")
            if re.search(r"\barg\s*\(", body):
                info[current]["needs"].add("std.sys.Env")
            depth += body.count("{") - body.count("}")
            # match/case braces balance the same way in canonical style.
            if depth <= 0:
                current = None
                depth = 0
    return info


def check(src):
    lines = normalized_lines(src)
    functions = function_info(lines)
    defined = set(functions)
    types = {}      # name -> int | string | array
    arrays = {}     # name -> known length or None
    stack = []      # (kind, line_no)
    in_fn = None
    seen_fns = set()

    def is_string_expr(expr):
        expr = expr.strip()
        return expr.startswith('"') or bool(re.match(r"(arg|read)\s*\(", expr)) or types.get(expr) == "string"

    def check_calls(text, line_no):
        """Reject wrong argument counts before Blood sees the program."""
        for m in re.finditer(r"\b([A-Za-z_]\w*)\s*\(", text):
            name = m.group(1)
            if name in functions:
                params = functions[name].get("params", [])
                expected = len(params)
                example = f"{name}({', '.join(params)})"
            elif name in ("len", "arg", "read"):
                expected = 1
                example = {"len": "len(xs)", "arg": "arg(0)", "read": 'read("file.txt")'}[name]
            else:
                continue
            end = _matching_paren(text, m.end() - 1)
            if end == -1:
                fail(line_no, f"missing closing ) in {example}")
            inner = text[m.end():end]
            args = split_top_level(inner) if inner.strip() else []
            if len(args) != expected:
                word = "argument" if expected == 1 else "arguments"
                fail(line_no, f"{name} takes {expected} {word} but got {len(args)}; call it like {example}")
            if name == "arg" and not re.fullmatch(r"\d+", args[0].strip()):
                fail(line_no, "arg takes a whole number like arg(0) for the first input")
            if name == "read" and not args[0].strip().startswith('"'):
                fail(line_no, 'read takes a file name in quotes, like read("file.txt")')
            if name == "len":
                target = args[0].strip()
                if not re.fullmatch(r"[A-Za-z_]\w*", target):
                    fail(line_no, "len only works on an array or text name, like len(xs) or len(name)")
                if target in types and types[target] not in ("array", "string"):
                    fail(line_no, f"len only works on an array or text, and {target} is a number; use len(xs) or len(name)")

    def check_expr(expr, line_no, allow_string=False):
        clean = strip_strings(expr)
        check_calls(clean, line_no)
        # Interpolation variables inside strings must exist.
        for name in re.findall(r"\{([^{}]+)\}", expr):
            check_calls(strip_strings(name), line_no)
            for ident in re.findall(r"[A-Za-z_]\w*", strip_strings(name)):
                if ident not in defined and ident not in KEYWORDS:
                    fail(line_no, f"'{ident}' is not defined yet. Use let {ident} = ... first")
        if re.search(r"(?<![\w.])\d+\.\d+(?![\w.])", clean) and ".." not in clean:
            fail(line_no, "floats are not in JadLang 1.0; use integers, for example let x = 15 then divide by 10 when printing parts")
        if re.search(r"[/%]\s*\(?\s*0\s*\)?(?![\d.])", clean):
            fail(line_no, "division or modulo by zero is not allowed")
        for name in re.findall(r"(\w+)\s*\[", clean):
            if name in types and types[name] != "array":
                fail(line_no, f"{name} is not an array, so {name}[0] does not work; make it with let {name} = [10, 20, 30] first")
        for name, idx in re.findall(r"(\w+)\s*\[\s*(-\d+)\s*\]", clean):
            fail(line_no, f"{name}[{idx}] does not work; indexes start at 0, so the first item is {name}[0]")
        for name, idx in re.findall(r"(\w+)\s*\[\s*(\d+)\s*\]", clean):
            if name in arrays and arrays[name] is not None and int(idx) >= arrays[name]:
                fail(line_no, f"{name}[{idx}] is out of bounds, {name} has {arrays[name]} items")
        # String concatenation with + is the most common AI mistake.
        if "+" in clean:
            stringy = '"' in expr or any(
                types.get(name) == "string" for name in re.findall(r"[A-Za-z_]\w*", clean)
            )
            if stringy:
                fail(line_no, 'joining text with + is not JadLang; use interpolation, print "hi {name}"')
        for ident in re.findall(r"[A-Za-z_]\w*", clean):
            if ident in UNSUPPORTED:
                fail(line_no, UNSUPPORTED[ident])
            if ident in KEYWORDS or ident in defined:
                continue
            # Property-style leftovers such as xs.append were normalized;
            # anything else unknown is almost certainly an undefined name.
            fail(line_no, f"'{ident}' is not defined yet. Use let {ident} = ... first, or check the spelling")

    for line_no, raw in enumerate(lines, 1):
        line = strip_comment(raw).strip()
        if not line:
            continue
        if "'" in strip_strings(line):
            fail(line_no, 'use double quotes for text, for example print "hello"')
        first = re.match(r"([A-Za-z_]\w*)", line)
        if first and first.group(1) in UNSUPPORTED and not re.match(r"(let|fn)\s", line):
            fail(line_no, UNSUPPORTED[first.group(1)])

        if line == "}":
            if not stack:
                fail(line_no, "extra } with no matching { above it")
            kind, _ = stack.pop()
            if kind == "fn":
                in_fn = None
            continue
        m = re.match(r"\}\s*elif\s+(.+)\s*\{$", line)
        if m:
            if not stack or stack[-1][0] not in ("if", "elif"):
                fail(line_no, "elif must come right after an if block: } elif score > 90 {")
            check_expr(m.group(1), line_no)
            stack[-1] = ("elif", line_no)
            continue
        if line == "} else {":
            if not stack or stack[-1][0] not in ("if", "elif"):
                fail(line_no, "else must come right after an if/elif block: } else {")
            stack[-1] = ("else", line_no)
            continue

        m = re.match(r"fn\s+(\w+)\s*\(([^)]*)\)\s*\{$", line)
        if m:
            if stack:
                fail(line_no, "fn must be at the top level, not inside another block")
            if m.group(1) in seen_fns:
                fail(line_no, f"fn {m.group(1)} is already defined above; rename one of them")
            seen_fns.add(m.group(1))
            params = [x.strip() for x in m.group(2).split(",") if x.strip()]
            if len(params) != len(set(params)):
                fail(line_no, f"fn {m.group(1)} uses the same parameter name twice; give each parameter its own name")
            in_fn = m.group(1)
            stack.append(("fn", line_no))
            for param in functions.get(in_fn, {}).get("params", []):
                defined.add(param)
                types[param] = "int"
            continue
        if line.startswith("fn "):
            fail(line_no, "write a function like: fn add(a, b) {  then return a + b  then }")

        m = re.match(r"match\s+(.+)\s*\{$", line)
        if m:
            check_expr(m.group(1), line_no)
            stack.append(("match", line_no))
            continue
        m = re.match(r"case\s+(.+)\s*\{$", line)
        if m:
            if not stack or stack[-1][0] not in ("match", "case"):
                fail(line_no, "case only works inside match, like: match score {  case 100 {  print \"perfect\"  }  case _ {  print \"keep going\"  }  }")
            if m.group(1).strip() != "_":
                check_expr(m.group(1), line_no)
            if stack[-1][0] == "case":
                stack[-1] = ("case", line_no)
            else:
                stack.append(("case", line_no))
            continue
        if line.startswith("case "):
            fail(line_no, "write a case like: case 100 {  then the lines  then }")

        m = re.match(r"for\s+(\w+)\s+in\s+(.+)\s*\{$", line)
        if m:
            bound = m.group(2).strip()
            if ".." in bound:
                for part in bound.split(".."):
                    check_expr(part.strip(), line_no)
            else:
                check_expr(bound, line_no)
            defined.add(m.group(1))
            types[m.group(1)] = "int"
            stack.append(("for", line_no))
            continue
        m = re.match(r"(if|while|repeat)\s+(.+)\s*\{$", line)
        if m:
            check_expr(m.group(2), line_no)
            stack.append((m.group(1), line_no))
            continue
        if re.match(r"(if|elif|else|while|for|repeat|match)\b", line):
            fail(line_no, "blocks start with { on the same line, for example: if score > 90 {")

        if line in ("break", "continue"):
            if not any(kind in ("for", "while", "repeat") for kind, _ in stack):
                fail(line_no, f"{line} only works inside a for, repeat or while loop")
            continue

        m = re.match(r"let\s+(\w+)\s*=\s*(.+)$", line)
        if m:
            name, expr = m.group(1), m.group(2).strip()
            check_expr(expr, line_no)
            if re.search(r"(?<![<>=!])==|!=|<=|>=|(?<![<])<(?![<=])|(?<![>])>(?![>=])", strip_strings(expr)) and not expr.startswith("["):
                fail(line_no, "comparisons cannot be stored in a variable in JadLang 1.0; use if, or store 1/0 in an integer flag")
            defined.add(name)
            if expr.startswith("["):
                inner = expr[1:expr.rfind("]")] if "]" in expr else ""
                items = [x for x in split_top_level(inner) if x] if inner.strip() else []
                if any(is_string_expr(item) for item in items):
                    fail(line_no, "arrays of text are not in JadLang 1.0; arrays hold integers, use separate string variables")
                types[name] = "array"
                arrays[name] = len(items)
            elif expr.startswith('"') or re.match(r"(arg|read)\s*\(", expr) or types.get(expr) == "string":
                types[name] = "string"
            elif types.get(expr) == "array":
                types[name] = "array"
                arrays[name] = arrays.get(expr)
            else:
                types[name] = "int"
            continue
        if line.startswith("let "):
            fail(line_no, "write a variable like: let score = 95")

        m = re.match(r"push\s+(\w+)\s+(.+)$", line)
        if m:
            if m.group(1) not in defined:
                fail(line_no, f"'{m.group(1)}' is not defined yet. Use let {m.group(1)} = [] first")
            if m.group(1) in types and types[m.group(1)] != "array":
                fail(line_no, f"push only works on an array, and {m.group(1)} is not an array; make it with let {m.group(1)} = [] first")
            check_expr(m.group(2), line_no)
            if is_string_expr(m.group(2)):
                fail(line_no, "push only adds integers; arrays hold integers, not text")
            if arrays.get(m.group(1)) is not None:
                arrays[m.group(1)] += 1
            continue

        m = re.match(r"write\s+(\".*?\")\s+(.+)$", line)
        if m:
            check_expr(m.group(2), line_no)
            continue
        if line.startswith("write "):
            fail(line_no, 'write a file like: write "notes.txt" "hello"  or  write "notes.txt" text')

        if line.startswith("print "):
            expr = line[6:].strip()
            if len(split_top_level(expr)) > 1:
                fail(line_no, 'print takes one value; use interpolation, print "score {score}"')
            check_expr(expr, line_no)
            if re.search(r"==|!=|<=|>=|&&|\|\|", strip_strings(expr)):
                fail(line_no, "print cannot print a comparison in JadLang 1.0; use if and print text or 1/0")
            if expr in types and types[expr] == "array":
                fail(line_no, f"print cannot print the whole array {expr}; print len({expr}) or one item like {expr}[0]")
            continue
        if line.startswith("assert "):
            check_expr(line[7:], line_no)
            continue
        if line.startswith("return "):
            if in_fn is None:
                fail(line_no, "return only works inside a fn")
            expr = line[7:].strip()
            check_expr(expr, line_no)
            if expr.startswith('"') or types.get(expr) == "string":
                fail(line_no, "fn returns an integer in JadLang 1.0; print text inside the fn or return a number code")
            if expr.startswith("[") or types.get(expr) == "array":
                fail(line_no, "fn returns an integer in JadLang 1.0, not an array; return len(xs), one item like xs[0], or a number code")
            continue
        if line == "return":
            fail(line_no, "every fn returns an integer; use return 0 if there is no answer")

        m = re.match(r"(\w+)\s*\[(.+)\]\s*=\s*(.+)$", line)
        if m:
            if m.group(1) not in defined:
                fail(line_no, f"'{m.group(1)}' is not defined yet. Use let {m.group(1)} = [0, 0, 0] first")
            if m.group(1) in types and types[m.group(1)] != "array":
                fail(line_no, f"{m.group(1)} is not an array, so {m.group(1)}[0] = ... does not work; make it with let {m.group(1)} = [0, 0, 0] first")
            check_expr(m.group(2), line_no)
            check_expr(m.group(3), line_no)
            slot = m.group(2).strip()
            if slot.isdigit() and arrays.get(m.group(1)) is not None and int(slot) >= arrays[m.group(1)]:
                fail(line_no, f"{m.group(1)}[{slot}] is out of bounds, {m.group(1)} has {arrays[m.group(1)]} items; use push {m.group(1)} ... to add one")
            if is_string_expr(m.group(3)):
                fail(line_no, "arrays hold integers, so this slot cannot hold text; use a separate string variable")
            continue
        m = re.match(r"(\w+)\s*=\s*(.+)$", line)
        if m:
            if m.group(1) not in defined:
                fail(line_no, f"'{m.group(1)}' is not defined yet. Use let {m.group(1)} = ... first")
            check_expr(m.group(2), line_no)
            old_type = types.get(m.group(1))
            rhs = m.group(2).strip()
            new_type = "array" if rhs.startswith("[") else "string" if is_string_expr(rhs) else types.get(rhs, "int")
            if old_type and new_type != old_type:
                words = {"int": "a number", "string": "text", "array": "an array"}
                fail(line_no, f"{m.group(1)} is {words[old_type]}, so it cannot become {words[new_type]}; use let with a new name for {words[new_type]}")
            if rhs.startswith("["):
                inner = rhs[1:rhs.rfind("]")] if "]" in rhs else ""
                items = [x for x in split_top_level(inner) if x] if inner.strip() else []
                if any(is_string_expr(item) for item in items):
                    fail(line_no, "arrays of text are not in JadLang 1.0; arrays hold integers, use separate string variables")
                arrays[m.group(1)] = len(items)
                types[m.group(1)] = "array"
            elif types.get(rhs) == "array":
                arrays[m.group(1)] = arrays.get(rhs)
            continue
        # A bare expression/call statement is not JadLang; point at the fix.
        if re.match(r"\w+\s*\(", line):
            fail(line_no, "call a function by storing or printing its answer, for example let answer = add(2, 3)  or  print add(2, 3)")
        fail(line_no, f"I do not understand this line yet: {line}  (one statement per line; see SPEC.md)")

    if stack:
        kind, opened = stack[-1]
        fail(opened, f"this {kind} block is missing its closing }}")
    return True


def _matching_paren(text, start):
    depth, in_string, escaped = 0, False, False
    for i in range(start, len(text)):
        ch = text[i]
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_string:
            escaped = True
            continue
        if ch == '"':
            in_string = not in_string
        elif not in_string:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    return i
    return -1


def fix(expr, functions=None):
    """Translate a JadLang expression to Blood."""
    functions = functions or {}
    # arg(n) / read(path) anywhere in an expression.
    for name, template in (
        ("arg", '(if std.os.args().len() > {a} {{ std.os.args()[{a}] }} else {{ "" }})'),
        ("read", '(std.sys.Fs.read_text({a}) ?? "")'),
    ):
        while True:
            m = re.search(rf"\b{name}\s*\(", strip_strings(expr))
            if not m:
                break
            open_at = expr.index("(", m.start())
            close_at = _matching_paren(expr, open_at)
            if close_at < 0:
                break
            arg = expr[open_at + 1:close_at].strip()
            expr = expr[:m.start()] + template.format(a=arg) + expr[close_at + 1:]
    expr = re.sub(r"\blen\s*\(\s*(\w+)\s*\)", r"\1.len().to_i64()", expr)
    # name[index expr] -> name[(index expr).to_u64()], scanning left to right
    # once so generated .to_u64() indexes are never rewritten again.
    search_from = 0
    while True:
        m = re.search(r"\b(\w+)\[([^\[\]]+)\]", strip_strings(expr[search_from:]))
        if not m:
            break
        start = search_from + m.start()
        end = search_from + m.end()
        inner = expr[start:end].split("[", 1)[1][:-1].strip()
        if inner.endswith(".to_u64()"):
            search_from = end
            continue
        replacement = f"{m.group(1)}[{inner}u64]" if inner.isdigit() else f"{m.group(1)}[({inner}).to_u64()]"
        expr = expr[:start] + replacement + expr[end:]
        search_from = start + len(replacement)
    # Calls to functions that print/write can fail in Blood: add ?
    for name, info in functions.items():
        if not info.get("fails"):
            continue
        search_from = 0
        while True:
            m = re.search(rf"\b{name}\s*\(", strip_strings(expr[search_from:]))
            if not m:
                break
            start = search_from + m.start()
            open_at = expr.index("(", start)
            close_at = _matching_paren(expr, open_at)
            if close_at < 0:
                break
            if not expr[close_at + 1:].lstrip().startswith("?"):
                expr = expr[:close_at + 1] + "?" + expr[close_at + 1:]
            search_from = close_at + 2
    return expr


def bound(expr, functions):
    expr = expr.strip()
    if re.fullmatch(r"-?\d+", expr):
        return f"{expr}i64"
    return fix(expr, functions)


def transpile(src):
    check(src)
    lines = normalized_lines(src)
    functions = function_info(lines)
    # Match closing-brace-before-case is handled by the stack logic below.
    out = []
    indent = 0
    counter = 0
    match_stack = []  # each: {var, first, depth, closed}
    var_types = {}  # name -> i64 | str | Vec<i64>, for let-copy typing

    for raw in lines:
        line = strip_comment(raw).strip()
        if not line:
            continue
        if line == "}":
            if match_stack and indent == match_stack[-1]["depth"] + 1:
                top = match_stack[-1]
                if top["closed"]:
                    # This } closes the whole match.
                    indent = top["depth"]
                    out.append("    " * indent + "}")
                    match_stack.pop()
                else:
                    # This } closes one case; the next case becomes else-if.
                    top["closed"] = True
                continue
            indent -= 1
            out.append("    " * indent + "}")
            continue
        m = re.match(r"\}\s*elif\s+(.+)\s*\{$", line)
        if m:
            indent -= 1
            out.append("    " * indent + f"}} else if {fix(m.group(1), functions)} {{")
            indent += 1
            continue
        if line == "} else {":
            indent -= 1
            out.append("    " * indent + "} else {")
            indent += 1
            continue
        pad = "    " * indent

        m = re.match(r"match\s+(.+)\s*\{$", line)
        if m:
            counter += 1
            expr = m.group(1).strip()
            var = expr if re.fullmatch(r"[A-Za-z_]\w*", expr) else f"_match{counter}"
            if var != expr:
                out.append(pad + f"let {var}: i64 = {fix(expr, functions)}")
            match_stack.append({"var": var, "first": True, "depth": indent, "closed": False})
            continue
        m = re.match(r"case\s+(.+)\s*\{$", line)
        if m and match_stack:
            top = match_stack[-1]
            value = m.group(1).strip()
            cond = "true" if value == "_" else f"{top['var']} == {fix(value, functions)}"
            if top["first"]:
                out.append("    " * top["depth"] + f"if {cond} {{")
                top["first"] = False
            else:
                out.append("    " * top["depth"] + (f"}} else {{" if cond == "true" else f"}} else if {cond} {{"))
            indent = top["depth"] + 1
            top["closed"] = False
            continue

        m = re.match(r"fn\s+(\w+)\s*\(([^)]*)\)\s*\{$", line)
        if m:
            params = ", ".join(
                f"{p.strip()}: i64" for p in m.group(2).split(",") if p.strip()
            )
            info = functions.get(m.group(1), {"needs": set(), "fails": False})
            needs = ""
            if info["needs"]:
                needs = " needs { " + ", ".join(sorted(info["needs"])) + " }"
            fails = " fails { std.sys.IoError }" if info["fails"] else ""
            out.append(f"pub fn {m.group(1)}({params}) -> i64{needs}{fails} {{")
            indent += 1
            continue
        m = re.match(r"repeat\s+(.+)\s*\{$", line)
        if m:
            counter += 1
            out.append(pad + f"for _i{counter} in 0u64..({bound(m.group(1), functions)}).to_u64() {{")
            indent += 1
            continue
        m = re.match(r"for\s+(\w+)\s+in\s+(.+?)\.\.(.+)\s*\{$", line)
        if m:
            out.append(
                pad
                + f"for {m.group(1)}_u in ({bound(m.group(2), functions)}).to_u64()..({bound(m.group(3), functions)}).to_u64() {{"
            )
            indent += 1
            out.append("    " * indent + f"let {m.group(1)}: i64 = {m.group(1)}_u.to_i64()")
            continue
        m = re.match(r"for\s+(\w+)\s+in\s+(.+)\s*\{$", line)
        if m:
            out.append(pad + f"for {m.group(1)}_u in 0u64..({bound(m.group(2), functions)}).to_u64() {{")
            indent += 1
            out.append("    " * indent + f"let {m.group(1)}: i64 = {m.group(1)}_u.to_i64()")
            continue
        m = re.match(r"(while|if)\s+(.+)\s*\{$", line)
        if m:
            out.append(pad + f"{m.group(1)} {fix(m.group(2), functions)} {{")
            indent += 1
            continue
        if line in ("break", "continue"):
            out.append(pad + line)
            continue
        m = re.match(r"push\s+(\w+)\s+(.+)$", line)
        if m:
            out.append(pad + f"{m.group(1)}.push({fix(m.group(2), functions)})")
            continue
        m = re.match(r"write\s+(\".*?\")\s+(.+)$", line)
        if m:
            out.append(pad + f"std.sys.write_text({m.group(1)}, {fix(m.group(2), functions)})?")
            continue
        if line.startswith("assert "):
            out.append(pad + f"assert {fix(line[7:], functions)}")
            continue
        if line.startswith("print "):
            expr = line[6:].strip()
            if expr.startswith('"'):
                def interp(match):
                    inner = match.group(1).strip()
                    return "${" + fix(inner, functions) + "}"
                txt = re.sub(r"\{([^{}]+)\}", interp, expr)
                out.append(pad + f'std.sys.Stdio.write_out({txt[:-1]}\\n")?')
            elif re.fullmatch(r"[A-Za-z_]\w*", expr):
                out.append(pad + f'std.sys.Stdio.write_out("${{{expr}}}\\n")?')
            else:
                # Typed temp so print 42 / print 2 + 3 / print fact(5) work.
                counter += 1
                typ = "str" if re.match(r"(arg|read)\s*\(", expr) else "i64"
                out.append(pad + f"let _print{counter}: {typ} = {fix(expr, functions)}")
                out.append(pad + f'std.sys.Stdio.write_out("${{_print{counter}}}\\n")?')
            continue
        if line.startswith("return "):
            out.append(pad + f"return {fix(line[7:], functions)}")
            continue
        m = re.match(r"let\s+(\w+)\s*=\s*(.+)$", line)
        if m:
            expr = m.group(2).strip()
            if expr.startswith("[") or var_types.get(expr) == "Vec<i64>":
                var_types[m.group(1)] = "Vec<i64>"
                out.append(pad + f"let {m.group(1)}: Vec<i64> = {fix(expr, functions)}")
            elif expr.startswith('"') or re.match(r"(arg|read)\s*\(", expr) or var_types.get(expr) == "str":
                var_types[m.group(1)] = "str"
                # Interpolation in a stored string.
                if expr.startswith('"'):
                    expr = re.sub(
                        r"\{([^{}]+)\}",
                        lambda mm: "${" + fix(mm.group(1).strip(), functions) + "}",
                        expr,
                    )
                    out.append(pad + f"let {m.group(1)}: str = {expr}")
                else:
                    out.append(pad + f"let {m.group(1)}: str = {fix(expr, functions)}")
            else:
                var_types[m.group(1)] = "i64"
                out.append(pad + f"let {m.group(1)}: i64 = {fix(expr, functions)}")
            continue
        out.append(pad + fix(line, functions))

    funcs, main, in_fn, depth = [], [], False, 0
    for generated in out:
        if generated.startswith("pub fn "):
            in_fn, depth = True, 1
            funcs.append(generated)
            continue
        if in_fn:
            funcs.append(generated)
            depth += generated.count("{") - generated.count("}")
            if depth == 0:
                in_fn = False
            continue
        main.append(generated)
    body = "\n".join("    " + generated if generated.strip() else generated for generated in main)
    return (
        "namespace jad_app\n\n"
        + "\n".join(funcs)
        + ("\n\n" if funcs else "")
        + "pub fn main() needs { std.sys.Stdio, std.sys.Env, std.sys.Fs } "
        + f"fails {{ std.sys.IoError }} {{\n{body}\n}}\n"
    )


def build(src_path, out_name):
    src = pathlib.Path(src_path).read_text()
    blood = transpile(src)
    out_path = pathlib.Path(out_name).expanduser()
    if not out_path.is_absolute():
        out_path = pathlib.Path.cwd() / out_path
    env = dict(os.environ)
    env["PATH"] = os.path.expanduser("~/.blood/bin:") + env.get("PATH", "")
    with tempfile.TemporaryDirectory(prefix="jadlang-") as tmp:
        pkg = pathlib.Path(tmp) / "jad_app"
        try:
            subprocess.run(
                ["blood", "new", "jad_app"],
                cwd=tmp, check=True, env=env,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except FileNotFoundError:
            raise SystemExit(
                "JadLang error: Blood is not installed or not on PATH. "
                "Install Blood first (https://github.com/anomalyco/blood), then build again. "
                "You can still run: python3 jad.py --check file.jad"
            )
        except subprocess.CalledProcessError:
            raise SystemExit("JadLang error: Blood could not create its build package. Check that Blood is installed correctly.")
        (pkg / "main.blood").write_text(blood)
        try:
            subprocess.run(
                ["blood", "build", "--release", "--opt", "3", "--lto", "full", "-o", str(out_path)],
                cwd=pkg, check=True, env=env,
            )
        except FileNotFoundError:
            raise SystemExit("JadLang error: Blood is not installed or not on PATH.")
        except subprocess.CalledProcessError:
            raise SystemExit(
                "JadLang error: the checker passed, but Blood rejected the generated code above. "
                "This is usually a JadLang limit (see SPEC.md, Limits) or a compiler bug; "
                "try python3 jad.py --emit-blood file.jad to inspect it."
            )
    return blood


USAGE = """JadLang 1.0 prototype
usage:
  python3 jad.py --check file.jad       plain-words check, no build
  python3 jad.py --emit-blood file.jad  show generated Blood
  python3 jad.py file.jad [app-name]    build a native app (default: jad-app)
  python3 jad.py --version
Requires Blood to build: https://github.com/anomalyco/blood
"""


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(USAGE)
        return 0 if argv else 2
    if argv[0] in ("--version", "version"):
        print(f"JadLang {VERSION} prototype")
        return 0
    if argv[0] in ("--check", "check"):
        if len(argv) != 2:
            print("usage: python3 jad.py --check file.jad", file=sys.stderr)
            return 2
        path = pathlib.Path(argv[1])
        if not path.is_file():
            print(f"JadLang error: cannot find {argv[1]}", file=sys.stderr)
            return 1
        check(path.read_text())
        print(f"JadLang check passed: {argv[1]}")
        return 0
    if argv[0] in ("--emit-blood", "emit-blood"):
        if len(argv) != 2:
            print("usage: python3 jad.py --emit-blood file.jad", file=sys.stderr)
            return 2
        path = pathlib.Path(argv[1])
        if not path.is_file():
            print(f"JadLang error: cannot find {argv[1]}", file=sys.stderr)
            return 1
        print(transpile(path.read_text()))
        return 0
    path = pathlib.Path(argv[0])
    if not path.is_file():
        print(f"JadLang error: cannot find {argv[0]}", file=sys.stderr)
        return 1
    out = argv[1] if len(argv) > 1 else "jad-app"
    build(argv[0], out)
    print(f"built {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
