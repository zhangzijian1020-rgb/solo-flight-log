#!/bin/bash
# 一次只算一遍（前台跑，不超过 9 分钟）：one.sh 名字。R/T = A330 站着 / 左座，K/U = A320 站着 / 左座；M 遮罩 S 天光 N 夜灯；末位是随机种子
cd /home/claude/bl; n=$1; [ -f out/$n.npy ] && { echo "$n 已有"; exit; }
case ${n:0:1} in R|K) V="eye=0,-.90,.745 pano=-80,80,-50,46 w=3200"; q=17;; T|U) V="eye=-.53,-.27,.70 pano=-130,90,-52,46 w=4096"; q=16;; esac
case ${n:0:1} in R|T) S=cockpit330.py;; K|U) S=cockpit.py;; esac
case ${n:1:1} in M) P="pass=m spp=10 dn=0";; S) P="pass=s spp=$q";; N) P="pass=n spp=$((q+1))";; esac
t0=$(date +%s); ./v/bin/python $S -- out=out/$n $V $P seed=$((${n:2:1}+1)) 2>&1 | grep "render [0-9]\|Error:\|sharp"; echo "$n $(( $(date +%s)-t0 ))s" | tee -a /tmp/ckone.log
