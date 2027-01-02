# 独行航迹 · Solo Flight Log

一个人飞过的航线、城市和照片，放在写实的 3D 地球上重放。

- **开场**：第一次打开先看到一扇关着的舷窗，把遮光板推上去，外面是地球，航线按日期一条条亮起来。只放一次；点左上角的标题可以再看。
- **九十秒看完**：从全部航班里挑十三班，用当时写在日志上的原话当字幕（`index.html` 里的 `HL_D`，改这张表就能换）。
- **坐回我的座位**：每一班都能从当时的座位往窗外看，尽量照真实的来：
  - 位置、航向、高度、坡度：飞机当时自己发出来的记录。55 班里有 52 班找到了记录，一般是起飞和降落前后那一段；内陆和海上收不到信号的地方，按前后的记录、公布的航路和当天的高空风补上。窗边的小字会说明此刻的位置是记录到的还是补上的。
  - 云：哪里有云、多高、多厚，照当天的卫星云图、大气资料和机场的天气报告；云团细处的样子是画出来的。
  - 太阳、月亮、星光：按当时的日期、时间和位置推算。
  - 夜里的灯：起降机场周围一百公里是真实的街道，半路上按 NASA 500 米一格的夜光图；每盏灯是白是黄没有记录，是随意分的。
  - 座位：照这一型的座位图和厂家公布的舱门位置，前后可能差一两排。机翼就是机库里的那架飞机。
- **驾驶舱**：2025 年夏天在日志上问过“能不能看看驾驶舱”的四班（CX958、CX963、CX376、CX303），坐进去以后可以走到驾驶舱。CX958 和 CX376 是 A330，另外两班是 A321neo，座舱都是开源模型，用 Blender 渲染成能转着看的全景。屏幕上的速度、高度、航向、风、气温跟着飞机当时的记录和当天的气象资料走；推力、油耗、转速是照这些算出来的；没有记录也算不出来的（机油、振动、油量、客舱气压）照空客的规矩显示 XX。飞行途中乘客其实进不去，这一段是想象。点一块屏幕可以凑近看，也可以坐到机长的位置。
- **存成图片**：在座位上或驾驶舱里点一下，把眼前这一幕存成一张带航班、座位和当时写的话的图。
- **猜猜这是哪**：五张自己拍的照片，在地球上点出拍摄地。猜完可以把链接发给朋友，让他猜同样五张，最后比分数。
- **分享**：每一班有自己的网址 `f/航班-日期/`，带窗外的预览图。`watch/`（九十秒）、`windows/`（五十五扇窗）、`cockpit/`（驾驶舱）、`guess/`（猜地点）四个网址直接打开那一项，发出去也各有预览图。
- **地球**：CesiumJS。远看是谷歌卫星图加实时昼夜，夜里的一面是 VIIRS 城市灯光；拉近到约 40 公里以内，换成谷歌写实 3D 城市（Photorealistic 3D Tiles），城市面板里的“飞进 3D 实景”会直接飞到城市上空。
- **没有令牌或连不上 Cesium ion 时**：自动改用公开地图——卫星图是 Sentinel-2 无云拼图（10 米分辨率），地形图是 OpenTopoMap 等高线图，夜间 / 航图样式拉近后是 OpenStreetMap 街道级地图（夜间样式做成深色），再加 AWS 公开高程数据做的 3D 山地；这些也连不上时（例如在中国大陆）就用网站自带的 NASA 卫星图和高清图块。其他功能都照常。
- **回放的飞机**：按每班的机型和注册号用真实外形的高清 3D 模型（A320 系列、737、777、787、A330、A350、C919，共 22 种构型，分得清 neo / ceo、不同发动机、鲨鳍小翼和老式翼尖），带舷窗、舱门、面板线和会转的风扇；涂装是原创图案（不含航司标志），加两字代码和这架飞机的注册号。
- **机库**：坐过的每一架飞机都能放大、转着看（左侧菜单“机库”，或在航班卡片、回放时点飞机）。
- **太阳系**：3D 地球拉到最远以后继续往外滚动（或点左下角“太阳系”），就飞出地球看到太阳和八大行星。行星位置按真实轨道实时计算，可以拖动、缩放、点星球看资料，点“回到地球”飞回来。
- 飞行日志、护照、相册、奖章墙、登机牌、回放和“生成视频”都在同一个页面里。

## 文件

