<div align="center">

<img src="app/src/main/res/mipmap-xxxhdpi/ic_launcher.png" alt="NiKonnect App Icon" width="96" height="96" />

# <span style="color:#E6BE4E;">Ni</span>Konnect

**专为尼康相机打造的开源极速无线传图、AI Ultra HDR 增强与 3D LUT 视频调色助手**

[![Android](https://img.shields.io/badge/Android-13%2B-3DDC84?style=flat-square&logo=android&logoColor=white)](https://github.com/ARCHIC001/NiKonnect/releases)
[![Release](https://img.shields.io/badge/Version-v2.0.0-E6BE4E?style=flat-square)](https://github.com/ARCHIC001/NiKonnect/releases)
[![Nikon Z](https://img.shields.io/badge/Nikon-Z%20Series%20Ready-FFE600?style=flat-square)](https://github.com/ARCHIC001/NiKonnect)
[![Features](https://img.shields.io/badge/Features-Ultra%20HDR%20%C2%B7%2010--bit%20HIF%20%C2%B7%2010%203D%20LUTs-555555?style=flat-square)](https://github.com/ARCHIC001/NiKonnect)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Local-444444?style=flat-square)](https://github.com/ARCHIC001/NiKonnect)

脱离笨重耗电的官方套件。极速直连相机热点、原画质传输照片与视频、自动升级安卓原生 Ultra HDR、一键解决尼康 10-bit `.HIF` 偏灰问题，并内置 10 款官方及自研 3D LUT 支持 N-Log 灰片实时调色直出分享。

</div>

---

## v2.0.0 美学焕新与功能升级

- **全新视觉与工业美学**：正式焕新为 **NiKonnect**，启用全新光学镀膜镜头桌面图标；主界面采用金色 **`Ni`** + 白色 **`Konnect`** 双色字标，全套界面搭配 **`Jura`**（几何标题）与 **`Barlow Semi Condensed`**（精密刻度与遥测数字）双字体排版，呈现更精致的相机机械审美。
- **传输体验全面打磨**：大进度条精准反映整批队列总进度与「剩余数据量」，历史记录新增银色 **`AI HDR`** 角标、`144×144` 紧凑缩略图缓存以及点击条目直达系统相册查看照片或视频。
- **相册浏览与筛选精修**：默认按拍摄时间从早到晚排序与加载保持一致，精准解析 EXIF / NEF / HIF / MOV 方向元数据防止竖拍倒置，跨页面保持筛选条件不丢失，并清晰标注 **`NEF+JPG` / `NEF+HIF`** 组合拍档。

---

## 界面一览

### 连接首页 · 机身画幅自动识别 · 双存储卡管理

<table>
  <tr>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/connect-fx-z8.png" alt="FX 全画幅连接界面" width="240" height="539" />
      <br /><sub><b>FX 全画幅直连（NIKON Z 8）</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/connect-dx-z50ii.png" alt="DX 半画幅连接界面" width="240" height="539" />
      <br /><sub><b>DX 半画幅直连（NIKON Z 50II）</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/gallery-cards.png" alt="双存储卡与照片视频分栏" width="240" height="539" />
      <br /><sub><b>双存储卡槽 · 照片与视频分栏</b></sub>
    </td>
  </tr>
</table>

### 照片与视频独立相册 · 机内标记与格式筛选

<table>
  <tr>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/gallery-grid.png" alt="照片专属相册" width="240" height="539" />
      <br /><sub><b>照片相册（HIF HDR / JPG / NEF）</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/gallery-video-grid.png" alt="视频专属相册" width="240" height="539" />
      <br /><sub><b>视频相册（N-RAW / MOV）</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/gallery-filter-sheet.png" alt="筛选与机内标记菜单" width="240" height="539" />
      <br /><sub><b>筛选排序 · 仅看机内标记</b></sub>
    </td>
  </tr>
</table>

### 照片大屏审片 · AI Ultra HDR 与 10-bit HIF 智能适配

<table>
  <tr>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/preview-loupe.png" alt="HIF HDR 照片大屏审片" width="240" height="539" />
      <br /><sub><b>高清照片 / HIF HDR 大图审片</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/photo-download-sheet.png" alt="照片多规格下载菜单" width="240" height="539" />
      <br /><sub><b>照片规格（NEF+JPG / 原图 HDR）</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/hif-download-sheet.png" alt="10-bit HIF 四种导出选项" width="240" height="539" />
      <br /><sub><b>10-bit HIF 四格式导出选项</b></sub>
    </td>
  </tr>
</table>

### 视频 3D LUT 实时预览 · 10 款官方/自研 LUT 直出 1080p

<table>
  <tr>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/video-preview-lut.png" alt="尼康 709 官方标准还原预览" width="240" height="539" />
      <br /><sub><b>尼康 709 还原实时预览 · 长按对比</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/video-preview-original.png" alt="NiKonnect 自研 Monkok 港风胶片预览" width="240" height="539" />
      <br /><sub><b>NiKonnect 自研港风胶片 Monkok</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/video-download-sheet.png" alt="视频下载规格与 10 款内置 LUT 选择" width="240" height="539" />
      <br /><sub><b>1080p 原帧率 · 10 款内置与自研 LUT</b></sub>
    </td>
  </tr>
</table>

### 实时高速传输队列 · 系统设置与全局偏好

<table>
  <tr>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/transfer-queue.png" alt="实时高速传输队列与速率监测" width="240" height="539" />
      <br /><sub><b>整批总进度 · 剩余数据量 · 速率波形</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/settings-dial.png" alt="系统设置与机械刻度保活拨盘" width="240" height="539" />
      <br /><sub><b>机械保活拨盘 · 断线续传与归档</b></sub>
    </td>
    <td width="33.33%" align="center">
      <img src="docs/screenshots/settings-hdr-lut.png" alt="HDR 引擎切换与视频 LUT 管理" width="240" height="539" />
      <br /><sub><b>AI HDR 引擎 · HIF 与 LUT 管理</b></sub>
    </td>
  </tr>
</table>

---

## 核心功能亮点

- **全速无线直连与稳定保活**：针对尼康直连热点容易休眠断链的问题，内置可拨动调节的空闲保活心跳（`10s / 20s / 45s / 90s`），配合断线自动重连与同局域网自动发现，长传大容量照片或视频依然稳如有线。
- **照片与视频从相册入口完全分离**：相册顶部分为独立的 **「照片」** 与 **「视频」** 两个视图——「照片」下仅展示 JPG / HIF / NEF 与静态画幅选项，「视频」下仅展示 MOV / MP4 / N-RAW 与视频调色导出；**「仅看机内标记」** 则收纳于右上角 **「筛选与排序」** 的来源范围开关中，筛选条件跨界面切换持久保留。
- **AI Ultra HDR 增强（默认开启，ICLR 2025 GMNet）**：下载普通相机 JPG 时本地自动运行轻量 FP16 增益图预测并封装为安卓原生 Ultra HDR 照片（另提供极速纯摄影算法双引擎切换），在支持 HDR 显示的手机相册中立刻呈现通透的高光层次；下载记录自动标记银色 `AI HDR` 角标。
- **尼康 10-bit `.HIF` 原生 HDR 完美适配**：内置纯 Kotlin ISOBMFF 容器解析器 + 硬件 `MediaCodec` Main10 / `libde265` 双层解码链，准确映射 BT.2100 HLG 影调，并提供 **Ultra HDR JPG（推荐）**、**标准 JPG**、**`.heic`** 与 **`.HIF 原档`** 四种导出格式。
- **N-Log 视频 1080p 原帧率还原 & 3D LUT 实时预览（内置 10 款官方与自研 LUT）**：
  - 外拍拍摄的 Log 灰片视频无需拖进电脑剪辑软件，在手机浏览时即可直接切换预览效果，**长按视频画面可随时对比 Log 原片与调色后差异**。
  - **内置 5 款尼康与 RED 官方 LUT**：`709`（尼康官方 Rec.709 标准还原）、`FilmBias`、`Offset`、`Bleach`、`Achromic`。
  - **内置 5 款 NiKonnect 自研风格 LUT**：`Neutral`（自然通透还原）及港风胶片系列 `Admiralty`、`Causeway`、`Diamond`、`Monkok`。
  - **支持导入第三方 3D LUT**：点击 `+ 导入 .cube` 即可添加任意标准 **`33×33×33` 或 `65×65×65` `.cube`** LUT 文件，预览与导出通用。
  - **严格保留拍摄原帧率**：输出适合微信、小红书、抖音快速分享的 **`1080p MP4`（`1920×1080`）**，24/25/30/50/60/120 fps 原帧率丝毫不丢，并可选「保留原色无 LUT」或「视频原片直出」。
- **双卡槽深度浏览与专业归档**：完整识别 CFexpress Type B、XQD 与双 SD 卡槽，支持 `JPG`、`HIF`、`NEF`、`MOV`、`MP4`、`N-RAW (.NEV)` 与 `R3D`，并支持按**相机型号与拍摄年月**自动分类保存至 `Pictures / NiKonnect` 与 `Movies / NiKonnect`。
- **传输记录快捷跳转与紧凑缓存**：完成记录生成轻量 `144×144` 紧凑缩略图并自动 LRU 控制体积，点击记录条目即可直接唤起系统相册对应照片或视频查看。
- **离线纯净、零追踪**：无需登录账号，无需后台常驻服务，零联网上传，所有照片增强与视频调色均在手机本地完成。

---

## 支持机型一览

| 系列 / 类型 | 支持机型 | 自动识别画幅标识 |
| --- | --- | --- |
| **尼康 Z 系列全画幅** | Z 9 / Z 8 / Z 7II / Z 7 / Z 6III / Z 6II / Z 6 / Z 5II / Z 5 / Z f / ZR | **FX 全画幅** |
| **尼康 Z 系列半画幅** | Z 50II / Z 50 / Z fc / Z 30 | **DX 半画幅** |
| **兼容无线传输的单反** | D780 / D850 / D7500 / D500 等支持内置 Wi-Fi 无线连接机型 | **FX / DX 自动判定** |

---

## 操作使用手册

### 一、下载与安装
1. 前往 GitHub [Releases 页面](https://github.com/ARCHIC001/NiKonnect/releases) 下载最新安装包 **`NiKonnect-v2.0.0.apk`**（支持 **Android 13 及以上**系统的手机与平板）。
2. 在手机上允许安装未知来源应用后完成安装，首次打开请按提示授予附近 Wi-Fi 设备或传输通知权限。

### 二、连接相机
1. 打开尼康相机菜单，进入 **设定菜单 → 连接至智能设备 → Wi-Fi 连接** 并开启相机热点（部分新机型需先关闭蓝牙唤醒或直接使用 **无线高速直连 / 接入点模式**）。
2. 在手机系统 Wi-Fi 设置中连接相机发出的热点名称并输入屏幕提示的密码。
3. **关键提示**：连接后系统弹出「此 WLAN 无互联网连接，是否切换网络」时，**务必选择「保持连接」**，否则系统会自动切回蜂窝网络导致传图中断。
4. 回到 **NiKonnect**，首页将在几秒内自动识别相机型号并进入就绪状态。如果手机与相机连接了同一路由器或手机个人热点，也可点击右上角的「手动连接」自动搜寻或直连相机 IP。
5. 如相机连接中途意外断开，开启 **「设置 → 断线自动重连」** 即可在网络恢复后自动重连并续传队列任务。

### 三、照片 / 视频分栏浏览与机内标记筛选
1. 点击首页的 **「进入相机相册」**，在顶部切换 **「照片」** 与 **「视频」** 两个完全独立的视图，并可在目录根目录切换不同存储卡槽（如 `SLOT 1 CFexpress Type B` / `SLOT 2 SDXC UHS-II`）。
2. 点击右上角 **「筛选与排序」** 按钮即可按需切换来源范围：**「当前目录」** 或 **「仅看机内标记」**，也可进一步按具体格式（照片下为 `JPG / HIF / NEF`，视频下为 `MOV / MP4 / N-RAW`）与拍摄时间排序筛选；切页后再返回，筛选条件保持不变。

### 四、照片预览、AI Ultra HDR 与 HIF 导出
1. 在 **「照片」** 标签中点击任意照片进入全屏审片模式：
   - **普通 JPG 照片**：默认开启 **AI Ultra HDR 增强**，下载可选择 `原图 · HDR`、`12 MP · HDR` 或 `5 MP · HDR`，在手机相册中即可享受高光立体感；若当前为组合拍摄，右上角明确标示 `NEF+JPG` / `NEF+HIF`，可同时勾选 `NEF` 源文件。
   - **10-bit `.HIF` HDR 照片**：大屏预览与下载会自动将尼康 HLG HDR 影调转换为现代手机标准显示效果；下载时可根据需求选用 **Ultra HDR JPG（推荐）**、**标准 JPG**、**`.heic`** 或保留 **`10-bit .HIF` 原档**。

### 五、视频实时 3D LUT 预览与 1080p 直出
1. 在 **「视频」** 标签中点击任意视频文件即可打开专属的 **视频预览面板**：
   - 画面下方提供实时 LUT 切换条，点击 **原片无 LUT**、官方系列（**`709` / `FilmBias` / `Offset` / `Bleach` / `Achromic`**）、NiKonnect 自研系列（**`Neutral` / `Admiralty` / `Causeway` / `Diamond` / `Monkok`**）或已导入的自定义 LUT 即可实时预览还原色彩。
   - **长按视频画面任意位置**，即可临时关闭调色效果，直观对比 Log 灰片与还原后的色彩反差。
2. 点击底部主按钮可一键直接下载 **`1080p` + 当前所选 LUT**（如 `下载 1080p · 709`、`下载 1080p · Monkok`），或点击 **「更多规格」** 展开分类选单：
   - **1080p · 还原 LUT**：以 `1920×1080` 分辨率与**拍摄原始帧率**进行高品质转码并永久烘焙所选 3D LUT。
   - **1080p · 保持原色（无 LUT）**：保留相机原本色彩与原帧率输出轻量级 `1080p MP4`，方便后续自主调色。
   - **视频原片**：原封不动保存相机内的原始 `.MOV` / `.MP4` / `.NEV` / `.R3D` 源文件。
3. **导入第三方自定义 `.cube` LUT**：点击视频规格弹窗内或 **「设置 → 视频 LUT 与调色」** 右上角的 **`+ 导入 .cube`**，从手机文件中选取您的 **`33×33×33`** 或 **`65×65×65`** 标准 `.cube` 文件即可立刻使用。

### 六、传输管理与本地相册归档
- 在下方切换至 **「传输」** 页面，可实时查看传输速度（MB/s）、整批任务完成比例、剩余数据量与预计耗时，并随时暂停、恢复或移除单条任务；在「已完成」标签下点击任意记录可直接打开系统相册定位该照片或视频。
- 开启 **「设置 → 按机型与拍摄年月归档」** 后，下载的媒体将自动整理至系统相册目录 `Pictures / NiKonnect/<相机型号>/<YYYYMM>` 与 `Movies / NiKonnect/<相机型号>/<YYYYMM>`。

### 七、常见问题排查
- **为什么提示相机已断开或找不到相机？**
  请检查手机在连上相机热点后是否因「无互联网」被系统自动切回移动数据或家庭 Wi-Fi；建议在弹窗时点选「保持连接」，或先临时关闭移动数据自动切换功能。
- **为什么下载的 HIF 照片以前用别的软件传完发灰，用 NiKonnect 却正常了？**
  尼康机内 HLG 格式的 `.HIF` 采用早期的标准色彩封装，绝大多数手机相册和社交 App 无法直接激发 HDR 显示。NiKonnect 会将真实 10-bit HLG 亮度重新映射并编码为标准安卓 **Ultra HDR JPG**（或您选择的标准 JPG / HEIC），因此画质与高光表现能够完整保留。
- **为什么部分第三方 `.cube` 文件无法导入或提示尺寸不支持？**
  NiKonnect 专注于精准摄影还原，目前支持摄影与影视行业最通用的 **`33×33×33`（33 点）** 与 **`65×65×65`（65 点）** 标准 RGB 三维 LUT `.cube` 文本格式，请确保未导入非标准的 1D LUT 或压缩包文件。
- **长传超多张 RAW 或大容量视频需要注意什么？**
  请进入手机 **设置 → 应用信息 → 电池**，将 NiKonnect 的电池策略设为 **「无限制 / 允许后台活动」**，并可在 App 设置中把「空闲保活探测」拨至 `20s` 或 `10s`，可获得最稳定的后台断点续传体验。
