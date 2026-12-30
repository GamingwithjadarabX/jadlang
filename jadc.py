#!/usr/bin/env python3
"""JadLang own backend: JadLang -> C -> native. No Blood."""
import re,subprocess,sys,pathlib
def transpile(src):
    out=["#include <stdio.h>","#include <stdint.h>","typedef int64_t i64;"]; indent=0; in_fn=False
    for raw in src.splitlines():
        line=raw.strip()
        if not line or line.startswith('#'): continue
        if line=='}':
            indent-=1; out.append('  '*indent+'}')
            if indent==0 and in_fn: in_fn=False
            continue
        pad='  '*indent
        m=re.match(r'fn (\w+)\(([^)]*)\) \{',line)
        if m:
            params=', '.join(f"i64 {p.strip()}" for p in m.group(2).split(',') if p.strip())
            out.append(f"i64 {m.group(1)}({params}) {{"); indent+=1; in_fn=True; continue
        if not in_fn and indent==0 and not any('int main' in x for x in out):
            out.append("int main(void) {"); indent=1; pad='  '
        m=re.match(r'for (\w+) in (\d+)\.\.(\d+) \{',line)
        if m: out.append(pad+f"for (i64 {m.group(1)}={m.group(2)}; {m.group(1)}<{m.group(3)}; {m.group(1)}++) {{"); indent+=1; continue
        m=re.match(r'for (\w+) in (.+) \{',line)
        if m: out.append(pad+f"for (i64 {m.group(1)}=0; {m.group(1)}<{m.group(2)}; {m.group(1)}++) {{"); indent+=1; continue
        m=re.match(r'(if|while) (.+) \{',line)
        if m: out.append(pad+f"{m.group(1)} ({m.group(2)}) {{"); indent+=1; continue
        if line=='} else {': indent-=1; out.append('  '*indent+'} else {'); indent+=1; continue
        if line.startswith('print "'):
            txt=line[7:-1]
            txt=re.sub(r'\{(\w+)\}', r'%lld', txt)
            vars=re.findall(r'\{(\w+)\}', line)
            args=(', '+', '.join(f"(long long){v}" for v in vars)) if vars else ''
            out.append(pad+f'printf("{txt}\\n"{args});'); continue
        if line.startswith('print '):
            out.append(pad+f'printf("%lld\\n",(long long)({line[6:]}));'); continue
        if line.startswith('return '): out.append(pad+f"return {line[7:]};"); continue
        if line.startswith('assert '): out.append(pad+f"if (!({line[7:]})) return 1;"); continue
        m=re.match(r'let (\w+) = (.+)',line)
        if m: out.append(pad+f"i64 {m.group(1)} = {m.group(2)};"); continue
        out.append(pad+line+';')
    if indent==1: out.append("  return 0;"); out.append("}")
    return '\n'.join(out)+'\n'
if __name__=='__main__':
    src=pathlib.Path(sys.argv[1]).read_text(); out=sys.argv[2] if len(sys.argv)>2 else 'jad-app'
    c=pathlib.Path('/tmp/jadlang.c'); c.write_text(transpile(src))
    subprocess.run(['cc','-O3','-march=native','-flto',str(c),'-o',out],check=True)
    print(f"built {out} with JadLang own backend")
