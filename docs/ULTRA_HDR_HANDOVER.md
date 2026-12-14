# NikonSnap Ultra HDR 技术架构与跨 App 复用交接文档

> **适用版本**：NikonSnap `v1.2.2`（Android `compileSdk = 36`、`minSdk = 33`，Ultra HDR Gainmap 封装需 **Android 14 / API 34+**，低版本自动降级为标准 SDR JPEG）  
> **文档目标**：完整说明 NikonSnap 端侧 Ultra HDR 的 3 条技术链路、精确的模块边界与接口契约、按体量分级的跨项目复用/交接清单，以及实战已解决的 Android 系统深坑。

---

## 一、整体技术架构（End-to-End 链路）

NikonSnap 的 Ultra HDR 管线遵循 **「SDR 基图 + 单通道 `ALPHA_8` Gain Map + MPF 容器（ISO 21496-1 / Android 14 `Gainmap`）」** 标准，共包含 **3 条生成通道**、**EXIF 无损回写层** 和 **App 内 HDR 激发显示层**：

```mermaid
flowchart TD
    In(["输入照片文件 (.JPG / .HIF)"]) --> TypeCheck{"文件类型判断"}

    TypeCheck -->|".JPG / .JPEG (SDR)"| SdkCheck{"SDK >= 34 且开启 HDR?"}
    SdkCheck -->|"否"| FallbackSdr["JpegResizer.resizeJpegFile()<br/>标准 sRGB JPEG"]
    SdkCheck -->|"是"| EngineCheck{"HdrExportMode"}

    EngineCheck -->|"SDR_TO_HDR_GMNET (默认)"| Gmnet["GmnetGainmapEngine.predictGainmap()<br/>ONNX FP16 长边 448px + 256x256 双分支推理"]
    Gmnet -->|"Guided Filter 贴边上采样"| Pack
    Gmnet -->|"异常兜底"| Algo["GainmapMath.computeAnalyticalGainmap()<br/>摄影高光感知 + 肤色保护 + P99 自适应"]
    EngineCheck -->|"SDR_TO_HDR_ALGO"| Algo
    Algo --> Pack

    TypeCheck -->|".HIF / .HEIF (10-bit HLG)"| HeifParse["HeifBoxParser.parse()<br/>纯 Kotlin ISOBMFF meta/grid/hvcC 解析"]
    HeifParse --> HevcChoice{"HEVC Main10 + P010?"}
    HevcChoice -->|"硬件/系统支持"| MediaCodecDec["HeifMediaCodecDecoder<br/>video/hevc YCBCR_P010 分块解码"]
    HevcChoice -->|"缺失 P010"| Libde265Dec["Libde265HevcDecoder<br/>libde265 v1.0.15 JNI 软解"]
    HeifParse -->|"非 HEVC / 降级"| SysDec["ImageDecoder (BT2020_HLG)<br/>RGBA_F16 / RGBA_1010102"]

    MediaCodecDec --> HlgMap["GainmapMath.hlgRowToSdrAndLogGain()<br/>BT.2100 HLG 映射 SDR + 物理 log2 增益"]
    Libde265Dec --> HlgMap
    SysDec --> HlgMap
    HlgMap --> Pack

    Pack["UltraHdrConverter.writeUltraHdrBitmap()<br/>Android Gainmap (ALPHA_8) + Bitmap.compress JPEG"] --> ExifPatch["UltraHdrConverter.copyExifPreservingGainmap()<br/>JpegMpfPatcher 拆图写 EXIF 后修正 MPF Offset"]
    ExifPatch --> Out(["输出标准 Ultra HDR JPEG (相册直接激发 HDR)"])
```

### 三条生成链路实现原理

