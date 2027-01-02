# 机型模型 · Aircraft models

`hd/*.bin.gz` 是机型外形，`hd/*.webp` 是面板线、舷窗、舱门等细节贴图，`hd/t/*.webp` 是每一架坐过的飞机的缩略图（用网站自己的渲染代码画的）。

都由下面这些 FlightGear 社区的开源模型整理而来：只保留外形，去掉起落架、座舱内饰、灯光和演示涂装，统一成米制坐标，凹多边形重新三角化，低面数的机身做曲面细分，每个顶点烘焙环境遮蔽。

**涂装是本站原创的**：按航司的常用颜色画的抽象图案，加上两字代码和这架飞机的注册号；不含任何航司标志、吉祥物或字标。

*Exterior shapes, detail textures (panel lines, windows, doors) and thumbnails for the aircraft shown on the site. Converted from the FlightGear community models below: exterior only, landing gear / interior / lights / demo liveries removed, rescaled to metres, re-triangulated, smoothed where the source was low-poly, ambient occlusion baked per vertex. Liveries are original abstract artwork in each airline's usual colours, with the two-letter code and the real registration; no airline logos, mascots or wordmarks.*

| 文件 files | 机型 types | 来源 source | 授权 licence |
| --- | --- | --- | --- |
| `a320` `a320v` `a320vf` `a20n` `a20np` | A320（CFM56 / V2500 / V2500 老式翼尖 / neo LEAP-1A / neo PW1100G） | [legoboyvdlp/A320-family](https://github.com/legoboyvdlp/A320-family) © Josh Davidson, Jonathan Redpath, merspieler, Matthew Maring, Thorsten Herrmann, Semir Gebran | GPL-2.0 |
| `a321` `a321v` `a321f` `a321vf` `a21n` `a21np` | A321：由 A320 加长机身（前 8 框、后 5 框） | 同上 same | GPL-2.0 |
| `c919` | C919：机头和整个机身重新放样（三张真机照片 ＋ 中国商飞手册）；机翼、发动机、翼身整流罩由 A320neo 改，位置按手册 | 同上 same | GPL-2.0 |
| `b738` `b738s` | 737-800（融合式小翼 / 上下分叉的弯刀小翼）；机翼平面、平尾翼展 14.35 米和 MAX 同一套图纸 | [YV3399/737-800YV](https://github.com/YV3399/737-800YV)（作者见其 THANKS） | GPL-2.0 |
| `b737` | 737-700：由 737-800 缩短机身 | 同上 same | GPL-2.0 |
| `b38m` `b39m` | 737 MAX 8 / 9：737-800 机身，MAX 9 加长，换 LEAP 发动机；小翼、机翼平面、发动机位置和平尾按波音的图纸 | 同上 same ＋ A320-family 的 LEAP 短舱 | GPL-2.0 |
| `b772` `b77w` | 777-200 / 777-300ER | [franck-vmd/Boeing-777-Flightgear](https://github.com/franck-vmd/Boeing-777-Flightgear) | GPL-2.0 |
| `b788` `b789` | 787-8 / 787-9 | [IskenderWang/787-family](https://github.com/IskenderWang/787-family)（作者见其 Authors.md） | GPL-2.0 |
| `a332` `a333` | A330-200 / A330-300（Trent 700） | [JMaverick16/Airbus_A330](https://github.com/JMaverick16/Airbus_A330) | GPL-2.0 |
| `a359` | A350-900 | [FGMEMBERS/A350XWB](https://github.com/FGMEMBERS/A350XWB)（Sbyx, Jormappapa 等） | GPL-2.0+ |

这些文件按 GPL-2.0 发布，全文见 `LICENSE-GPL-2.0.txt`；原始可编辑模型（AC3D 格式）在上面的仓库里，转换脚本在本仓库 `tools/models/`（`make.py` 生成外形，`tips.py` 做翼尖，`tex.py` 处理贴图，`thumbs.py` 画缩略图）。

**翼尖**：737、737 MAX、C919、A330、777、787 的翼尖由 `tips.py` 重新做过——在机翼外段取真实剖面，沿一条弯曲的脊线放样成小翼或后掠翼尖，再接回原机翼；A320 系列和 A350 用原模型自带的翼尖。每架飞机用哪一种，按它的注册号查到的照片或机队资料来定；

**737 MAX 和 C919 的外形数据**（2026-12-29 从厂家公开的图纸上量，数字写在 `tips.py` 和 `make.py` 的 `official()` 里，和三视图叠图核对过）：

- 737 MAX：波音 [737 MAX Airplane Characteristics for Airport Planning, D6-38A004 Rev K](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737MAX_RevK.pdf)（2025-07），第 2-10 页三视图、第 2-14 页离地高度。翼展 35.92 米，小翼总高 2.92 米，图纸精度 ±15 厘米。
- C919：中国商飞 [C919 用于机场计划的飞机特性手册, C919-SVV19-50009-00](http://www.comac.cc/fujian/c919acap_cn.pdf)，02-02 总体尺寸（2025-10-17 版）、02-03 离地高度。翼展 35.80 米，机长 38.90 米，翼梢小翼离地 5.32～5.49 米。
- 图纸上没有的（翼型厚度、弯折处的半径）按相邻的机翼剖面过渡。
- 737 MAX 发动机喷口的锯齿：同一份波音手册的侧视图，一侧 9 个齿。

**驾驶舱窗**（2027-01-02 重做，脚本 `nosemap.py`）：每种机型的玻璃和窗框轮廓从上面各自的开源模型里取出来，做成一张“离玻璃边多远”的图（`hd/nose/*.webp`），网页按它画玻璃、密封条、窗框，玻璃后面按视线算出遮光板、座椅和后墙。A320 / A330 / 737 / 777 是六块，787 和 C919 是四块，A350 是黑色面罩里的六块。雷达罩接缝的位置照真机照片量。

**C919 的机头和机身**（`tools/models/c919/`）：三张真机照片先按手册里的尺寸（机长 38.90 米、发动机、尾翼、起落架的位置）求出拍摄角度，再联合求解机头外形和每个窗角、舱门、探头的三维位置；轮廓误差平均约 1～2 厘米，和手册正视图里的窗角相差 5～9 厘米。机尾上下轮廓、舷窗、应急出口、后舱门照手册侧视图。照片只用来测量，没有放进网站：Wikimedia Commons 的 *B-658M - COMAC Express - COMAC C919 - MSN 00017 - VGHS*、*China Eastern Airlines COMAC C919 Airplane B-919A*、*20260614 COMAC C919-100ER of Air China (B-919Z) taxiing at HKG*。

*These files are distributed under GPL-2.0 (full text in `LICENSE-GPL-2.0.txt`). The original editable AC3D models are in the repositories above; the conversion scripts are in `tools/models/`. Cockpit window outlines were extracted from each source model by `nosemap.py`; the C919 nose and fuselage were re-lofted from three photographs of real aircraft (used for measurement only) and COMAC’s manual (`c919/`). Wingtip devices of the 737, 737 MAX, C919, A330, 777 and 787 were re-lofted by `tips.py`; the 737 MAX and C919 shapes (winglets, wing planform, engine and tail positions) were measured from Boeing’s D6-38A004 Rev K and COMAC’s C919-SVV19-50009-00 and checked by overlaying the model on the published three-view drawings.*

格式 format：`SFM2` + uint32 头长度 + JSON 头 + int16 位置×3 + int8 法线×3 + uint8 部件号 + uint16 贴图坐标×2 + int16 涂装坐标×2 + uint8 环境遮蔽 + uint16/uint32 三角形索引，gzip 压缩。
