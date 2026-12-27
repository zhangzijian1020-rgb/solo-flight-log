# 机型模型 · Aircraft models

回放时飞机用的 3D 模型。每个 `*.bin.gz` 是一个机型，由下面这些 FlightGear 开源模型整理而来：只保留外形（机身、机翼、尾翼、发动机、小翼、驾驶舱玻璃），去掉起落架、座舱内饰和灯光，统一成米制坐标，必要时减面。涂装（原创配色，不含任何航司标志）、窗户、舱门、注册号都是网页在显卡里实时画上去的，不是这些模型自带的贴图。

The 3D aircraft used during replay. Each `*.bin.gz` is one type, converted from the FlightGear models listed below: exterior only (fuselage, wings, tail, engines, winglets, cockpit glass), landing gear / interior / lights removed, rescaled to metres and simplified where needed. Liveries (original colour schemes, no airline logos), windows, doors and registrations are painted at runtime by the page's shader, not taken from the original textures.

| 文件 file | 机型 type | 来源 source | 授权 licence |
| --- | --- | --- | --- |
| `a320.bin.gz` | Airbus A320 (CFM56) | [FGMEMBERS/A320-family](https://github.com/FGMEMBERS/A320-family) | GPL-2.0 |
| `a321.bin.gz` | Airbus A321 (CFM56) | [FGMEMBERS/A320-family](https://github.com/FGMEMBERS/A320-family) | GPL-2.0 |
| `a21n.bin.gz` | Airbus A321neo（A321 机体，放大短舱，加鲨鳍小翼） | [FGMEMBERS/A320-family](https://github.com/FGMEMBERS/A320-family) | GPL-2.0 |
| `b738.bin.gz` | Boeing 737-800 | [FGMEMBERS/737-800](https://github.com/FGMEMBERS/737-800) | GPL-2.0 |
| `b772.bin.gz` | Boeing 777-200 | [FGMEMBERS/777](https://github.com/FGMEMBERS/777)（Syd Adams 等） | GPL-2.0（FlightGear 飞机） |
| `b77w.bin.gz` | Boeing 777-300ER | [FGMEMBERS/777](https://github.com/FGMEMBERS/777)（Syd Adams 等） | GPL-2.0（FlightGear 飞机） |
| `b788.bin.gz` | Boeing 787-8 | [FGMEMBERS/787-8](https://github.com/FGMEMBERS/787-8)（Omega95 等，见其 Authors.txt） | GPL-2.0 |
| `b789.bin.gz` | Boeing 787-9 | [FGMEMBERS/787-9](https://github.com/FGMEMBERS/787-9)（J. Redpath、MSA-S23 等） | GPL-2.0 |
| `a333.bin.gz` | Airbus A330-300 | [FGMEMBERS/A330-300-Prestes](https://github.com/FGMEMBERS/A330-300-Prestes)（Prestes Hangar） | GPL-3.0 |
| `a359.bin.gz` | Airbus A350-900 | [FGMEMBERS/A350XWB](https://github.com/FGMEMBERS/A350XWB) | GPL-2.0 |

这些模型文件按各自的 GPL 授权发布（全文见 `LICENSE-GPL-2.0.txt`、`LICENSE-GPL-3.0.txt`）；原始可编辑的模型（AC3D 格式）在上面的仓库里。转换方法：解析 AC3D 文件、按部件名分类、按 FlightGear 模型 XML 里的偏移组装、量化成 16 位整数后 gzip 压缩。

These model files are distributed under their respective GPL licences (full texts in `LICENSE-GPL-2.0.txt` and `LICENSE-GPL-3.0.txt`). The original editable models (AC3D) are in the repositories above. Conversion: parse AC3D, classify parts by object name, assemble with the offsets from the FlightGear model XML, quantise to 16-bit integers and gzip.

格式 format：`SFM1` + uint32 头长度 + JSON 头 + int16 位置×3 + uint8 部件号 + int16 涂装坐标×2 + uint16/uint32 三角形索引。