#### 1. 通道 A：普通 SDR JPG → AI Ultra HDR（默认主路径）
- **源码**：`GmnetGainmapEngine.kt` + `GainmapMath.kt` + `assets/models/gmnet_realworld_fp16.onnx`
- **模型来源**：[GMNet（ICLR 2025）](https://github.com/qtlark/GMNet)真实场景预训练权重（`G_realworld`，MIT License，总参数量 `1,921,827`），已改写动态分组卷积并转为 **FP16 ONNX**（`3.73 MiB` 原始，APK 内压缩后 **`3.41 MiB`**）。
- **推理流水线**：
  1. 原图按预设分辨率（`原图` / `12 MP` / `5 MP`）用 `BitmapFactory.inSampleSize` 降采样解码为 `ARGB_8888`。
  2. 构造两路 `NCHW FLOAT32` 输入张量：`lq`（长边固定缩放至 **`448 px`**，宽高向 4 对齐，最小 8）与 `mn`（全局 `256×256` 缩略图），输入 ONNX Runtime Android `1.22.0`（全局单例 `OrtSession`，开启 `ALL_OPT`，2–4 线程 CPU 推理，保留 `NNAPI-FP16` 回退）。
  3. 模型输出归一化增益图 `ngm` 与全图峰值系数 `qmax`。
  4. 调用 `GainmapMath.guidedUpsampleGainmap()`：将 `ngm * qmax` 映射为 Stops（上限 `GMNET_LOG2_PEAK = log2(5.0) ≈ 2.3219` EV），双线性放大至目标 Gainmap 尺寸（底图 `1/4`，长边上限 **`1280 px`**），再以底图灰度做 `fastGuidedFilter(eps = 0.004f)` 导向滤波，贴合建筑/山体剪影边缘、消除高光光晕（Halo），量化为 `ALPHA_8` 字节数组与线性 `ratioMax`。
  5. 若 ONNX 会话初始化或推理失败，`UltraHdrConverter` 自动 `runCatching` 降级到通道 B，保证下载链路零失败。

#### 2. 通道 B：普通 SDR JPG → 摄影算法 Ultra HDR（极速 / 零 AI 依赖路径）
- **源码**：`UltraHdrConverter.computeAnalyticalForBitmap()` + `GainmapMath.computeAnalyticalGainmap()`
- **设计目标**：纯 Kotlin 确定性数学算子，不依赖任何模型文件或原生 `.so`，在长边 `≤ 1024 px` 工作尺寸下计算全图像素增益并输出。
- **核心算法策略**：
  1. **暗部零抬升**：sRGB 亮度 `ySrgb <= 0.45f` 时 Hermite 曲线恒为 `0`，保证暗部与黑夜不发灰。
  2. **高光肩部 + 镜面高光**：采用 `hermite^1.35` 过渡曲线，对 `max(R,G,B) > 0.78f` 叠加 `0.25 * specT^2` 镜面亮斑增强。
  3. **区域显著性抑制**：与半径 `max(12, min(w,h)/16)` 的 `boxFilter` 区域亮度比较，压低大面积均匀白墙/阴天的无效提亮（`[0.35, 1.15]`）。
  4. **YCbCr 肤色保护**：按色度距离 `cb=0.41, cr=0.59` 识别人像皮肤区域，对 Gain 进行最高 `65%` 的衰减（`skinGuard = 1 - 0.65 * skinWeight`），防止人脸亮成塑料质感。
  5. **导向滤波 + 动态峰值**：`fastGuidedFilter(eps = 0.008f)` 去光晕，结合 `O(1)` 1001-bin 线性亮度直方图统计第 **99 百分位亮度 (`p99`)** 与亮像素占比，自适应确定 `qmaxStops ∈ [1.5, 2.2]` EV。

#### 3. 通道 C：尼康 10-bit HLG `.HIF` / HEIF → 物理真 Ultra HDR
- **为什么需要独立解码链**：尼康 Z8 / Z9 / Z6III 等机身直出的 `.HIF` 采用 `heix` 多分块 `grid`（10-bit BT.2020 HLG HEVC Intra），部分安卓系统内置 `HeifDecoderImpl` 会直接报 `No valid image or sequence available` 拒解。
- **三层兼容解码策略**：
  1. `HeifBoxParser.parse()`：纯 Kotlin 顺序解析 ISOBMFF `meta` / `iloc` / `iinf` / `ipco` / `ipma` / `grid` / `hvcC` / `colr` / `irot` 与 EXIF TIFF 段，不依赖 NDK。
  2. **首选系统硬件加速**：`HeifMediaCodecDecoder` 优先查找支持 `HEVCProfileMain10` + `COLOR_FormatYUVP010 (0x36)` 的 `video/hevc` `MediaCodec`，按 `tileSpans` 逐块送入解码器输出 10-bit `YCBCR_P010`。
  3. **次选 JNI 软解兜底**：当设备/模拟器缺失 `Main10 + P010` 硬件解码器时，无缝切换至 `Libde265HevcDecoder`（内置 `libde265 v1.0.15` 编译为 `libnikonsnap_hevc.so`）输出 10-bit 平面；若文件是非 HEVC 容器（如通用 HEIC），最后由 `UltraHdrConverter.convertHifToJpeg()` 交由系统 `ImageDecoder`（请求 `ColorSpace.Named.BT2020_HLG`，按 `RGBA_F16` / `RGBA_1010102` 读取）兜底。
- **物理 HLG → SDR + Log Gain Map 数学映射**（`GainmapMath.hlgRowToSdrAndLogGain()`）：
  1. **逆 OETF**：按 ITU-R BT.2100 `hlgInverseOetf()` 还原场景线性光。
  2. **SDR 基图**：以 75% HLG 锚定 SDR 漫反射白（`HLG_SDR_DIFFUSE_SCALE = 3.77416f`），做 `BT.2020 → sRGB` 3×3 矩阵转换，并对超出 sRGB 色域的高饱和红/绿做保色度归一化裁切；高于 `0.68f` 膝点的高光经 Filmic 软压缩曲线收拢至 `[0.68, 1.0]`，编码为 sRGB 8-bit SDR 基图。
  3. **物理 Gain Map**：用 `BT.2100 1000-nit OOTF (gamma = 1.2)` 计算 HDR 目标亮度 `yHdr = 4.926f * y2020^1.2`，求对数增益 `log2((yHdr + 1/64) / (yTm + 1/64))` 累加至 `1/4` 分辨率 Gainmap（经半径 2 的 `boxFilter` 消除子采样锯齿，峰值限制 `<= 2.35` EV），若存在 HEIF `irot` 旋转元数据则同步旋转 SDR Bitmap 与 Gainmap。

#### 4. MPF 容器封装与 EXIF 无损拼接
- **写入 Ultra HDR**：`UltraHdrConverter.writeUltraHdrBitmap()`（API 34+）将单通道字节写入 `Bitmap.Config.ALPHA_8`，构建 `android.graphics.Gainmap` 并通过 `baseBitmap.setGainmap(gainmap)` + `Bitmap.compress(JPEG, quality)` 直接输出符合 Google/ISO Ultra HDR 规范的 MPF JPEG。
- **保护 EXIF 不损 Gainmap**：直接对 Ultra HDR JPEG 调用 `ExifInterface.saveAttributes()` 会改写前段 `APP1` 长度或裁剪尾部第二张 JPEG 导致 Gainmap 失效。`UltraHdrConverter.copyExifPreservingGainmap()` 先通过 `JpegMpfPatcher.splitPrimaryAndGainmap()` 沿 `APP2 "MPF\0"` `TAG_MP_ENTRY (0xB002)` 拆出主图与 Gainmap 副图，对主图单独写入相机 EXIF，最后通过 `JpegMpfPatcher.recombineWithGainmap()` 重算 `Entry-1 DataOffset` 与 `Size` 后无缝拼回。

---

## 二、跨 App 复用分级交接方案（按需取用）

不同业务 App 对包体大小、授权协议和输入格式要求不同，建议按以下 **4 个递进层级（Tier）** 做模块化交接：

| 交接层级 | 适用场景 | 新增体积（APK 实测） | 核心依赖 / 协议 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1：纯算法 Ultra HDR 核心包** | 普通相册、滤镜修图、社交分享 App（仅需 `.JPG → Ultra HDR`） | **< 30 KB** | 零三方库、零 AI、零 NDK | 拿走即用，仅需 Android 14 系统 API |
| **Tier 2：+ 端侧 AI 引擎（GMNet）** | 需要媲美原生相机 HDR 语义质感与局部高光判断的摄影 App | **+3.41 MiB** 模型<br/>**+17.44 MiB** ORT `.so` | `onnxruntime-android:1.22.0`<br/>GMNet 权重为 **MIT** | 全离线商用友好；可再做 R8 / ORT 算子裁剪瘦身 |
| **Tier 3：+ 10-bit `.HIF`/HEIF 物理真 HDR 解码** | 相机伴侣、专业修图、RAW/HEIF 浏览器 | **+1.13 MiB** `.so`（若带 `libde265`） | `libde265` 为 **LGPL v3**<br/>（可选仅用硬件 `MediaCodec`） | 解决安卓系统拒解尼康/佳能等 10-bit HEVC grid `.HIF` |
| **Tier 4：App 内预览激发 + 测试套件** | App 自身全屏看图页也需要激发高亮，以及集成回归测试 | 可忽略 | `AndroidManifest` / `Activity` API | 不配置此项则仅在系统相册能看到 HDR，App 内仍是 SDR |

---

## 三、完整可交接文件清单与剥离要点

下列所有文件均已验证存在于当前仓库，跨 App 复制时只需调整 `package` 名称及少量解耦点：

| 交接级别 | 仓库路径 | 大小 | 职责说明 | 跨 App 复用 / 剥离注意 |
| :--- | :--- | ---: | :--- | :--- |
| **Tier 1** | [`GainmapMath.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/transfer/GainmapMath.kt) | 18 KB | Box Filter、Fast Guided Filter、双线性缩放、纯算法 Gainmap、GMNet 上采样、BT.2100 HLG↔SDR+LogGain | **零业务依赖**，可直接整文件迁移 |
| **Tier 1** | [`JpegMpfPatcher.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/transfer/JpegMpfPatcher.kt) | 7.6 KB | 按 `APP2 MPF\0`（大/小端 TIFF）拆分与重组主图 + Gainmap，重算 `Entry-1 DataOffset` | **零业务依赖**，只要改过生成图 EXIF 就必须带它 |
| **Tier 1** | [`UltraHdrConverter.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/transfer/UltraHdrConverter.kt) | 20 KB | 对外统一入口：`convertJpegToUltraHdr()`、`convertHifToJpeg()`、`writeUltraHdrBitmap()`、`copyExifPreservingGainmap()` | 若不接 Tier 2，可把 `gmnetEngine` 参数设为可空并删去 `GmnetGainmapEngine` 分支；若不接 Tier 3，可只保留 JPG 相关方法 |
| **Tier 1** | [`JpegResizer.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/transfer/JpegResizer.kt) | 9.0 KB | 等比例缩图尺寸计算、`inSampleSize` 计算、27 个相机/GPS EXIF 标签拷贝 | **需剥离 1 处**：删去引用 `CameraObject` 的 `findPairedCompanion()` 即可 100% 独立 |
| **Tier 1（可选）** | [`HdrExportOptions.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/transfer/HdrExportOptions.kt) | 3.7 KB | `HdrExportMode` 枚举与无冲突输出命名规则（`_HDR_AI.JPG` / `_HDR_Algo.JPG` / `_HDR.JPG`） | **需剥离 1 处**：`DownloadRequest` 类引用了 `CameraObject`，可只拷贝 `HdrExportMode` 与 `HdrExportOptions` |
| **Tier 2** | [`GmnetGainmapEngine.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/transfer/GmnetGainmapEngine.kt) | 7.5 KB | ONNX Runtime 单例会话管理、`448 px` + `256×256` 推理、衔接导向滤波上采样 | 建议随 `Application` 持有一个长生命周期单例，避免频繁创建释放 `OrtSession` |
| **Tier 2** | [`gmnet_realworld_fp16.onnx`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/assets/models/gmnet_realworld_fp16.onnx) | 3.73 MiB | GMNet Real-World FP16 权重（APK 压缩后 `3.41 MiB`） | 放于目标工程 `app/src/main/assets/models/`，路径与 `MODEL_ASSET_PATH` 一致 |
| **Tier 3** | [`HeifBoxParser.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/transfer/HeifBoxParser.kt) | 25 KB | 纯 Kotlin ISOBMFF `meta`/`grid`/`hvcC`/`colr`/`irot`/EXIF 解析器 | **零业务依赖**，独立可移植 |
| **Tier 3** | [`HeifMediaCodecDecoder.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/transfer/HeifMediaCodecDecoder.kt) | 23 KB | Android `MediaCodec` Main10 + `YCBCR_P010` 分块解码 + HLG 转换与 `irot` 旋转 | 若商业项目需规避 LGPL，可删掉 fallback 到 `Libde265HevcDecoder` 的分支，纯靠 `MediaCodec` + `ImageDecoder` |
| **Tier 3（可选）** | [`Libde265HevcDecoder.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/transfer/Libde265HevcDecoder.kt) | 8.9 KB | `libde265` JNI 封装与 10-bit 软解画布拼接 | **关键注意**：内部 `Libde265Native` 的包名写死在 C++ JNI 符号中；目标 App 若只做图片解码，可删除视频用的 `nativeVideo*` 三个 `external` 方法 |
| **Tier 3（可选）** | [`CMakeLists.txt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/cpp/CMakeLists.txt) & [`libde265_jni.cpp`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/cpp/libde265_jni.cpp) & `cpp/libde265/` | ~26 KB + C++源码 | 编译 `libnikonsnap_hevc.so`（静态链接 `libde265 v1.0.15`） | **两项必改**：1）改包名必须重命名 `Java_<pkg>_Libde265Native_*`；2）`libde265_jni.cpp` 第 `174–618` 行为视频 LUT 转码逻辑，**纯图片 HDR 仅需第 `1–173` 行**；3）注意 `libde265` 的 **LGPL v3** 合规（[`COPYING`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/cpp/libde265/COPYING)） |
| **Tier 4** | [`AndroidManifest.xml`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/AndroidManifest.xml) & [`MainActivity.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/MainActivity.kt) & [`CameraThumbnail.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/ui/CameraThumbnail.kt) | — | 窗口 HDR 色彩模式设置、预览 `Bitmap` 旋转同步旋转 `Gainmap` | 见下文接入代码 |
| **Tier 4** | [`GainmapMathTest.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/test/java/dev/nikonsnap/transfer/GainmapMathTest.kt) & [`UltraHdrInstrumentedTest.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/androidTest/java/dev/nikonsnap/transfer/UltraHdrInstrumentedTest.kt) | 17.2 KB | JVM 单元测试（HLG/算法/导向滤波/MPF Patcher）+ 真机端到端测试 | 新项目直接用于 CI 回归与真机验收 |

---

## 四、核心接口契约与关键参数速查

### 1. `GainmapMath.GainmapResult` 内部数据契约
```kotlin
data class GainmapResult(
    val alphaBytes: ByteArray, // 单通道归一化增益图 [0..255]，对应 ALPHA_8 Bitmap
    val width: Int,            // 建议为底图的 1/4，长边上限 1280 px
    val height: Int,
    val ratioMax: Float,       // 线性的峰值倍率 = 2^peakStops，范围 [1.0f, 5.0f]
)
```

### 2. Android 14 `Gainmap` 封装参数（`UltraHdrConverter.writeUltraHdrBitmap`）
| 参数 | 设定值 | 作用说明 |
| :--- | :--- | :--- |
| `Bitmap.Config` | `ALPHA_8` | 单通道灰阶增益图，内存占用是 ARGB 的 `1/4` |
| `ratioMin` | `(1.0f, 1.0f, 1.0f)` | 保证暗部/阴影零压缩、零抬升 |
| `ratioMax` | `(ratioMax, ratioMax, ratioMax)` | 受限于 `coerceIn(1.0f, 5.0f)`（最高约 `+2.32` EV），`<= 1.02f` 时直接跳过 Gainmap 输出普通 JPEG |
| `gamma` | `(1.0f, 1.0f, 1.0f)` | 线性指数解码，与 `GainmapMath` 对数生成完全匹配 |
| `epsilonSdr` / `epsilonHdr` | `1.0f / 64.0f`（约 `0.015625f`） | 防止极暗像素除以零导致放大噪点，与 `hlgRowToSdrAndLogGain` 中的 `eps` 对齐 |
| `minDisplayRatioForHdrTransition` | `1.0f` | 屏幕只要具备超过 `1.0x` 的 HDR 余量即平滑开始激活 |
| `displayRatioForFullHdr` | `ratioMax` | 满配激发比例与 `ratioMax` 一致 |

### 3. AI 推理引擎输入输出契约（`GmnetGainmapEngine`）
- **输入**：`lq`（`[1, 3, ih, iw] FLOAT32`，NCHW RGB `[0..1]`，`max(iw, ih) = 448` 且为 4 的倍数），`mn`（`[1, 3, 256, 256] FLOAT32`）。
- **输出**：`ngm`（归一化局部增益图 `[1, 1, ih, iw] FLOAT32`），`qmax`（标量 `FLOAT32` 峰值因子）。
- **后处理映射**：`lowStops[i] = (qmax * ngm[i]).coerceIn(0f, 1f) * log2(5.0f)` → 双线性上采样 → `fastGuidedFilter(guideLuma, upStops, r = max(3, min(dstW, dstH)/96), eps = 0.004f)`。

### 4. HLG 物理映射关键常数（`GainmapMath`）
- `HLG_A = 0.17883277f`、`HLG_SDR_DIFFUSE_SCALE = 3.77416f`（75% HLG → `1.0` SDR 漫反射白，对应 `gamma = 1.0`）。
- Filmic 高光膝点：`0.68f`，压缩函数 `0.68f + 0.32f * over / (over + 0.90f)`，保色度将超 sRGB 色域向灰度轴柔和回拉。
- HDR 目标亮度：`HLG_HDR_OOTF_SCALE = 4.926f` × `Y_2020^1.2`（1000-nit BT.2100 OOTF）。

---

## 五、新 App 快速接入指南

### 1. Gradle 与依赖配置
- **必需**：`compileSdk >= 34`（建议 `35` 或 `36`），`minSdk` 可保持低于 34（代码中已通过 `Build.VERSION.SDK_INT >= 34` 门控与 `@RequiresApi(34)` 兼容低版本）。
- **若接入 Tier 2（AI GMNet）**：
  ```kotlin
  // gradle/libs.versions.toml / app/build.gradle.kts
  implementation("com.microsoft.onnxruntime:onnxruntime-android:1.22.0")

  android {
      defaultConfig {
          ndk {
              // 强烈建议只打 arm64-v8a，避免引入多架构 SO 导致安装包暴涨
              abiFilters += listOf("arm64-v8a")
          }
      }
  }
  ```
  > **包体优化提示**：`onnxruntime-android` 的 `arm64-v8a/libonnxruntime.so` 原始体积为 **`17.37 MiB`**（加上 `jni.so` 共 `17.44 MiB`），如果新 App 对包体极其敏感，可先保留 Tier 1（< 30 KB），或为 ORT 构建按算子裁剪的 Minimal Build（模型仅使用 `Conv`、`Relu`、`Slice`、`Add`、`Unsqueeze`、`Mul`、`ReduceMean`、`Concat`、`Cast`、`Reshape`、`Shape` 等标准算子）。
- **若接入 Tier 3（带 `libde265` JNI 软解）**：配置 `externalNativeBuild { cmake { path = file("src/main/cpp/CMakeLists.txt") } }`，并拷贝 `cpp/` 目录。

### 2. Manifest 与预览窗口 HDR 配置（Tier 4）
在承载看图功能的 `<activity>` 上启用系统 HDR 合成通道（参考 [`AndroidManifest.xml`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/AndroidManifest.xml#L30-L34) 与 [`MainActivity.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/MainActivity.kt#L32)）：
```xml
<activity
    android:name=".MainActivity"
    android:colorMode="hdr" />
```
```kotlin
// Activity.onCreate() 或进入高清看图页时：
window.colorMode = ActivityInfo.COLOR_MODE_HDR
```

### 3. 最小调用示例（建议在 `Dispatchers.IO` 执行）
```kotlin
// 建议在 Application 或 DI 单例中持有（懒加载缓存 OrtSession）
val gmnetEngine = GmnetGainmapEngine(applicationContext)

// 1) 普通 SDR JPG -> AI Ultra HDR（保留原图 EXIF）
val outFile = UltraHdrConverter.convertJpegToUltraHdr(
    sourceFile = srcJpgFile,
    preset = JpegExportPreset.ORIGINAL, // 或 MP_12 / MP_5
    hdrMode = HdrExportMode.SDR_TO_HDR_GMNET, // 纯算法用 SDR_TO_HDR_ALGO
    gmnetEngine = gmnetEngine,
)

// 2) 10-bit HLG .HIF / HEIF -> 物理 Ultra HDR JPG
val outHifHdr = UltraHdrConverter.convertHifToJpeg(
    sourceFile = srcHifFile,
    preset = JpegExportPreset.ORIGINAL,
    toUltraHdr = true,
)

// 写入系统相册（MediaStore）后务必清理临时转换文件：
try {
    publishToMediaStore(outFile)
} finally {
    if (outFile !== srcJpgFile) outFile.delete()
}
```

---

## 六、实战避坑指南（已踩并解决的 7 个深坑）

1. **`ExifInterface.saveAttributes()` 会破坏 Gainmap**：直接对压缩出来的 Ultra HDR JPEG 调用 `ExifInterface` 重写 EXIF，`APP1` 段长度变化会让 `APP2 MPF` 里记录的 `Entry-1 DataOffset` 错位（甚至把尾部副图截断），系统相册将彻底失去 HDR 效果。**必须使用 `JpegMpfPatcher` 拆图 → 写主图 EXIF → 重新修正 `0xB002` Offset 后再合并。**
2. **UI 层旋转 `Bitmap` 会丢失 Gainmap**：当照片依赖 `EXIF Orientation` 旋转显示时，`Bitmap.createBitmap(decoded, ..., matrix, true)` 返回的新 `Bitmap` **不会自动带上原图的 `Gainmap`**。必须参考 [`CameraThumbnail.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/main/java/dev/nikonsnap/ui/CameraThumbnail.kt#L258-L276) 显式取出 `origGm.gainmapContents` 按相同 `matrix` 旋转，并把 7 个元数据属性全部拷贝进新 `Gainmap` 再 `setGainmap()`。
3. **Android 13 及以下版本兼容性**：`android.graphics.Gainmap` 是 Android 14（API 34）新增类，旧系统上调用会触发 `NoClassDefFoundError` 或运行时崩溃。务必通过 `UltraHdrConverter.isUltraHdrSupported()` 判断，且相关调用封装在 `@RequiresApi(34)` 方法中，UI 层隐藏或不提供仅适用于 API 34+ 的 Ultra HDR 选项（如 `PhotoDownloadSheet.kt` 的做法）。
4. **未配置 `COLOR_MODE_HDR` 导致 App 内看似“无效果”**：即便图片本身写入了正确的 Gainmap，如果 App 自身 Activity 窗口处于 SDR 模式，Image/Compose 渲染仍只会被钳制到 1.0x 亮度。务必同时在 `AndroidManifest.xml` 与 `window.colorMode` 开启 `COLOR_MODE_HDR`。
5. **相机 `.HIF` 的 `irot` 旋转同步问题**：尼康竖拍 `.HIF` 常通过容器 `irot` 属性标记旋转角度。`HeifMediaCodecDecoder` 解码时在旋转 `finalBitmap` 后，必须调用 `finalizeAndOptionallyRotateGainmap()` 按相同 `irotCcwDegrees` 同步旋转 `ALPHA_8` 增益图，否则高光区域会错位 90°/270°。
6. **复用 Tier 3 改包名引发 `UnsatisfiedLinkError`**：`libde265_jni.cpp` 中 JNI 导出函数名硬编码为 `Java_dev_nikonsnap_transfer_Libde265Native_*`。迁移到新包名后，Kotlin 中的 `Libde265Native` 与 C++ 中的函数前缀必须严格保持一致。
7. **高像素（45 MP+）大图的 OOM 与性能治理**：
   - `8256×5504` 全分辨率解码单张 `ARGB_8888` 即占用 ~`173 MB` 内存，`Gainmap` 与导向滤波绝不能跑在全分辨率上——本方案强制将 Gainmap 限制在 **底图 `1/4` 且长边上限 `1280 px`**，AI 模型推理限制在 **长边 `448 px`**，实测精度几乎无损而速度提升 ~24 倍。
   - `.HIF` 像素逐条转换严格按 **`STRIP_ROWS = 64`** 分配 `ByteBuffer` 与中间数组；同时建议在目标 App `Manifest` 的 `<application>` 上评估配置 `android:largeHeap="true"`，并确保所有临时 `Bitmap` 在 `try { ... } finally { recycle() }` 中释放。

---

## 七、验收与回归测试清单

迁移完成后，按以下两级测试做上线前验证：

1. **JVM 纯数学与容器单测（秒级，不依赖手机）** — 运行 [`GainmapMathTest.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/test/java/dev/nikonsnap/transfer/GainmapMathTest.kt)：
   - `hlgInverseOetf_anchors75PercentToDiffuseWhite`：验证 75% HLG 准确锚定至 1.0 SDR 白。
   - `hlgRowToSdrAndLogGain_preservesShadowsAndExtendsHighlights`：验证暗部接近 0 EV 增益、太阳高光增益 `> 1.5` stops 且 SDR 亮度单调递增。
   - `analyticalGainmap_protectsShadowsAndSkinWhileLiftingSpecular`：验证阴影（`<= 4/255`）与肤色保护生效，镜面高光显着高于肤色。
   - `guidedUpsampleGainmap_scalesDimensionsAndProducesSmoothEdges`：验证双线性+导向滤波上采样边沿贴合无溢出。
   - `jpegMpfPatcher_preservesAndPatchesOffsetAcrossPrimaryResize`：验证 EXIF 长度变化后 MPF 拆分/Offset 修正/重组字节完整无损。
2. **Android 14+ 真机/模拟器端到端测试** — 参考 [`UltraHdrInstrumentedTest.kt`](file:///Users/archicyan/Documents/creation/nikonsnap/app/src/androidTest/java/dev/nikonsnap/transfer/UltraHdrInstrumentedTest.kt)：
   - 验证普通 `.JPG` 经 AI 与算法两条链路输出后：`BitmapFactory.decodeFile()` 返回 `decoded.hasGainmap() == true`，且 `gainmap.ratioMax[0] > 1.3f`，原始 `EXIF Make / Model` 完整保留。
   - 验证 10-bit `.HIF` 输出 Ultra HDR 后 `decoded.hasGainmap() == true` 且 `ratioMax[0] > 1.5f`（5 MP 降采样输出宽高比例严格保持）。
   - **真机目视验收**：将生成图写入 `MediaStore` 后，在支持 HDR 显示的真机相册（如 Google Photos / 小米 / Pixel / 三星系统相册）中打开，对比原图确认高光灯具/日光/反光显著亮起激发，且暗部不泛灰、剪影边缘无白边 Halo，详细信息中拍摄参数与经纬度 EXIF 完好。
