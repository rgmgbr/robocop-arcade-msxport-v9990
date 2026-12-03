# TM3N: two runs' front events (OUT/TAG.ev E and X lines, bp_type left out) paired by name and occurrence: those whose
# vbl_count differs or whose time differs by more than 4 ms. cmpev.py A.ev B.ev A0 A1 B0 B1 N (the windows in s, N lines)
import sys
from collections import defaultdict
def ev(f,t0,t1):
    out=[]
    for l in open(f):
        w=l.split()
        if w[0] not in 'EX': continue
        t=float(w[1])
        if t<t0 or t>t1: continue
        if w[0]=='E' and w[2] not in ('bp_type',): out.append(('E',t,w[2],int(w[4])))
        elif w[0]=='X': out.append(('X',t,w[-1],int(w[3])))
    return out
def keyed(s):
    c=defaultdict(int); r={}
    for k,t,n,v in s:
        c[(k,n)]+=1; r[(k,n,c[(k,n)])]=(t,v)
    return r
fa,fb,a0,a1,b0,b1=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7])
ka,kb=keyed(ev(fa,a0,a1)),keyed(ev(fb,b0,b1))
off=b0-a0
n=0
for key,(t,v) in sorted(ka.items(), key=lambda x:x[1][0]):
    if key not in kb: print('%.4f only A %s %s'%(t,key[1][:30],key[2])); continue
    t2,v2=kb[key]
    if v!=v2 or abs(t2-off-t)>0.004:
        n+=1
        if n<=int(sys.argv[7]): print('%.4f %s %s#%d vbl %d | B %.4f vbl %d (%+.1f ms)'%(t,key[0],key[1][:30],key[2],v,t2,v2,(t2-off-t)*1000))
print('paired',len(set(ka)&set(kb)),'onlyA',len(set(ka)-set(kb)),'onlyB',len(set(kb)-set(ka)),'differ',n)
