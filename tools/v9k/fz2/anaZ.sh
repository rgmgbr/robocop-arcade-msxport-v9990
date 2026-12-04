#!/bin/bash
# FZ2: wait (capped at 6600 s, a stall at 900 s, the lanes beaten) for the runs and the builds, then every check's output
W=SP/fz2_work; cd SP/v9k/m1c; P=/Users/rodrigogarcia/.venvs/msxports/bin/python; end=$((SECONDS+6600)); last=$SECONDS; nb=0; rc=5
while [ $SECONDS -lt $end ]; do
  if [ -e $W/A/S34/DONE ] && [ -e $W/B/S33/DONE ] && [ -e $W/GDA/ALLDONE ] && [ -e $W/GDB/ALLDONE ] && grep -q ALL $W/bg_rc.txt 2>/dev/null; then rc=0; break; fi
  [ -n "$(find $W -newermt '-90 seconds' -type f 2>/dev/null | head -1)" ] && last=$SECONDS
  if [ $((SECONDS-last)) -gt 900 ]; then rc=4; break; fi
  if [ $SECONDS -ge $nb ]; then python3 tools/emulock.py beat fz2 >/dev/null 2>&1; python3 tools/emulock.py beat fz2 --lane b >/dev/null 2>&1; nb=$((SECONDS+240)); fi
  sleep 20
done
{
echo "wait rc $rc at $SECONDS s"; for f in A/S34/DONE B/S33/DONE GDA/ALLDONE GDB/ALLDONE; do [ -e $W/$f ] && echo "have $f" || echo "MISSING $f"; done; cat $W/bg_rc.txt
echo "== depth"; for r in A/S34 B/S33; do printf "%s: " $r; awk '$1=="ST"{d[$5]++} $1=="SD"{sd++} $1=="SE"{se++} $1=="NEST"{ne++} $1=="R"{r++; t=t" "$2} END{printf "depth"; for(k in d) printf " %s:%d", k, d[k]; printf "; SD %d; SE %d; NEST %d; R %d at%s\n", sd, se, ne, r, t}' $W/$r/tb.txt; done
echo "== regfile"; python3 tools/v9k/sr1/regfile.py $W/B/S33 $W/A/S34 > $W/regfile.txt 2>&1; head -7 $W/regfile.txt | cut -c1-300
echo "== sndcmp"; python3 tools/v9k/m1j/sndcmp.py $W/B/S33 $W/A/S34 > $W/sndcmp.txt 2>&1; head -22 $W/sndcmp.txt | cut -c1-300
echo "== fmorph"; python3 tools/v9k/m1j/fmorph.py $W/B/S33 $W/A/S34 2>&1 | cut -c1-400
echo "== tb_cmp"; python3 tools/v9k/tm3b/tb_cmp.py $W/B/S33 $W/A/S34 2>&1 | tail -10 | cut -c1-300
echo "== ana"; python3 tools/v9k/m1i/ana.py $W/B/S33 $W/A/S34 > $W/ana_m1i.txt 2>&1; tail -22 $W/ana_m1i.txt | cut -c1-300
echo "== ioch"; for r in A/S34 B/S33; do printf "%s: " $r; python3 tools/v9k/tm3j/ioch.py $W/$r/io.txt 2>&1 | cut -c1-500; done
echo "== paltime S34"; $P -I tools/v9k/paltime.py $W/A/S34/paltime.txt $W/rom34g/game_v9k_test34.far30.labels > $W/paltime34.txt 2>&1; tail -14 $W/paltime34.txt | cut -c1-300
echo "== paltime S33"; $P -I tools/v9k/paltime.py $W/B/S33/paltime.txt SP/sr1_work/rom33g/game_v9k_test33.far30.labels > $W/paltime33.txt 2>&1; tail -6 $W/paltime33.txt | cut -c1-300
echo "== the turbo R's screen"; cat $W/A/scr_tr.txt
echo "== hud"; mkdir -p $W/hud; d=$(ls $W/A/S34 | grep "^p1t00[3-6][0-9]0\.v9$" | head -1); cp $W/A/S34/${d%.v9}.* $W/hud/; $P -I tools/v9k/palline.py $W/hud --bands 27,55,119,183 --design 32,55,119,192 --png $W/hudpng 2>&1 | tail -2; ls $W/hudpng | head -3
echo "== drift runs"; python3 $W/gdana.py $W/GDA/GD1.log $W/GDB/GD2.log
echo "== fresh make test"; tail -4 $W/fresh_test.log; grep -c "\.\.\. ok$" $W/fresh_test.log
du -sh $W/A/S34 $W/B/S33; df -h /System/Volumes/Data | tail -1
} > $W/ana.txt 2>&1
echo "ANA rc $rc"
