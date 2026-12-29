"""Small KiCad S-expression reader/writer; no external dependencies."""
import json
import re

class Atom(str):
    pass

def parse(text):
    stack = []; roots = []
    for t in re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+', text):
        if t == '(':
            a = []
            (stack[-1] if stack else roots).append(a); stack.append(a)
        elif t == ')':
            stack.pop()
        else:
            stack[-1].append(json.loads(t) if t.startswith('"') else Atom(t))
    assert not stack and len(roots) == 1
    return roots[0]

def dump(x, level=0):
    if isinstance(x, Atom): return str(x)
    if not isinstance(x, list): return json.dumps(x, ensure_ascii=False)
    if not any(isinstance(v, list) for v in x): return '(' + ' '.join(dump(v) for v in x) + ')'
    first = next(i for i,v in enumerate(x) if isinstance(v,list))
    return '(' + ' '.join(dump(v) for v in x[:first]) + '\n' + '\n'.join('  '*(level+1)+dump(v,level+1) for v in x[first:]) + ')'

def children(x, tag): return [a for a in x if isinstance(a,list) and a and a[0] == tag]
def one(x, tag): return next(a for a in x if isinstance(a,list) and a and a[0] == tag)
