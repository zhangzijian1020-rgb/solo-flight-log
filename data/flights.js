/* ============================================================
   独行航迹 · 数据文件
   改这一个文件就能改网站里的航班、城市、航司和旅行章节。
   - trips：每个章节一组航班。每个航班一行：
       [日期, 航班号, 出发城市, 到达城市, 起飞, 计划飞行分钟, 机型, 注册号, 座位, 日志照片编号, {其他}]
     其他里可写 ap:[出发机场,到达机场]、via:经停城市、op:实际执飞航司代码、note:一句备注、
     rs:1（注册号日志上没写，是从航迹记录里查到的）或 rs:"日志上写的注册号"（和航迹记录里的不一样时）
   - cities：城市代码 → 名称、国家、经纬度、时区
   - logbook：日志本每一页手写内容的数字化（照片编号 → 内容）
   - milestones：里程碑徽章
   网站里“新增航班”添加的航班存在浏览器里；用“导出数据文件”可以把它们合并进这个文件。
   ============================================================ */
window.FLIGHT_DATA={
home:"HKG",
countries:{
  HK:{zh:"中国香港",en:"Hong Kong SAR",id:null,ink:"#8b2f5c"},
  CN:{zh:"中国",en:"China",id:"156",ink:"#a8322d"},
  SG:{zh:"新加坡",en:"Singapore",id:"702",ink:"#b0452a"},
  NZ:{zh:"新西兰",en:"New Zealand",id:"554",ink:"#2f6b4f"},
  AU:{zh:"澳大利亚",en:"Australia",id:"036",ink:"#8a5a1c"},
  GB:{zh:"英国",en:"United Kingdom",id:"826",ink:"#3b3f7a"},
  IT:{zh:"意大利",en:"Italy",id:"380",ink:"#2f6b4f"},
  HU:{zh:"匈牙利",en:"Hungary",id:"348",ink:"#a8322d"},
  IS:{zh:"冰岛",en:"Iceland",id:"352",ink:"#1f6f85"},
  MY:{zh:"马来西亚",en:"Malaysia",id:"458",ink:"#2b4a8b"},
  TH:{zh:"泰国",en:"Thailand",id:"764",ink:"#6a3d8f"},
  KE:{zh:"肯尼亚",en:"Kenya",id:"404",ink:"#5a5a1f"},
  QA:{zh:"卡塔尔",en:"Qatar",id:"634",ink:"#7a2441"},
  TR:{zh:"土耳其",en:"Türkiye",id:"792",ink:"#b0452a"},
  US:{zh:"美国",en:"United States",id:"840",ink:"#2b4a8b"}
},
cities:{
  HKG:{zh:"香港",en:"Hong Kong",c:"HK",lon:113.915,lat:22.308,tz:"Asia/Hong_Kong",pri:5},
  HGH:{zh:"杭州",en:"Hangzhou",c:"CN",lon:120.434,lat:30.229,tz:"Asia/Shanghai",pri:3},
  PVG:{zh:"上海",en:"Shanghai",c:"CN",lon:121.805,lat:31.143,tz:"Asia/Shanghai",pri:3},
  PEK:{zh:"北京",en:"Beijing",c:"CN",lon:116.597,lat:40.072,tz:"Asia/Shanghai",pri:2},
  HAK:{zh:"海口",en:"Haikou",c:"CN",lon:110.459,lat:19.935,tz:"Asia/Shanghai",pri:1},
  TYN:{zh:"太原",en:"Taiyuan",c:"CN",lon:112.428,lat:37.747,tz:"Asia/Shanghai",pri:1},
  SZX:{zh:"深圳",en:"Shenzhen",c:"CN",lon:113.811,lat:22.639,tz:"Asia/Shanghai",pri:0},
  HRB:{zh:"哈尔滨",en:"Harbin",c:"CN",lon:126.250,lat:45.623,tz:"Asia/Shanghai",pri:2},
  YIW:{zh:"义乌",en:"Yiwu",c:"CN",lon:120.032,lat:29.344,tz:"Asia/Shanghai",pri:0},
  CAN:{zh:"广州",en:"Guangzhou",c:"CN",lon:113.299,lat:23.392,tz:"Asia/Shanghai",pri:1},
  SIN:{zh:"新加坡",en:"Singapore",c:"SG",lon:103.994,lat:1.364,tz:"Asia/Singapore",pri:2},
  KUL:{zh:"吉隆坡",en:"Kuala Lumpur",c:"MY",lon:101.710,lat:2.745,tz:"Asia/Kuala_Lumpur",pri:2},
  BKK:{zh:"曼谷",en:"Bangkok",c:"TH",lon:100.747,lat:13.690,tz:"Asia/Bangkok",pri:2},
  AKL:{zh:"奥克兰",en:"Auckland",c:"NZ",lon:174.785,lat:-37.008,tz:"Pacific/Auckland",pri:2},
  CHC:{zh:"基督城",en:"Christchurch",c:"NZ",lon:172.532,lat:-43.489,tz:"Pacific/Auckland",pri:1},
  ZQN:{zh:"皇后镇",en:"Queenstown",c:"NZ",lon:168.739,lat:-45.021,tz:"Pacific/Auckland",pri:1},
  SYD:{zh:"悉尼",en:"Sydney",c:"AU",lon:151.177,lat:-33.946,tz:"Australia/Sydney",pri:0},
  LON:{zh:"伦敦",en:"London",c:"GB",lon:-0.454,lat:51.470,tz:"Europe/London",pri:2},
  ROM:{zh:"罗马",en:"Rome",c:"IT",lon:12.595,lat:41.799,tz:"Europe/Rome",pri:2},
  BUD:{zh:"布达佩斯",en:"Budapest",c:"HU",lon:19.256,lat:47.437,tz:"Europe/Budapest",pri:1},
  KEF:{zh:"雷克雅未克",en:"Reykjavík",c:"IS",lon:-22.606,lat:63.985,tz:"Atlantic/Reykjavik",pri:2},
  NBO:{zh:"内罗毕",en:"Nairobi",c:"KE",lon:36.928,lat:-1.319,tz:"Africa/Nairobi",pri:2},
  DOH:{zh:"多哈",en:"Doha",c:"QA",lon:51.608,lat:25.273,tz:"Asia/Qatar",pri:1},
  IST:{zh:"伊斯坦布尔",en:"Istanbul",c:"TR",lon:28.752,lat:41.275,tz:"Europe/Istanbul",pri:2},
  NAV:{zh:"卡帕多奇亚",en:"Nevşehir, Cappadocia",c:"TR",lon:34.534,lat:38.772,tz:"Europe/Istanbul",pri:1},
  SFO:{zh:"旧金山",en:"San Francisco",c:"US",lon:-122.379,lat:37.621,tz:"America/Los_Angeles",pri:2},
  LAX:{zh:"洛杉矶",en:"Los Angeles",c:"US",lon:-118.408,lat:33.942,tz:"America/Los_Angeles",pri:1},
  HNL:{zh:"檀香山",en:"Honolulu",c:"US",lon:-157.922,lat:21.318,tz:"Pacific/Honolulu",pri:2}
},
/* 航司颜色只是识别色，不是官方标志；手绘标志在每一页日志照片里 */
airlines:{
  CX:{zh:"国泰航空",c:"#00645a"}, CA:{zh:"中国国际航空",c:"#b3122a"}, MU:{zh:"东方航空",c:"#1f3e8c"},
  HU:{zh:"海南航空",c:"#a8202c"}, CZ:{zh:"南方航空",c:"#0f6aab"}, ZH:{zh:"深圳航空",c:"#a3151b"},
  "3U":{zh:"四川航空",c:"#b8141c"}, MF:{zh:"厦门航空",c:"#1b4ea0"}, UO:{zh:"香港快运",c:"#5f2a87"},
  NZ:{zh:"新西兰航空",c:"#16161a"}, FR:{zh:"瑞安航空",c:"#073590"}, RR:{zh:"Buzz（瑞安集团）",c:"#9a7a08"},
  W6:{zh:"威兹航空",c:"#b3006f"}, BA:{zh:"英国航空",c:"#24438f"}, KQ:{zh:"肯尼亚航空",c:"#a8121b"},
  QR:{zh:"卡塔尔航空",c:"#5c0632"}, TK:{zh:"土耳其航空",c:"#b8101f"}, UA:{zh:"美国联合航空",c:"#16367f"}
},
/* 来自纸质飞行日志（55 页，含 1 张机票）。时间为当地时间。
   [日期, 航班号, 出发城市, 到达城市, 起飞, 计划飞行分钟, 机型, 注册号, 座位, 日志照片编号, 其他]
   起飞时间为空表示日志里没写；“~” 表示按登机牌或航班时刻表推算的约数。 */
trips:[
  {y:2025,zh:"五月 · 杭州",legs:[
    ["2025-05-30","CX958","HKG","HGH","~07:40",112,"A330-300","B-LAP","70A","0234"],
    ["2025-06-02","CX965","HGH","HKG","~08:00",0,"A330-300","B-HLQ","71G","0235"]]},
  {y:2025,zh:"夏 · 北京",legs:[
    ["2025-06-21","CA110","HKG","PEK","~17:45",210,"A321-200","B-6363","28A","0236",{note:"第一次乘坐国航。"}],
    ["2025-07-02","CA111","PEK","HKG","~09:30",185,"A330-300","B-8386","56E","0237",{rs:1,note:"去北京看在那里读大学的初中同学，和他见了面。"}]]},
  {y:2025,zh:"夏 · 杭州上海",legs:[
    ["2025-07-10","CX958","HKG","HGH","~07:40",115,"A321neo","B-HPD","30K","0238"],
    ["2025-07-16","CX963","HGH","HKG","~19:35",106,"A321","B-HPH","63K","0239"],
    ["2025-07-23","MU722","HKG","PVG","~12:05",155,"C919","B-658U","39C","0241",{rs:1,ap:["HKG","SHA"],note:"第一次坐国产 C919。"}]]},
  {y:2025,zh:"八月 · 海口",legs:[
    ["2025-08-06","HU7056","HGH","HAK","~19:45",140,"B737","B-1390","49K","0242"],
    ["2025-08-07","HU705","HAK","HKG","~07:35",60,"B737","B-1783","49A","0243"],
    ["2025-08-08","CX376","HKG","PVG","10:15",131,"A330-300","B-LAL","71A","0244"],
    ["2025-08-20","CX303","PVG","HKG","~07:25",122,"A321neo","B-HPI","64A","0245"]]},
  {y:2025,zh:"年末 · 太原",legs:[
    ["2025-12-25","CZ6547","SZX","HGH","~18:35",92,"A320","B-1696","5K","0246"],
    ["2025-12-29","MU5236","HGH","TYN","~12:30",181,"B737","B-5258","34L","0247"],
    ["2025-12-30","MU6085","TYN","HKG","~08:30",168,"B737","B-206S","33L","0248"]]},
  {y:2026,zh:"一月 · 哈尔滨",legs:[
    ["2026-01-05","ZH9881","SZX","HGH","~07:10",135,"A330","B-303N","10K","0249"],
    ["2026-01-08","3U3157","HGH","HRB","~15:55",170,"A320","B-32KW","42K","0250"],
    ["2026-01-12","MF8814","HRB","HGH","~06:30",215,"B737","B-5529","45L","0251"],
    ["2026-01-12","CX961","HGH","HKG","~15:45",117,"A330-300","B-LBA","44K","0252"]]},
  {y:2026,zh:"一月 · 新加坡",legs:[
    ["2026-01-15","CX791","HKG","SIN","12:50",240,"A350-900","B-LRT","48K","0253"],
    ["2026-01-19","CX734","SIN","HKG","16:45",199,"A350-900","B-LRP","71K","0254",{note:"大约五天的独自旅行。"}]]},
  {y:2026,zh:"二月 · 春节",legs:[
    ["2026-02-15","CA1734","SZX","HGH","~18:45",90,"A321","B-1638","2A","0255",{note:"春节前最后一班。"}],
    ["2026-02-23","UO213","YIW","HKG","~16:20",114,"A320-200","B-LCH","7A","0257",{note:"义乌—香港新开的航线，第一次坐。"}]]},
  {y:2026,zh:"三月 · 新西兰",legs:[
    ["2026-03-18","MU726","HKG","PVG","~07:30",170,"A321","B-6642","47J","0258",{note:"第一次在香港走舷梯登机。"}],
    ["2026-03-18","CX369","PVG","HKG","17:30",135,"A330-300","B-LBD","64K","0259"],
    ["2026-03-18","CX113","HKG","AKL","21:35",626,"A350-900","B-LRI","43K","0260"],
    ["2026-03-21","NZ515","AKL","CHC","~06:05",85,"A320","ZK-OXF","24B","0262",{note:"第一次坐新西兰航空。"}],
    ["2026-03-21","NZ651","CHC","ZQN","~11:30",60,"A320","ZK-OXH","13F","0263"],
    ["2026-03-22","NZ628","ZQN","AKL","~20:30",110,"A321neo","ZK-OYB","1D","0264",{rs:1,note:"这一班没有写进日志，信息来自机票。"}],
    ["2026-03-23","MU712","AKL","HGH","~11:30",0,"A330-200","B-5908","35L","0265",{via:"SYD",note:"经停悉尼。"}],
    ["2026-03-24","CX965","HGH","HKG","08:00",115,"A330-300","B-HLM","41A","0266"]]},
  {y:2026,zh:"五月 · 欧洲与冰岛",legs:[
    ["2026-05-07","MU502","HKG","PVG","12:50",125,"A321","B-32KC","60A","0267"],
    ["2026-05-08","MU551","PVG","LON","13:15",745,"B777-300ER","B-2023","72J","0268",{ap:["PVG","LHR"]}],
    ["2026-05-09","FR2672","LON","ROM","~17:50",130,"B737-800","9H-QBN","25E","0269",{ap:["STN","CIA"],note:"因为巴士晚点错过了原定航班，改乘这一班。第一次坐瑞安。"}],
    ["2026-05-14","FR6516","ROM","BUD","08:05",100,"B737-8200","SP-RZC","19E","0270",{rs:"SP-RZL",ap:["CIA","BUD"],op:"RR"}],
    ["2026-05-14","W62427","BUD","KEF","15:25",257,"A321","HA-LDF","10D","0271"],
    ["2026-05-17","BA801","KEF","LON","10:20",160,"A321neo","G-TNEJ","37E","0272",{rs:1,ap:["KEF","LHR"]}],
    ["2026-05-19","MU202","LON","PVG","11:35",620,"B787-9","B-227T","72B","0273",{ap:["LGW","PVG"],note:"12 天、五个国家的欧洲独行结束；第一次坐 787。"}],
    ["2026-05-20","MU509","PVG","HKG","12:55",131,"A320","B-303F","48L","0274"]]},
  {y:2026,zh:"七月 · 吉隆坡",legs:[
    ["2026-07-02","CX723","HKG","KUL","08:10",200,"A330-300","B-HLS","63A","0275"],
    ["2026-07-05","CX724","KUL","HKG","17:40",260,"A330-300","B-LAQ","67G","0276"]]},
  {y:2026,zh:"八月 · 曼谷",legs:[
    ["2026-08-05","CX717","HKG","BKK","09:00",125,"A321","B-HPS","56A","0277"],
    ["2026-08-08","CX704","BKK","HKG","19:40",204,"A321neo","B-HPD","36A","0278"]]},
  {y:2026,zh:"八月 · 肯尼亚",legs:[
    ["2026-08-20","KQ887","CAN","NBO","23:55",678,"B787-8","5Y-KZH","11H","0279",{rs:1,via:"BKK"}],
    ["2026-09-04","KQ886","NBO","CAN","23:59",735,"B787-8","5Y-KZE","34J","0280",{via:"BKK",note:"机场罢工，原定回程飞不了，在机场滞留了三天。"}]]},
  {y:2026,zh:"九月 · 土耳其",legs:[
    ["2026-09-13","QR815","HKG","DOH","01:25",456,"B777-300ER","A7-BOA","69A","0281"],
    ["2026-09-13","QR245","DOH","IST","14:15",218,"B787-8","A7-BCJ","19K","0282"],
    ["2026-09-16","TK2000","IST","NAV","06:20",80,"A321-200","TC-JMP","33F","0283"],
    ["2026-09-18","TK2001","NAV","IST","08:30",60,"A321","TC-LBC","23A","0284"],
    ["2026-09-18","QR240","IST","DOH","13:45",212,"B777-300ER","A7-BAM","33K","0285"],
    ["2026-09-19","QR816","DOH","HKG","08:30",470,"B777-300ER","A7-BOA","67K","0286"]]},
  {y:2026,zh:"十月 · 加州与夏威夷",legs:[
    ["2026-09-29","UA878","HKG","SFO","22:30",717,"B777-300ER","N2332U","55L","0287",{note:"第一次去美国，也是第一次坐美联航。"}],
    ["2026-10-03","UA2610","SFO","LAX","13:50",99,"B737","N17596","15A","0288"],
    ["2026-10-05","UA1170","LAX","HNL","17:20",337,"B777-200","N769UA","51A","0289"],
    ["2026-10-08","UA1346","HNL","SFO","22:05",298,"B777-300ER","N2644U","46C","0290",{rs:1}],
    ["2026-10-09","UA869","SFO","HKG","13:25",860,"B777-300ER","N2136U","50B","0291"]]}
],
quotes:{"0": "0234", "1": "0237", "2": "0239", "3": "0243", "4": "0247", "5": "0251", "6": "0254", "7": "0257", "8": "0263", "9": "0273", "10": "0276", "11": "0278", "12": "0280", "13": "0283", "14": "0291"},
milestones:[
{
"id": "first-log",
"fl": "CX958",
"date": "2025-05-30",
"badge": "FIRST LOG ENTRY",
"icon": "book",
"t": {
"zh-CN": "日志的第一页",
"zh-TW": "日誌的第一頁",
"en": "The first page of the logbook",
"es": "La primera página de la bitácora",
"fr": "La première page du carnet",
"de": "Die erste Seite des Logbuchs",
"pt": "A primeira página do diário",
"ru": "Первая страница журнала",
"ja": "ログ帳の最初のページ",
"ko": "비행 일지의 첫 페이지"
}
},
{
"id": "first-c919",
"fl": "MU722",
"date": "2025-07-23",
"badge": "FIRST C919",
"icon": "plane",
"t": {
"zh-CN": "第一次坐国产 C919",
"zh-TW": "第一次搭國產 C919",
"en": "First ride on the Chinese-built C919",
"es": "Primer vuelo en el C919 chino",
"fr": "Premier vol en C919 chinois",
"de": "Erster Flug mit der chinesischen C919",
"pt": "Primeiro voo no C919 chinês",
"ru": "Первый полёт на китайском C919",
"ja": "国産機 C919 に初搭乗",
"ko": "중국산 C919 첫 탑승"
}
},
{
"id": "solo-abroad",
"fl": "CX791",
"date": "2026-01-15",
"badge": "FIRST SOLO TRIP ABROAD",
"icon": "compass",
"t": {
"zh-CN": "第一次独自出国旅行",
"zh-TW": "第一次獨自出國旅行",
"en": "First solo trip abroad",
"es": "Primer viaje solo al extranjero",
"fr": "Premier voyage seul à l'étranger",
"de": "Erste Solo-Reise ins Ausland",
"pt": "Primeira viagem solo ao exterior",
"ru": "Первая самостоятельная поездка за границу",
"ja": "初めての海外ひとり旅",
"ko": "첫 해외 나홀로 여행"
}
},
{
"id": "first-stairs",
"fl": "MU726",
"date": "2026-03-18",
"badge": "FIRST STAIRS AT HKG",
"icon": "stairs",
"t": {
"zh-CN": "第一次在香港走舷梯登机",
"zh-TW": "第一次在香港走舷梯登機",
"en": "First time boarding by stairs in Hong Kong",
"es": "Primera vez embarcando por escalerilla en Hong Kong",
"fr": "Premier embarquement par la passerelle à Hong Kong",
"de": "Erstes Einsteigen über die Treppe in Hongkong",
"pt": "Primeiro embarque pela escada em Hong Kong",
"ru": "Впервые посадка по трапу в Гонконге",
"ja": "香港で初めてタラップ搭乗",
"ko": "홍콩에서 처음 계단으로 탑승"
}
},
{
"id": "first-longhaul",
"fl": "CX113",
"date": "2026-03-18",
"badge": "FIRST 10-HOUR FLIGHT",
"icon": "clock",
"t": {
"zh-CN": "第一次飞超过 10 小时",
"zh-TW": "第一次飛超過 10 小時",
"en": "First flight longer than 10 hours",
"es": "Primer vuelo de más de 10 horas",
"fr": "Premier vol de plus de 10 heures",
"de": "Erster Flug über 10 Stunden",
"pt": "Primeiro voo com mais de 10 horas",
"ru": "Первый перелёт дольше 10 часов",
"ja": "初めての10時間超えフライト",
"ko": "첫 10시간 이상 비행"
}
},
{
"id": "first-stopover",
"fl": "MU712",
"date": "2026-03-23",
"badge": "FIRST STOPOVER",
"icon": "pin",
"t": {
"zh-CN": "第一次经停航班",
"zh-TW": "第一次經停航班",
"en": "First flight with a stopover",
"es": "Primer vuelo con escala",
"fr": "Premier vol avec escale",
"de": "Erster Flug mit Zwischenstopp",
"pt": "Primeiro voo com escala",
"ru": "Первый рейс с промежуточной посадкой",
"ja": "初めての経由便",
"ko": "첫 경유 항공편"
}
},
{
"id": "missed",
"fl": "FR2672",
"date": "2026-05-09",
"badge": "MISSED A FLIGHT",
"icon": "bus",
"t": {
"zh-CN": "巴士晚点，错过航班",
"zh-TW": "巴士誤點，錯過航班",
"en": "The bus was late — missed the flight",
"es": "El autobús llegó tarde y perdí el vuelo",
"fr": "Bus en retard, vol manqué",
"de": "Bus zu spät – Flug verpasst",
"pt": "O ônibus atrasou e perdi o voo",
"ru": "Автобус опоздал — рейс упущен",
"ja": "バスが遅れて乗り遅れ",
"ko": "버스가 늦어 비행기를 놓침"
}
},
{
"id": "first-iceland",
"fl": "W62427",
"date": "2026-05-14",
"badge": "FIRST ICELAND",
"icon": "snow",
"t": {
"zh-CN": "第一次去冰岛",
"zh-TW": "第一次去冰島",
"en": "First time in Iceland",
"es": "Primera vez en Islandia",
"fr": "Première fois en Islande",
"de": "Zum ersten Mal in Island",
"pt": "Primeira vez na Islândia",
"ru": "Впервые в Исландии",
"ja": "初めてのアイスランド",
"ko": "첫 아이슬란드"
}
},
{
"id": "first-787",
"fl": "MU202",
"date": "2026-05-19",
"badge": "FIRST 787",
"icon": "plane",
"t": {
"zh-CN": "第一次坐 787",
"zh-TW": "第一次搭 787",
"en": "First Boeing 787",
"es": "Primer Boeing 787",
"fr": "Premier Boeing 787",
"de": "Erste Boeing 787",
"pt": "Primeiro Boeing 787",
"ru": "Первый Boeing 787",
"ja": "初めての 787",
"ko": "첫 보잉 787"
}
},
{
"id": "first-africa",
"fl": "KQ887",
"date": "2026-08-20",
"badge": "FIRST AFRICA",
"icon": "globe",
"t": {
"zh-CN": "第一次去非洲",
"zh-TW": "第一次去非洲",
"en": "First time in Africa",
"es": "Primera vez en África",
"fr": "Première fois en Afrique",
"de": "Zum ersten Mal in Afrika",
"pt": "Primeira vez na África",
"ru": "Впервые в Африке",
"ja": "初めてのアフリカ",
"ko": "첫 아프리카"
}
},
{
"id": "stranded",
"fl": "KQ886",
"date": "2026-09-04",
"badge": "STRANDED 3 DAYS",
"icon": "alert",
"t": {
"zh-CN": "机场罢工，滞留三天",
"zh-TW": "機場罷工，滯留三天",
"en": "Airport strike — stranded for three days",
"es": "Huelga en el aeropuerto: tres días atrapado",
"fr": "Grève à l'aéroport : bloqué trois jours",
"de": "Flughafenstreik – drei Tage festgesessen",
"pt": "Greve no aeroporto: três dias preso",
"ru": "Забастовка — три дня в аэропорту",
"ja": "空港ストで3日間足止め",
"ko": "공항 파업으로 사흘간 발이 묶임"
}
},
{
"id": "first-mideast",
"fl": "QR815",
"date": "2026-09-13",
"badge": "FIRST MIDDLE EAST",
"icon": "globe",
"t": {
"zh-CN": "第一次去中东",
"zh-TW": "第一次去中東",
"en": "First time in the Middle East",
"es": "Primera vez en Oriente Medio",
"fr": "Première fois au Moyen-Orient",
"de": "Zum ersten Mal im Nahen Osten",
"pt": "Primeira vez no Oriente Médio",
"ru": "Впервые на Ближнем Востоке",
"ja": "初めての中東",
"ko": "첫 중동"
}
},
{
"id": "first-usa",
"fl": "UA878",
"date": "2026-09-29",
"badge": "FIRST USA",
"icon": "star",
"t": {
"zh-CN": "第一次去美国",
"zh-TW": "第一次去美國",
"en": "First trip to the United States",
"es": "Primer viaje a Estados Unidos",
"fr": "Premier voyage aux États-Unis",
"de": "Erste Reise in die USA",
"pt": "Primeira viagem aos EUA",
"ru": "Первая поездка в США",
"ja": "初めてのアメリカ",
"ko": "첫 미국 여행"
}
},
{
"id": "old-jet",
"fl": "UA1170",
"date": "2026-10-05",
"badge": "30-YEAR-OLD JET",
"icon": "plane",
"t": {
"zh-CN": "坐上机龄超过 30 年的 777",
"zh-TW": "搭上機齡超過 30 年的 777",
"en": "Flew a 777 more than 30 years old",
"es": "Volé en un 777 de más de 30 años",
"fr": "Vol sur un 777 de plus de 30 ans",
"de": "Flug in einer über 30 Jahre alten 777",
"pt": "Voei num 777 com mais de 30 anos",
"ru": "Полёт на 777 старше 30 лет",
"ja": "機齢30年超の 777 に搭乗",
"ko": "기령 30년 넘은 777 탑승"
}
}
],
logbook:{
"0234": {
"msg": "Thank you for your time to help me fill in the flight log. By the way, I know that Cathay Pacific allows passengers to visit the cockpit; if possible, I hope to have a brief visit. It completely doesn't matter at all if there is no time. Thank you very much~",
"wifi": 1,
"plan": "1:52",
"livery": "White + green",
"pax": "164",
"eng": "Trent 772B",
"wake": "Heavy"
},
"0235": {
"msg": null,
"cover": "A sticky note (\"71G · Mr. Zhang\") and the printed ATIS weather slip from the cockpit cover this page. The slip is headed B-HLQ, the aircraft's registration."
},
"0236": {
"msg": "It's my first time to take a flight with Air China. And thanks for your time to help me fill in the flight log. ☺",
"wifi": 1,
"plan": "17:45",
"livery": "White",
"pax": "165",
"eng": "CFM56-5B",
"wake": "Heavy"
},
"0237": {
"msg": "During this summer trip, I met my junior high school classmate from Beihang University. Coincidentally, he is a reserve captain and also a contracted reserve captain of Air China. Through conversations with him, I also learned a lot of professional knowledge about aviation. Salute to the professional skills and service of the crew, and wish you a safe takeoff and landing. Finally, thank you for helping me fill out the flight log. ☺",
"plan": "3:05",
"pax": "261"
},
"0238": {
"msg": "The second time I took the flight with number CX958; this time it was a narrow-body aircraft. Although Cathay Pacific's ticket prices are higher, my first choice for travel will still be Cathay Pacific. Maybe that's what love is all about. Finally, thank you for your time to help me fill in the flight log.",
"wifi": 1,
"plan": "1:55",
"livery": "White / green",
"pax": "135",
"eng": "LEAP-1A32",
"wake": "Medium"
},
"0239": {
"msg": "Perhaps this flight is the same one I took from Hong Kong to Hangzhou. Hahaha, what a coincidence. By the way, I would like to ask if I can visit the cockpit at the end of this flight. If so, I would be very grateful. Although I have flown with Cathay Pacific many times before, this is the first time I will taste the exclusive Häagen-Dazs of Cathay Pacific. All in all, thank you for your time to help me fill in the flight log. ☺",
"wifi": 1,
"plan": "1:46",
"livery": "White & green",
"pax": "194",
"eng": "LEAP-1A"
},
"0241": {
"msg": "This is my first time to take the C919 aircraft, and I also know that it is the first domestically produced aircraft. I'm looking forward to this flight experience. Thank you for your time to help me fill in the flight log. ☺",
"wifi": 0
},
"0242": {
"msg": "This is my first time to take Hainan Airlines, and I know that it has been rated as a 5-star airline by Skytrax. I'm really looking forward to the service, even though there is no meal on this flight, haha. Thank you for your time to help me fill in the flight log. ☺",
"wifi": 0,
"plan": "2:20",
"pax": "176"
},
"0243": {
"msg": "Time flies. I'll be taking a flight soon. This short trip to Haikou will shortly come to an end in just a few hours. Everything I experienced here was better than I had imagined. See you next time, Haikou — and also thanks to Hainan Airlines, and a lot of crabs. Thank you for your time to help me fill in my flight log.",
"wifi": 0,
"plan": "1:00",
"pax": "96"
},
"0244": {
"msg": "I'm very happy to be able to take a flight with Cathay Pacific again. This is probably my fifth time taking Cathay Pacific during the summer vacation. By the way, I would like to ask if it is possible to visit the cockpit. And also thank you for your time to help me fill in my flight log.",
"wifi": 1,
"plan": "2:11",
"pax": "216"
},
"0245": {
"msg": "I've counted it up and this is my seventh time taking a Cathay Pacific flight this summer vacation. I'm also very glad to have spent these happy times on the flight. I'm also curious about how Cathay Pacific allocates the operation of wide-body and narrow-body aircraft. By the way, I'd like to ask if it is possible to visit the cockpit. Finally, thank you for your time to help me fill in my flight log.",
"wifi": 1,
"plan": "2:02",
"livery": "Standard CX colours",
"pax": "186",
"eng": "LEAP-1A32",
"wake": "Medium"
},
"0246": {
"msg": "Hi there. I remember that my first flight in my life was with China Southern Airlines. I miss it very much. And when I saw the A380 model of China Southern Airlines in the lounge, I felt even more nostalgic. Wish each of us a safe and smooth flight, takeoff and landing. Merry Christmas!!",
"wifi": 0,
"plan": "1:32",
"pax": "152"
},
"0247": {
"msg": "I'm setting off for Taiyuan a second time to meet my old friends. I really love this city — the environment and climate are absolutely delightful, and the pace of life here is so laid-back. Early wishes for a happy new year.",
"wifi": 0,
"plan": "3:01",
"livery": "Standard",
"pax": "132"
},
"0248": {
"msg": "Time is flying by. This will be my last flight in 2025. I spent an unforgettable evening last night and met many old friends. I'm sure I'll be back, haha. Happy New Year in advance! ☺",
"wifi": 0,
"plan": "2:48",
"pax": "122"
},
"0249": {
"msg": "My first flight of the New Year 2026, and it's also my first time to take a wide-body aircraft, an A330, from Shenzhen Airlines. Wishing for a smooth flight and a safe takeoff & landing. ☺",
"partial": 1,
"wifi": 0,
"plan": "2:15",
"pax": "305"
},
"0250": {
"msg": "This is my first time to take Sichuan Airlines. I often hear that Sichuan Airlines is known as the \"pig-feed airline\" because the food is very abundant and excellent. I'm looking forward to this experience. ☺",
"wifi": 0,
"plan": "2:50",
"livery": "Normal",
"pax": "163",
"eng": "PW1127G-JM"
},
"0251": {
"msg": "It's been a long time since I last took a flight with Xiamen Airlines. This trip to Harbin was truly super enjoyable! I had a great time meeting my friends and created wonderful memories. I experienced the ice and snow world and skiing. I believe I will come back to Harbin again!!",
"wifi": 0,
"plan": "3:35",
"livery": "Standard",
"pax": "167",
"eng": "CFM56-7B24K"
},
"0252": {
"msg": "My first flight with Cathay Pacific in 2026! Looking forward to more encounters and memories with Cathay this new year in the air. Happy 80th anniversary of Cathay Pacific too!! Hope for continuous improvement and greater achievements. Move Beyond!",
"wifi": 1,
"plan": "1:57",
"livery": "CX",
"pax": "256",
"eng": "RR Trent",
"wake": "Heavy"
},
"0253": {
"msg": null,
"cover": "A sticky note (\"48K · Mr Zhang\") from the crew covers most of this page; the visible lines mention a first solo trip abroad, looking forward to the flight experience, and Cathay Pacific's 80th anniversary.",
"wifi": 1,
"plan": "4:00",
"eng": "Trent XWB-84",
"wake": "Heavy"
},
"0254": {
"msg": "This approximately 5-day trip to Singapore was truly rich and unforgettable! Although it was a solo trip, there were still various experiences and feelings during the journey. I hope the next trip won't be too far, and I'm looking forward to setting off again! By the way, happy 80th anniversary of Cathay Pacific.",
"wifi": 1,
"plan": "3:19",
"eng": "Trent XWB-84",
"wake": "Heavy"
},
"0255": {
"msg": "Fly with the airline that took me on my first flight again! This is also my last flight before the Spring Festival this year~ Happy New Year! May the new year bring you peace and safety.",
"wifi": 1,
"plan": "1:30",
"pax": "143",
"wake": "Heavy"
},
"0257": {
"msg": "The Chinese New Year has passed so quickly~ and I'm going back to Hong Kong to continue my studies. This is my first time experiencing the flight from Yiwu to Hong Kong, since the route was only launched recently. The year 2026 will be a challenging one for me, as I need to apply for graduate studies and internships, etc. I hope everything goes smoothly! 2026",
"wifi": 0,
"plan": "1:54",
"livery": "1st livery (old)",
"pax": "174",
"eng": "IAE V2527-A5"
},
"0258": {
"msg": "It's my first time taking stairs in HKG — a quite different and special way to get in the aircraft. This is a flight I'll transfer in Shanghai, and I have a flight from AKL to HGH with China Eastern five days later. Hope to have an enjoyable flight~",
"wifi": 0,
"plan": "2:50",
"pax": "178"
},
"0259": {
"msg": "Thank you for helping me fill in the flight log! This is a transfer flight for me, and I'll be heading to Auckland on the next one. So happy to be flying with Cathay Pacific and celebrating the 80th anniversary of Cathay too!",
"wifi": 1,
"plan": "2:15",
"pax": "303",
"eng": "RR Trent 772-B",
"wake": "Heavy"
},
"0260": {
"msg": null,
"cover": "A sticky note from the crew (\"43K · for Capt.\") covers the message — the visible lines talk about a first flight of such a long duration, different feelings, travel in Auckland, and looking forward to it.",
"wifi": 1,
"plan": "10:26",
"livery": "Standard A350 livery",
"pax": "200",
"eng": "Rolls-Royce",
"wake": "Heavy"
},
"0262": {
"msg": "This is my first time flying with Air New Zealand. I'm really excited. And I know that Air New Zealand is one of the safest airlines in the world. By the way, I'm looking forward to the scenery outside the window during this flight. ☺",
"wifi": 0,
"plan": "1:25",
"livery": "Standard",
"pax": "117",
"eng": "IAE V2500"
},
"0263": {
"msg": "Watching the scenery of the South Island from the plane is truly a very different experience. I'm so surprised by the scenery of New Zealand. Hope to enjoy more beautiful views during these days in Queenstown, and happy flying with Air New Zealand.",
"wifi": 0,
"plan": "1:00",
"livery": "Standard",
"pax": "178",
"eng": "V2500",
"wake": "Heavy"
},
"0264": {
"msg": null,
"cover": "No logbook page for this flight — this is the Air New Zealand boarding pass (Queenstown → Auckland, seat 01D, boarding 20:00).",
"ticket": 1
},
"0265": {
"msg": "After a short vacation, I'm heading back to school again. I've never taken a flight with a stopover before, and I'm a little bit curious about what it's like — especially since I still need to apply for a visa, quite interesting. Finally, I'm really happy to have this journey with China Eastern Airlines, which will also take me home. Thanks~",
"wifi": 1
},
"0266": {
"msg": "I feel a special kind of emotion when taking Cathay Pacific in the morning, even though the weather isn't good today, haha. After a short period of vacation, I have to go back to school now, and looking forward to the next sky tour with Cathay Pacific!",
"wifi": 1,
"plan": "1:55",
"livery": "Standard",
"pax": "305",
"eng": "Trent 772B-60",
"wake": "Heavy"
},
"0267": {
"msg": "After a semester, I fly with China Eastern again very soon. And then, I'll also be looking forward to the flight trips during the summer vacation. Hope everything goes well~",
"wifi": 0,
"plan": "2:05",
"livery": "Std",
"pax": "181",
"eng": "LEAP-1A32"
},
"0268": {
"msg": "The long-awaited flight has finally arrived. This is my first time visiting London, and it's also quite a long time. I hope this trip to Europe goes smoothly. The return journey will be taken by China Eastern too. Looking forward to this trip!",
"wifi": 1,
"plan": "12:25"
},
"0269": {
"msg": "This is my first time flying with Ryanair. I missed my previous flight to Rome because the bus was delayed. It's been an unforgettable experience, and it made my European trip full of twists and turns. Thank you for helping me fill in the flight log. Btw, today's weather is fantastic!",
"wifi": 0,
"plan": "2:10",
"pax": "168",
"eng": "CFM"
},
"0270": {
"msg": "My journey through Italy, Switzerland and France is now over, with a wonderful overall experience. I'm flying to Budapest next, then connecting onwards to Iceland. I'll definitely return to these places someday. See you soon, beautiful Europe. Thank you for helping me fill out my flight log. ☺",
"wifi": 0,
"plan": "1:40",
"livery": "Buzz colour",
"pax": "128",
"eng": "LEAP-1B"
},
"0271": {
"msg": "This is a special journal I've long been looking forward to. I'm finally heading to Iceland for the very first time. I have no idea what adventures await me on this trip, but it's absolutely worth experiencing!",
"wifi": 0,
"plan": "4:17",
"livery": "Wizz colour (white, magenta, blue)",
"pax": "214",
"eng": "PW1100G"
},
"0272": {
"msg": "This is my first time flying with British Airways, which is a member of the oneworld alliance. After finishing my 3-day trip in Iceland, I will head back to the UK for further sightseeing. Hope everything goes well, and thank you for helping me fill in the flight log.",
"wifi": 0,
"plan": "2:40",
"pax": "202",
"eng": "LEAP-1A32"
},
"0273": {
"msg": "My unforgettable 12-day European trip has come to an end. I'm heading back home now~ This solo journey has been truly memorable. I travelled across five countries. I hope my next trip won't be too far away. By the way, this is my first time flying on a Boeing 787.",
"wifi": 1,
"plan": "10:20"
},
"0274": {
"msg": "Happy to fly with China Eastern again, and on a connecting flight too. Hope to see you on a flight soon.",
"wifi": 0,
"plan": "2:11"
},
"0275": {
"msg": "Flying with Cathay Pacific again! This is my first time travelling to Malaysia, and I hope everything goes smoothly~ Btw, happy 80th anniversary!",
"wifi": 1,
"plan": "3:20"
},
"0276": {
"msg": "After a pleasant four-day holiday in Malaysia, I'm back to Hong Kong for my summer internship and IELTS preparation. I hope my next trip won't be too far off. Thank you for helping me fill out the flight log. ☺",
"wifi": 1,
"plan": "4:20",
"livery": "Brushwing",
"pax": "286",
"eng": "Trent 772B-60",
"wake": "Heavy"
},
"0277": {
"msg": "Happy to fly with Cathay Pacific again! I've always wanted to visit Bangkok, and finally this time I can have a try. I hope it won't be too different from what I imagined, hahaha. And thank you for helping me fill out my flight log.",
"wifi": 1,
"plan": "2:05",
"livery": "Cathay Pacific",
"pax": "192",
"eng": "CFM LEAP-1A"
},
"0278": {
"msg": "Lots of A380s seen at BKK today! Spent an unforgettable four-day inspection trip in Bangkok, despite feeling slightly unwell physically~ It seems like the airport is busy due to the weather. Btw, happy to fly with Cathay Pacific again, and I'll prepare for my IELTS exam back in Hong Kong!",
"wifi": 1,
"plan": "3:24",
"pax": "12/191",
"eng": "LEAP-1A32"
},
"0279": {
"msg": "… This is my first time going to Africa — a safe and unforgettable trip. Thank you for helping me fill out my flight log.",
"partial": 1,
"wifi": 0,
"plan": "11:18"
},
"0280": {
"msg": "There is no doubt that this was a very memorable trip to Africa for me. This land is truly beautiful and full of passion, with countless animals living here. I was fortunate enough to witness it. Honestly, it is incredible and impressed me a lot. Another new experience was that due to the airport strike, the original return flight that was scheduled couldn't take off normally, so I was delayed at the airport for three days. I'm anxious to go back and prepare for my studies, haha.",
"wifi": 0,
"plan": "12:15"
},
"0281": {
"msg": "This is my first flight with the 5-star airline Qatar Airways. I've heard so much about their world-class service and I'm looking forward to the experience. I'm travelling to Turkey with a transfer in Doha. This will also be my first time visiting a country in the Middle East. Happy to experience the sheer power of the Boeing 777 and its legendary GE90 engines. Thank you.",
"partial": 1,
"wifi": 1,
"plan": "7:36",
"eng": "GE90-115",
"wake": "Heavy"
},
"0282": {
"msg": "Hamad International Airport in Doha is absolutely amazing; it is exquisitely decorated with stunning design. I tried the Al Maha here, and the experience was fantastic. No wonder Qatar Airways is known as the world's best — that's simply nice! Thank you for helping me fill in my flight log~",
"partial": 1,
"wifi": 1,
"plan": "3:38",
"pax": "255",
"eng": "GE90-115",
"wake": "Heavy"
},
"0283": {
"msg": "After spending two wonderful days in Istanbul, I would truly call it the capital of the world, and the people here are incredibly friendly. I absolutely love this city! Moreover, IST is so beautiful and stunning, truly deserving of its Skytrax five-star rating — even better than Hong Kong International Airport, haha. BTW, first time flying with Turkish Airlines~",
"partial": 1,
"wifi": 1
},
"0284": {
"msg": "After two days travelling in Cappadocia, I'm heading back. It is so wonderful and incredible here. I think there is a life's moment that belongs to the Göreme balloon tour~ And thank you for helping me fill in the flight log!",
"partial": 1,
"plan": "1:00",
"livery": "White",
"pax": "194",
"eng": "V2533-A5"
},
"0285": {
"msg": "After a five-day vacation in Turkey, I'm ready to head back. Honestly, Qatar Airways is really nice to students, which offers many benefits. Maybe that's why it's the world's No.1 airline! And thank you for helping me fill in my flight log.",
"wifi": 1,
"wifiNote": "Starlink",
"plan": "3:32",
"pax": "262",
"eng": "GE90-115BL",
"wake": "Heavy"
},
"0286": {
"msg": "Finally, after an unforgettable vacation, I'm ready to return to Hong Kong. Left deep impressions in Doha and with Turkey. I hope my next meeting with Qatar Airways and Doha won't be too late. I'll remember this experience~ Thank you for helping me fill in my flight log~",
"wifi": 1,
"plan": "7:50",
"wake": "Heavy"
},
"0287": {
"msg": "This is my world exploration's final destination — America! And it's also my first time flying with United Airlines. I'm looking forward to the exciting experience of flight. It's also my solo trip to the US, a roughly 10-day journey, and I hope everything goes smoothly. Thank you for helping me fill in my flight log~",
"wifi": 1,
"plan": "11:57",
"livery": "Blue & white",
"pax": "260",
"eng": "GE90",
"wake": "Heavy"
},
"0288": {
"msg": "Had a wonderful four days in San Francisco! The California sunshine is truly brilliant, and the evening sunsets are beautifully captivating. Looking forward to my next journey to Los Angeles. Btw, the design of SFO Airport is very beautiful, and I'm grateful for helping me fill out the flight log~",
"wifi": 1
},
"0289": {
"msg": "LA was sunny and very hot. I'm really excited to be heading to Hawaii — there's something special about flying out into the middle of the Pacific. By the way, I also noticed that this aircraft is already over 30 years old. Oh my god, amazing! And thank you for helping me fill in my flight log.",
"wifi": 1,
"plan": "5:37",
"livery": "United",
"pax": "28/0/336",
"eng": "PW4000",
"wake": "Heavy"
},
"0290": {
"msg": "After three unforgettable days in Hawaii, it's finally time to head back to Hong Kong soon. It's been such an amazing trip, and I'm really going to miss the island and the spirit of aloha! Hope it won't be too long before I return to Hawaii once again, flying on the Boeing 777-300ER.",
"partial": 1,
"wifi": 1,
"plan": "4:58",
"livery": "United – Gold Globe",
"pax": "368 SOB",
"eng": "GE90, 115.5K",
"wake": "Heavy"
},
"0291": {
"msg": "To be honest, America has always given me a sense of prosperity and optimism. I still really love this country, and I hope it won't be too long before I come back~ and fly with United Airlines again! Happy 100th anniversary to UA!!",
"partial": 1,
"wifi": 1,
"plan": "14:20",
"livery": "United – Gold Globe",
"pax": "368 SOB",
"eng": "GE90",
"wake": "Heavy"
}
}
};
