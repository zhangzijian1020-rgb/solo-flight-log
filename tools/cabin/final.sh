cd /home/claude/bl; R="nice -n 12 ./v/bin/python cabin.py --"
run(){ local n=$1; shift; [ -f out/$n.npy ] && return; $R out=out/$n "$@" >/tmp/bl_$n.log 2>&1; echo "$(date +%H:%M:%S) $n $(grep -c OK /tmp/bl_$n.log)" >> /tmp/bl_final.log; }
# 开场：一扇窗
for q in r:0 c:0 s:0 l:0 r:1 c:1 s:1 l:1; do p=${q%:*}; o=${q#*:}
 run F_$p${o}_w pass=$p single=1 ex=1.0 ez=.62 w=900 spp=56 shade=$o
 run F_$p${o}_c pass=$p single=1 ex=1.0 ez=.62 w=900 spp=72 shade=$o box=.22,.28,3.7778
done
# 座位：三扇窗
for p in c s l h; do
 run S_${p}1_w pass=$p w=1200 spp=56 shade=1 sl=1 sr=1
 run S_${p}1_c pass=$p w=1200 spp=72 shade=1 sl=1 sr=1 box=.22,.28,2.4
 run S_${p}0_c pass=$p w=1200 spp=72 shade=0 sl=1 sr=1 box=.22,.28,2.4
done
# 787：更高的窗，没有遮光板
for p in c s l h; do
 run B_${p}1_w kind=b787 pass=$p w=1200 spp=56 shade=1 sl=1 sr=1
 run B_${p}1_c kind=b787 pass=$p w=1200 spp=72 shade=1 sl=1 sr=1 box=.24,.35,2.0
done
echo ALLDONE >> /tmp/bl_final.log
