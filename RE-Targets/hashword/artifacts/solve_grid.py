#!/usr/bin/env python3
"""Constraint-driven hashword solver using the native custom-SHA cracker."""
import os, re, subprocess, sys

BIN = os.path.join(os.path.dirname(__file__), "crack_custom_sha")
TARGETS = "/tmp/opencode/hashword_maps.txt"
CORPORA = ["/tmp/opencode/wordfreq500k.txt", "/tmp/opencode/words_alpha.txt"]
TMP = "/tmp/opencode/hashword_candidates.txt"

def load_grid():
    data = open('/tmp/opencode/hashword_download','rb').read()
    off = data.find(b'......#......#')
    unique = [data[off+i*21:off+(i+1)*21].decode() for i in range(19)]
    return [unique[0]] + unique + [unique[-1]]

def slots_from(grid):
    slots={}; n=0
    for r in range(21):
        for c in range(21):
            if grid[r][c]=='#': continue
            a = c==0 or grid[r][c-1]=='#'
            d = r==0 or grid[r-1][c]=='#'
            if not (a or d): continue
            n += 1
            if a:
                z=c
                while z<21 and grid[r][z]!='#': z+=1
                slots[f'{n}A']=[(r,x) for x in range(c,z)]
            if d:
                z=r
                while z<21 and grid[z][c]!='#': z+=1
                slots[f'{n}D']=[(x,c) for x in range(r,z)]
    return slots

def load_words():
    out=set()
    for path in CORPORA:
        for line in open(path,errors='ignore'):
            w=line.strip().split()[0] if line.strip() else ''
            if w and len(w)<=21: out.add(w.lower())
    # Crossword-friendly short forms and all single ASCII cells.
    out.update(chr(x) for x in range(32,127))
    return sorted(out)

def main():
    grid=load_grid(); slots=slots_from(grid)
    targets={m.group(1):m.group(2) for m in re.finditer(r'^(\d+[AD]) ([0-9a-f]{64})$',open(TARGETS).read(),re.M)}
    words=load_words(); cells={}; solved={'79A':'l','45A':'oof'}
    failed=set()
    def place(k,w):
        if len(w)!=len(slots[k]): raise ValueError((k,w,len(slots[k])))
        for p,ch in zip(slots[k],w):
            if p in cells and cells[p]!=ch: raise ValueError(('conflict',k,w,p,cells[p]))
            cells[p]=ch
    for k,w in solved.items(): place(k,w)
    while True:
        choices=[]
        for k,pos in slots.items():
            if k in solved: continue
            pat=''.join(cells.get(p,'.') for p in pos)
            tag=(k,pat)
            if tag in failed: continue
            rx=re.compile('^'+re.escape(pat).replace(r'\.','.')+'$')
            cand=[w for w in words if len(w)==len(pos) and rx.match(w)]
            if cand: choices.append((len(cand),-pat.count('.'),k,pat,cand))
        if not choices: break
        choices.sort()
        count,_,k,pat,cand=choices[0]
        # Avoid burning the timed instance on an unconstrained giant set; the
        # solve should cascade from already recovered intersections.
        if count > 6000:
            print('STOP smallest candidate set',count,k,pat);break
        open(TMP,'w').write('\n'.join(cand)+'\n')
        n=int(k[:-1]); direction=k[-1]
        print('TRY',k,'pattern',pat,'candidates',count,flush=True)
        p=subprocess.run([BIN,str(n),direction,targets[k],str(len(slots[k])),TMP],text=True,capture_output=True)
        m=re.search(r'^FOUND \S+ (.+)$',p.stdout,re.M)
        if not m:
            print('MISS',k,pat,flush=True);failed.add((k,pat));continue
        w=m.group(1);print('SOLVED',k,w,flush=True);solved[k]=w;place(k,w)
        print('COUNT',len(solved),'/',len(slots),flush=True)
        open('/tmp/opencode/hashword_partial.txt','w').write('\n'.join(f'{x} {solved[x]}' for x in sorted(solved,key=lambda z:(int(z[:-1]),z[-1])))+'\n')
    print('FINAL solved',len(solved),'/',len(slots))
    for r in range(21):print(''.join('#' if grid[r][c]=='#' else cells.get((r,c),'.') for c in range(21)))
    for k in sorted(solved,key=lambda z:(int(z[:-1]),z[-1])):print(k,solved[k])
    return 0 if len(solved)==len(slots) else 1

if __name__=='__main__': sys.exit(main())
