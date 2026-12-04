#!/bin/bash
# M1J: after the probe (J33n), the front (PF/A32) and N1's checks: the summaries in post.txt
SP=/private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad; J=/private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work; cd $SP/v9k/m1c
$J/waitm.sh 2400 $J/J33n/DONE $J/PF/ALLDONE $J/N1_ANADONE
echo "== nest"; grep -c "^NEST" $J/J33n/tb.txt; grep "^NEST" $J/J33n/tb.txt | awk '{print $6}' | sort | uniq -c
python3 - <<'PY'
import re
J="/private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work"; B="/private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1i_work/rom32g/game_v9k_test32"
lab={}
for f in (B+".labels", B+".far31.labels", B+".far30.labels", B+".snd.labels"):
    for ln in open(f):
        m=re.match(r'(\S+):\s+equ \$([0-9a-fA-F]+)',ln)
        if m: lab.setdefault(int(m.group(2),16), m.group(1))
ks=sorted(lab)
import bisect
def nm(w):
    i=bisect.bisect_right(ks,w)-1
    return '%s+%d'%(lab[ks[i]],w-ks[i]) if i>=0 and w-ks[i]<0x100 else '%04X'%w
lines=open(J+"/J33n/tb.txt").read().split("\n")
ns=[i for i,l in enumerate(lines) if l.startswith("NEST")]
print("first nest", lines[ns[0]][:60] if ns else None, "last", lines[ns[-1]][:60] if ns else None)
pl=sorted(set((l.split()[2], l.split()[3]) for l in (lines[i] for i in ns)))
print("nests by play/tick (first 12):", pl[:12], "distinct", len(pl))
seen=set()
for i in ns:
    p=lines[i].split(); o=lines[i+1].split()
    key=(tuple(nm(int(w,16)) for w in p[9:15]), tuple(nm(int(w,16)) for w in o[3:9]))
    if key in seen: continue
    seen.add(key); print("NEST t %s play %s tick %s d %s: inner %s | outer %s" % (p[1],p[2],p[3],p[5], key[0], key[1]))
    if len(seen)>=6: break
PY
echo "== front"; SP=$SP /Users/rodrigogarcia/.venvs/msxports/bin/python tools/v9k/tm3h/cmpf.py $J/PF A31 A32 2>&1 | tail -3
echo "== sprchk"; /Users/rodrigogarcia/.venvs/msxports/bin/python tools/v9k/m1g/sprchk.py $J/N1 56.0,56.905,57.940,58.179,59.175 2>&1 | tail -6
echo "== slots"; tail -4 $J/N1_slots.txt; awk '{for(i=1;i<=NF;i++) if($i=="bad") s+=$(i+1)} END {print "bad sum", s}' $J/N1_slots.txt
echo "== v9check"; grep -v " 0 tiles_bad 0 store_bad\|^$" $J/N1_v9check.txt | grep -i "bad\|fault" | awk '{print $1, $2, $3, $4, $5, $6, $7, $8}' | head -30; tail -3 $J/N1_v9check.txt
echo "== palline"; tail -4 $J/N1_palline.txt; echo "== paltime"; tail -3 $J/N1_paltime.txt; echo "== ioch"; tail -6 $J/N1_ioch.txt
echo "== scr"; head -4 $J/scr_tr.txt; tail -1 $J/scr_tr.txt
echo "== hud"; ls $J/N1png | awk -F'[d.]' '{print}' | grep "^d05[0-3]" | head -3
