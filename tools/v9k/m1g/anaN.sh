#!/bin/bash
# M1G item 3: the checks on a run's dumps (N1): palline (+ PNGs), ana.py (rows against MAME, the $30s), slots.py,
# v9check, paltime, the io rules (tools/v9k/tm3j/ioch.py)
R=$1; cd /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c
/Users/rodrigogarcia/.venvs/msxports/bin/python -I tools/v9k/palline.py $R --bands 27,55,119,183 --design 32,55,119,192 --png ${R}png > ${R}_palline.txt 2>&1; echo "palline exit $?" >> ${R}_palline.txt
/Users/rodrigogarcia/.venvs/msxports/bin/python -I tools/v9k/m1c/ana.py ${R}png $R/log.txt > ${R}_ana.txt 2>&1
/Users/rodrigogarcia/.venvs/msxports/bin/python -I tools/v9k/m1e/slots.py $R build/v9k/game /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/rom32/game_v9k_test32.labels > ${R}_slots.txt 2>&1
/Users/rodrigogarcia/.venvs/msxports/bin/python -I tools/v9k/v9check.py $R build/v9k/game > ${R}_v9check.txt 2>&1
/Users/rodrigogarcia/.venvs/msxports/bin/python -I tools/v9k/paltime.py $R/paltime.txt /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/rom32/game_v9k_test32.labels > ${R}_paltime.txt 2>&1
/Users/rodrigogarcia/.venvs/msxports/bin/python -I tools/v9k/tm3j/ioch.py $R/io.txt > ${R}_ioch.txt 2>&1
echo done > ${R}_ANADONE
