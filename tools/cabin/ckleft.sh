#!/bin/bash
# 左座全景：机长的眼睛在 (-.53,-.27,.70)，往左能看到侧窗后沿（-130 度），往右到 90 度
cd /home/claude/bl; C="eye=-.53,-.27,.70 pano=-130,90,-52,46"
go(){ local o=$1; shift; [ -f out/$o.npy ] || { ./v/bin/python cockpit.py -- out=out/$o $C "$@" 2>&1 | grep "render [0-9]\|Error" ; echo "$(date +%T) $o $?" ; } >> /tmp/ck_left.log; }
go QM pass=m w=4096 spp=10 dn=0
go QS0 pass=s w=4096 spp=30 seed=1
go QN0 pass=n w=4096 spp=30 seed=1
echo FIRSTDONE >> /tmp/ck_left.log
go QS1 pass=s w=4096 spp=24 seed=2
go QN1 pass=n w=4096 spp=24 seed=2
echo ALLDONE >> /tmp/ck_left.log
