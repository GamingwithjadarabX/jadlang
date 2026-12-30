#!/usr/bin/env python3
"""JadLang v0.1 - simple syntax, compiles to Blood, Blood compiles to native."""
import re, subprocess, sys, os, pathlib
ROOT=pathlib.Path(__file__).parent

def fix(expr):
    expr=re.sub(r'len\((\w+)\)', r'\1.len().to_i64()', expr)
    return re.sub(r'(\w+)\[([a-zA-Z_]\w*)\]', r'\1[\2.to_u64()]', expr)


def check(src):
    defined=set(); arrays={}
    for n,raw in enumerate(src.splitlines(),1):
        line=raw.strip()
        if not line or line.startswith('#'): continue
        if re.search(r'/\s*0(\D|$)',line): raise SystemExit(f"JadLang error line {n}: division by zero is not allowed")
        m=re.match(r'fn (\w+)\(([^)]*)\)',line)
        if m:
            defined.add(m.group(1)); defined.update(x.strip() for x in m.group(2).split(',') if x.strip()); continue
        m=re.match(r'let (\w+) = \[(.*)\]',line)
        if m:
            defined.add(m.group(1)); arrays[m.group(1)]=len([x for x in m.group(2).split(',') if x.strip()]); continue
        m=re.match(r'let (\w+) =',line)
        if m: defined.add(m.group(1)); continue
        m=re.match(r'for (\w+) in',line)
        if m: defined.add(m.group(1)); continue
        for name,idx in re.findall(r'(\w+)\[(\d+)\]',line):
            if name in arrays and int(idx)>=arrays[name]:
                raise SystemExit(f"JadLang error line {n}: {name}[{idx}] is out of bounds, {name} has {arrays[name]} items")
        # undefined variable in print/assignment RHS (simple names)
        m=re.match(r'(?:print|return) ([a-zA-Z_]\w*)$',line)
        if m and m.group(1) not in defined:
            raise SystemExit(f"JadLang error line {n}: '{m.group(1)}' is not defined yet. Use let {m.group(1)} = ... first")
    return True

