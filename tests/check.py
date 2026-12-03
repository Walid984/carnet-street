import re, sys
sys.stdout.reconfigure(encoding="utf-8")
t = open(sys.argv[1], encoding='utf-8').read()
m = re.search(r'<pre id="testout">(.*?)</pre>', t, re.S)
o = m.group(1) if m else 'NO OUTPUT'
L = o.split('\n')
bad = [l for l in L if not l.startswith('PASS')]
print(len(L), 'lignes')
print('\n'.join(bad) if bad else 'TOUT PASS')
for l in L:
    if '(info)' in l:
        print(l)
sys.exit(1 if bad else 0)
