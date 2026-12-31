#!/bin/bash
# 驾驶舱全景：左右各 80 度、上下 -50～46 度；每种光分两次算（不同随机种子），最后取平均
cd /home/claude/bl; C="eye=0,-.90,.745 pano=-80,80,-50,46"
go(){ local o=$1; shift; [ -f out/$o.npy ] || { ./v/bin/python cockpit.py -- out=out/$o $C "$@" 2>&1 | grep "render [0-9]\|Error" ; echo "$(date +%T) $o $?" ; } >> /tmp/ck_final.log; }
go PM pass=m w=3200 spp=10 dn=0
go PS0 pass=s w=3200 spp=24 seed=1
go PN0 pass=n w=3200 spp=26 seed=1
go PS1 pass=s w=3200 spp=24 seed=2
go PN1 pass=n w=3200 spp=26 seed=2
echo ALLDONE >> /tmp/ck_final.log
