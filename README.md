# 独行航迹 · Solo Flight Log

一个人飞过的航线、城市和照片，放在写实的 3D 地球上重放。

- **地球**：CesiumJS。远看是谷歌卫星图加实时昼夜，夜里的一面是 VIIRS 城市灯光；拉近到约 40 公里以内，换成谷歌写实 3D 城市（Photorealistic 3D Tiles），城市面板里的“飞进 3D 实景”会直接飞到城市上空。
- **没有令牌或连不上 Cesium ion 时**：自动改用公开地图——卫星图是 Sentinel-2 无云拼图（10 米分辨率），地形图是 OpenTopoMap 等高线图，夜间 / 航图样式拉近后是 OpenStreetMap 街道级地图（夜间样式做成深色），再加 AWS 公开高程数据做的 3D 山地；这些也连不上时（例如在中国大陆）就用网站自带的 NASA 卫星图和高清图块。其他功能都照常。
- **回放的飞机**：按每班的机型用真实外形的 3D 模型（A320 / A321 / A321neo / 737 / 777 / 787 / A330 / A350），刷上航司配色（原创近似配色，不含标志）、尾翼两字代码和这架飞机的注册号；C919 和没填机型的航班用简化模型。
- **太阳系**：3D 地球拉到最远以后继续往外滚动（或点左下角“太阳系”），就飞出地球看到太阳和八大行星。行星位置按真实轨道实时计算，可以拖动、缩放、点星球看资料，点“回到地球”飞回来。
- 飞行日志、护照、相册、奖章墙、登机牌、回放和“生成视频”都在同一个页面里。

## 文件

| 路径 | 内容 |
| --- | --- |
| `index.html` | 整个网站（页面、样式、脚本） |
| `config.js` | 网站设置：Cesium ion 令牌、是否只读 |
| `data/flights.js` | 航班、城市、航司、日志本、里程碑，改这个文件就能改航迹 |
| `data/gallery.js` | 每个城市的精选照片（城市、说明、拍摄日期、宽高比） |
| `gallery/` | 照片：`编号.webp` 是大图，`编号_t.webp` 是缩略图 |
| `tex/`、`hd/` | 本地地图贴图（没有 Cesium ion 时用） |
| `sol/` | 太阳系的行星贴图 |
| `tools/models/` | 把 FlightGear 模型转成 `models/*.bin.gz` 的脚本（Python） |
| `models/` | 回放时的机型模型（A320 / A321 / A321neo / 737-800 / 777-200 / 777-300ER / 787-8 / 787-9 / A330-300 / A350-900，由 FlightGear 开源模型整理，GPL，见 `models/README.md`）；涂装、窗户、注册号在网页里实时画 |
| `cesium/` | CesiumJS 1.148（Apache-2.0） |
| `lib/` | d3、topojson、three.js |

## 第一次上线

1. **Cesium ion 令牌**：在 <https://ion.cesium.com/tokens> 点 *Create token*：
   - 名称随意，例如 `solo-flight-log`；
   - 权限保留默认的 `assets:read`；
   - **Allowed URLs** 填网站的地址（例如 `https://zhangzijian1020-rgb.github.io`，以后绑了自己的域名再加上），本地预览可以加 `http://localhost:8080`；
   - 把生成的令牌粘到 `config.js` 的 `cesiumIonToken: ""` 引号里。
   令牌会出现在网页源代码里，这是正常的，限制了网址以后别人拿去也用不了。
2. **GitHub Pages**：仓库 *Settings → Pages*，Source 选 *Deploy from a branch*，分支 `main`，目录 `/ (root)`，保存。一两分钟后网址会出现在同一页。
   免费账号的 Pages 需要仓库是公开的（GitHub Pro / 学生包可以用私有仓库）。
3. **自己的域名**（可选）：在 *Settings → Pages → Custom domain* 填域名，按提示在域名服务商那里加一条 CNAME 记录；记得把新域名加进 Cesium 令牌的 Allowed URLs。

## 本地预览

```bash
python3 -m http.server 8080
# 打开 http://localhost:8080
```

直接双击 `index.html` 打不开地球（浏览器不允许本地文件加载 Cesium 的 worker），要用上面的方式。

## 编辑模式

公开网站是只读的。在网址后面加 `?edit`（例如 `http://localhost:8080/?edit`）就是编辑模式：可以给城市加照片、写笔记、新增航班，内容存在这台电脑的浏览器里，能导出备份或导出新的数据文件，再放回 `data/` 提交。

## 来源与授权

- 卫星图、地名、写实 3D 城市：Google（经 Cesium ion，个人非商业使用）。页面右下角的来源标注请保留。
- 世界地形：Cesium World Terrain。
- 没有令牌时的公开地图：Sentinel-2 cloudless 2024 © EOX IT Services GmbH（含 Copernicus Sentinel 数据，CC BY-NC-SA 4.0）；地图数据和街道图 © OpenStreetMap 贡献者（ODbL，按 OSM 瓦片使用政策少量使用）；© OpenTopoMap（CC-BY-SA）；高程：Terrain Tiles（Mapzen / AWS Open Data，含 SRTM 等公开数据）。
- 本地贴图：NASA Blue Marble、NASA VIIRS（GIBS），Natural Earth。
- 太阳系：行星贴图来自 NASA（[NASA-3D-Resources](https://github.com/nasa/NASA-3D-Resources)，公有领域），水星、天王星、太阳和土星环是程序生成的；行星位置按 JPL「Approximate Positions of the Planets」的轨道根数计算；卫星数量是 2026 年的公开统计，以后还会变。
- 机型模型：FlightGear 开源飞机模型（GPL-2.0 / GPL-3.0），作者和出处见 `models/README.md`；航司配色是原创的近似配色，不含任何航司标志。
- CesiumJS：Apache License 2.0，见 `cesium/LICENSE-Cesium.md`。
- 照片和文字：© 张子健，保留所有权利。
