# 机型模型 · Aircraft models

`hd/*.bin.gz` 是机型外形，`hd/*.webp` 是面板线、舷窗、舱门等细节贴图，`hd/t/*.webp` 是每一架坐过的飞机的缩略图（用网站自己的渲染代码画的）。

都由下面这些 FlightGear 社区的开源模型整理而来：只保留外形，去掉起落架、座舱内饰、灯光和演示涂装，统一成米制坐标，凹多边形重新三角化，低面数的机身做曲面细分，每个顶点烘焙环境遮蔽。

**涂装是本站原创的**：按航司的常用颜色画的抽象图案，加上两字代码和这架飞机的注册号；不含任何航司标志、吉祥物或字标。

*Exterior shapes, detail textures (panel lines, windows, doors) and thumbnails for the aircraft shown on the site. Converted from the FlightGear community models below: exterior only, landing gear / interior / lights / demo liveries removed, rescaled to metres, re-triangulated, smoothed where the source was low-poly, ambient occlusion baked per vertex. Liveries are original abstract artwork in each airline's usual colours, with the two-letter code and the real registration; no airline logos, mascots or wordmarks.*

| 文件 files | 机型 types | 来源 source | 授权 licence |
| --- | --- | --- | --- |
| `a320` `a320v` `a320vf` `a20n` `a20np` | A320（CFM56 / V2500 / V2500 老式翼尖 / neo LEAP-1A / neo PW1100G） | [legoboyvdlp/A320-family](https://github.com/legoboyvdlp/A320-family) © Josh Davidson, Jonathan Redpath, merspieler, Matthew Maring, Thorsten Herrmann, Semir Gebran | GPL-2.0 |
| `a321` `a321v` `a321f` `a321vf` `a21n` `a21np` | A321：由 A320 加长机身（前 8 框、后 5 框） | 同上 same | GPL-2.0 |
| `c919` | C919：**近似**，由 A320 机身改（机长、翼尖、风挡、LEAP 发动机） | 同上 same | GPL-2.0 |
| `b738` `b738s` | 737-800（融合式小翼 / 上下分叉的弯刀小翼） | [YV3399/737-800YV](https://github.com/YV3399/737-800YV)（作者见其 THANKS） | GPL-2.0 |
| `b737` | 737-700：由 737-800 缩短机身 | 同上 same | GPL-2.0 |
| `b38m` `b39m` | 737 MAX 8 / 9：737-800 机身，MAX 9 加长，换 LEAP 发动机 | 同上 same ＋ A320-family 的 LEAP 短舱 | GPL-2.0 |
| `b772` `b77w` | 777-200 / 777-300ER | [franck-vmd/Boeing-777-Flightgear](https://github.com/franck-vmd/Boeing-777-Flightgear) | GPL-2.0 |
| `b788` `b789` | 787-8 / 787-9 | [IskenderWang/787-family](https://github.com/IskenderWang/787-family)（作者见其 Authors.md） | GPL-2.0 |
| `a332` `a333` | A330-200 / A330-300（Trent 700） | [JMaverick16/Airbus_A330](https://github.com/JMaverick16/Airbus_A330) | GPL-2.0 |
| `a359` | A350-900 | [FGMEMBERS/A350XWB](https://github.com/FGMEMBERS/A350XWB)（Sbyx, Jormappapa 等） | GPL-2.0+ |

这些文件按 GPL-2.0 发布，全文见 `LICENSE-GPL-2.0.txt`；原始可编辑模型（AC3D 格式）在上面的仓库里，转换脚本在本仓库 `tools/models/`（`make.py` 生成外形，`tips.py` 做翼尖，`tex.py` 处理贴图，`thumbs.py` 画缩略图）。

**翼尖**：737、737 MAX、C919、A330、777、787 的翼尖由 `tips.py` 重新做过——在机翼外段取真实剖面，沿一条弯曲的脊线放样成小翼或后掠翼尖，再接回原机翼；A320 系列和 A350 用原模型自带的翼尖。每架飞机用哪一种，按它的注册号查到的照片或机队资料来定；MAX 和 C919 的翼尖是近似。

*These files are distributed under GPL-2.0 (full text in `LICENSE-GPL-2.0.txt`). The original editable AC3D models are in the repositories above; the conversion scripts are in `tools/models/`. Wingtip devices of the 737, 737 MAX, C919, A330, 777 and 787 were re-lofted by `tips.py`; those of the MAX and C919 are approximations.*

格式 format：`SFM2` + uint32 头长度 + JSON 头 + int16 位置×3 + int8 法线×3 + uint8 部件号 + uint16 贴图坐标×2 + int16 涂装坐标×2 + uint8 环境遮蔽 + uint16/uint32 三角形索引，gzip 压缩。
