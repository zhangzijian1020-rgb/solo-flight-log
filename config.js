/* ============================================================
   独行航迹 · 网站设置
   cesiumIonToken：在 https://ion.cesium.com/tokens 新建的访问令牌（Access Token）。
     · 填了：远看是谷歌卫星图，拉近是谷歌写实 3D 城市，还有世界地形和谷歌地名。
     · 不填（或者访客连不上 Cesium，比如在中国大陆）：自动改用网站自带的 NASA 卫星图，照样能用。
     · 这个令牌会出现在网页源代码里，这是正常的；请在 Cesium ion 里把它限制在你自己的网址上
       （Allowed URLs），别人拿去也用不了。
   publicSite：true = 访客只能看，不能上传照片、写笔记；
     你自己想在电脑上整理照片时，在网址后面加 ?edit（存在这台电脑的浏览器里，可导出备份）。
   ============================================================ */
window.SFL_CONFIG = {
  cesiumIonToken: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJub25jZSI6InkzQXNMajZPZFlXQVZLckQiLCJqdGkiOiJjZDIyMDI4MS1iM2NiLTRmNzctOTk2Yi0xNGRlMzUyNzk2NDUiLCJpZCI6NTc1NTY1LCJzdWIiOiJ6aGFuZ3ppamlhbjEwMjAtcmdiIiwiaXNzIjoiaHR0cHM6Ly9hcGkuY2VzaXVtLmNvbSIsImF1ZCI6InNvbG8tZmxpZ2h0LWxvZyIsImlhdCI6MTc5ODM1MjkxMH0.rpEO1NdMJ9YsgTKStTrBCgo-M7nnTlN3THihNlc_R7I",
  publicSite: true
};
