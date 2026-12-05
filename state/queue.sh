#!/bin/bash
cd /home/claude/purini
for n in $(seq -w 3 30); do
  [ -f out/$n/A2_assonometria_closeup.png ] && continue
  python3 render_views.py models/$n.3dm out/$n --size 1024 --samples 16 --views P0_disegno,P0b_frontale_prospettiva,P1_frontale_basso,P2_retro_basso,P3_laterale_basso,A2_assonometria_closeup > logs_$n.log 2>&1
  echo "done $n $(date +%T)" >> queue.log
done
echo ALLDONE >> queue.log