| 路径 | 内容 |
| --- | --- |
| `index.html` | 整个网站（页面、样式、脚本） |
| `config.js` | 网站设置：Cesium ion 令牌、是否只读 |
| `data/flights.js` | 航班、城市、航司、日志本、里程碑，改这个文件就能改航迹 |
| `data/real/trk.js` | 每一班的真实航迹（时刻、位置、高度，以及这一点有没有记录），地球上的航线、回放、座位都用它 |
| `data/real/sky/` | 每一班沿途的云（卫星云图和沿航迹算好的云底、云顶、能见度） |
| `data/real/st/`、`data/real/night/` | 夜里起降的机场周围的真实街道、沿途的夜光图 |
| `data/real/CX*.json` | 四个驾驶舱屏幕上的数，每 8 秒一行 |
| `data/gallery.js` | 每个城市的精选照片（城市、说明、拍摄日期、宽高比） |
| `gallery/` | 照片：`编号.webp` 是大图，`编号_t.webp` 是缩略图 |
| `tex/`、`hd/` | 本地地图贴图（没有 Cesium ion 时用） |
| `sol/` | 太阳系的行星贴图 |
| `intro/`、`cabin/` | 舷窗和机舱壁的光照图（Blender 光线追踪）、五十五扇窗的小图 |
| `f/`、`share/` | 每一班的分享网页和预览图、首页封面 |
| `watch/` `windows/` `cockpit/` `guess/` | 四个功能的入口网页和预览图，由 `tools/cabin/share_pages.py` 的 `pages` 生成 |
| `tools/cabin/` | 渲染舷窗、生成分享网页和小图的脚本 |
| `tools/real/` | 取回并整理真实数据的脚本：航迹、天气、云图、街道、驾驶舱数据 |
| `tools/models/` | 把 FlightGear 模型转成 `models/hd/*` 的脚本（Python） |
| `models/` | 机型模型、细节贴图和每架飞机的缩略图（由 FlightGear 开源模型整理，GPL-2.0，见 `models/README.md`）；涂装和注册号在网页里实时画 |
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

## 加了新航班以后

航班写进 `data/flights.js` 就会出现在所有地方。分享用的预览图和“五十五扇窗”的小图要另外生成一次（不生成也能用，只是那扇窗的遮光板会一直关着）：

```bash
pip install playwright pillow numpy && playwright install chromium
python3 -m http.server 8080 &
python3 tools/cabin/share_pages.py http://127.0.0.1:8080/ . legs        # 只补没有的
python3 tools/cabin/windows.py f cabin/w windows.json                   # 再把 windows.json 的内容贴到 index.html 的 window.SFL_WIN=
```

新航班没有 `data/real/` 里的数据时，航线画成大圆，云是随机的，窗边的小字会照实说明。要补上真实数据，按 `tools/real/README.md` 里的顺序跑一遍。

## 来源与授权

- 航迹记录：[adsb.lol](https://www.adsb.lol/) 的公开存档（ODbL 1.0），由 `tools/real/` 整理成 `data/real/trk.js`，这个文件同样按 ODbL 提供。
- 航路和航路点：FlightGear 附带的公开导航数据（2012 年 8 月，GPL v3）。跑道：[OurAirports](https://ourairports.com/data/)（公有领域）。
- 云和高空气象：日本气象厅向日葵九号、美国海洋大气局 GOES-18 和全球拼图 GMGSI 的卫星云图，美国海洋大气局 GFS 大气资料（都取自 NOAA 的公开数据）。机场天气报告：爱荷华州立大学 IEM 存档。
- 夜里的街道：© OpenStreetMap 贡献者（ODbL 1.0），`data/real/st/` 同样按 ODbL 提供。夜光图：NASA 黑色大理石（GIBS）。

- 卫星图、地名、写实 3D 城市：Google（经 Cesium ion，个人非商业使用）。页面右下角的来源标注请保留。
- 世界地形：Cesium World Terrain。
- 没有令牌时的公开地图：Sentinel-2 cloudless 2024 © EOX IT Services GmbH（含 Copernicus Sentinel 数据，CC BY-NC-SA 4.0）；地图数据和街道图 © OpenStreetMap 贡献者（ODbL，按 OSM 瓦片使用政策少量使用）；© OpenTopoMap（CC-BY-SA）；高程：Terrain Tiles（Mapzen / AWS Open Data，含 SRTM 等公开数据）。
- 本地贴图：NASA Blue Marble、NASA VIIRS（GIBS），Natural Earth。
- 太阳系：行星贴图来自 NASA（[NASA-3D-Resources](https://github.com/nasa/NASA-3D-Resources)，公有领域），水星、天王星、太阳和土星环是程序生成的；行星位置按 JPL「Approximate Positions of the Planets」的轨道根数计算；卫星数量是 2026 年的公开统计，以后还会变。
- 机型模型：FlightGear 社区开源飞机模型（GPL-2.0），作者和出处见 `models/README.md`；航司涂装是本站原创图案，不含任何航司标志。
- 舷窗和机舱壁：自己按公开的窗户尺寸建模，用 Blender 渲染，不含任何航司标志。
- 驾驶舱：A321neo 用 [legoboyvdlp/A320-family](https://github.com/legoboyvdlp/A320-family)，A330 用 [jmaverick16/airbus_a330](https://github.com/jmaverick16/airbus_a330)（都是 GPL-2.0，作者见各自仓库），渲染脚本在 `tools/cabin/`；`cabin/pit*.webp`、`cabin/pil*.webp` 按同样的协议提供。
- 空客各型的舱门、座位位置：空客公开的《飞机特性》手册和各航司公布的座位图。
- 驾驶舱屏幕上的字体：[B612 Mono](https://github.com/polarsys/b612)，SIL Open Font License 1.1。
- CesiumJS：Apache License 2.0，见 `cesium/LICENSE-Cesium.md`。
- 照片和文字：© 张子健，保留所有权利。