def transpile(src):
    check(src)
    src=re.sub(r'\}\s*\n(case )', r'\1', src)
    out=[]; indent=0; counter=0; match_var=None; match_first=False
    for raw in src.splitlines():
        line=raw.strip()
        if not line or line.startswith('#'): continue
        if line=='}':
            if match_var and indent==0:
                match_var=None; continue
            indent-=1; out.append('    '*indent+'}'); continue
        m=re.match(r'\} elif (.+) \{$',line)
        if m:
            indent-=1; out.append('    '*indent+f"}} else if {fix(m.group(1))} {{"); indent+=1; continue
        if line=='} else {':
            indent-=1; out.append('    '*indent+'} else {'); indent+=1; continue
        pad='    '*indent
        m=re.match(r'match (\w+) \{$',line)
        if m:
            match_var=m.group(1); match_first=True; continue
        m=re.match(r'case (.+) \{$',line)
        if m and match_var:
            cond='true' if m.group(1)=='_' else f"{match_var} == {m.group(1)}"
            if match_first:
                out.append(pad+f"if {cond} {{"); match_first=False; indent+=1; continue
            else:
                out.append((f"}} else {{" if cond=='true' else f"}} else if {cond} {{"))
                continue
        m=re.match(r'fn (\w+)\(([^)]*)\) \{$',line)
        if m:
            params=', '.join(f"{p.strip()}: i64" for p in m.group(2).split(',') if p.strip())
            out.append(f"pub fn {m.group(1)}({params}) -> i64 {{"); indent+=1; continue
        m=re.match(r'repeat (.+) \{$',line)
        if m:
            counter+=1; v=f"_i{counter}"
            n=m.group(1); n=n+"i64" if n.isdigit() else n; out.append(pad+f"for {v} in 0u64..({n}).to_u64() {{"); indent+=1; continue
        m=re.match(r'for (\w+) in (\d+)\.\.(\d+) \{$',line)
        if m:
            out.append(pad+f"for {m.group(1)}_u in {m.group(2)}u64..{m.group(3)}u64 {{")
            indent+=1; out.append('    '*indent+f"let {m.group(1)}: i64 = {m.group(1)}_u.to_i64()"); continue
        m=re.match(r'for (\w+) in (.+) \{$',line)
        if m:
            n=m.group(2); n=n+"i64" if n.isdigit() else n; out.append(pad+f"for {m.group(1)}_u in 0u64..({n}).to_u64() {{")
            indent+=1; out.append('    '*indent+f"let {m.group(1)}: i64 = {m.group(1)}_u.to_i64()"); continue
        m=re.match(r'while (.+) \{$',line)
        if m:
            out.append(pad+f"while {fix(m.group(1))} {{"); indent+=1; continue
        m=re.match(r'if (.+) \{$',line)
        if m:
            out.append(pad+f"if {fix(m.group(1))} {{"); indent+=1; continue
        m=re.match(r'push (\w+) (.+)',line)
        if m:
            out.append(pad+f"{m.group(1)}.push({m.group(2)})"); continue
        m=re.match(r'write (".*?") (.+)',line)
        if m:
            out.append(pad+f"std.sys.write_text({m.group(1)}, {m.group(2)})?"); continue
        if line.startswith('assert '):
            out.append(pad+f"assert {line[7:]}"); continue
        if line.startswith('print '):
            expr=fix(line[6:])
            if expr.startswith('"'):
                txt=re.sub(r'\{(\w+)\}', r'${\1}', expr)
                out.append(pad+f'std.sys.Stdio.write_out({txt[:-1]}\\n")?')
            else:
                out.append(pad+f'std.sys.Stdio.write_out("${{{expr}}}\\n")?')
            continue
        if line.startswith('return '):
            out.append(pad+f"return {line[7:]}"); continue
        m=re.match(r'let (\w+) = (.+)',line)
        if m:
            # infer string vs int
            expr=m.group(2)
            if expr.startswith('['):
                out.append(pad+f"let {m.group(1)}: Vec<i64> = {expr}")
            elif expr.startswith('arg('):
                idx=expr[4:-1]
                out.append(pad+f'let {m.group(1)}: str = if std.os.args().len() > {idx} {{ std.os.args()[{idx}] }} else {{ "" }}')
            elif expr.startswith('read('):
                out.append(pad+f'let {m.group(1)}: str = std.sys.Fs.read_text({expr[5:-1]}) ?? ""')
            else:
                typ='str' if expr.startswith('"') else 'i64'
                out.append(pad+f"let {m.group(1)}: {typ} = {expr}")
            continue
        out.append(pad+fix(line))
    # split functions vs main: functions already pub fn at top level; wrap rest
    funcs=[]; main=[]; in_fn=False; depth=0
    for l in out:
        if l.startswith('pub fn '): in_fn=True; depth=1; funcs.append(l); continue
        if in_fn:
            funcs.append(l)
            depth+=l.count('{')-l.count('}')
            if depth==0: in_fn=False
            continue
        main.append(l)
    body='\n'.join('    '+l if l.strip() else l for l in main)
    return "namespace jad_app\n\n"+'\n'.join(funcs)+("\n\n" if funcs else "")+f"pub fn main() needs {{ std.sys.Stdio, std.sys.Env, std.sys.Fs }} fails {{ std.sys.IoError }} {{\n{body}\n}}\n"

def build(src_path, out_name):
    src=pathlib.Path(src_path).read_text()
    blood=transpile(src)
    pkg=ROOT/'build'/'jad_app'
    subprocess.run(['bash','-lc',f'export PATH="$HOME/.blood/bin:$PATH"; rm -rf {pkg}; cd {ROOT}/build && blood new jad_app >/dev/null'],check=True)
    (pkg/'main.blood').write_text(blood)
    env=dict(os.environ); env['PATH']=os.path.expanduser('~/.blood/bin:')+env['PATH']
    subprocess.run(['blood','build','--release','--opt','3','--lto','full','-o',str(ROOT/out_name)],cwd=pkg,check=True,env=env)
    return blood

if __name__=='__main__':
    if len(sys.argv)<2: print("usage: jad.py file.jad [output]"); raise SystemExit(2)
    out=sys.argv[2] if len(sys.argv)>2 else 'jad-app'
    build(sys.argv[1],out)
    print(f"built {ROOT/out}")
