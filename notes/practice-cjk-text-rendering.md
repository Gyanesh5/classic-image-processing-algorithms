---
title: OpenCV 中文标注渲染方案与性能实测
source_vault: NoteZone/concepts/opencv-cjk-text-rendering.md
source_mtime: 2026-12-23T16:04
tags: [opencv, coding/python, cv]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-cjk-text-rendering.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

> 来源：vision-monitor 平台叠加渲染选型（2026-10-23），全部数据为本机实测（RTX 5060 笔记本 / i7 / 通道内存，50~200 次平均）。

## 问题：为什么 cv2.putText 画不了中文

`cv2.putText` 只内置 Hershey 矢量字体——笔画是线稿式描述，**不含任何 CJK 字形**，传入中文直接输出 `???` 乱码（可实测复现）。这是功能缺失，不是效果好坏问题。此外 Hershey 字体即使画英文，笔画细瘦、无 TrueType 那种饱满的抗锯齿观感，在监控画面复杂背景上可读性差。

## 方案选型

### 候选 1：cv2.freetype（官方原生路线）——pip 轮子不带

OpenCV contrib 有 `cv2.freetype.createFreeType2()`，可加载 TTF/TTC 用 TrueType 画字，效果与 PIL 同源（都走 FreeType）。但 **pip 安装的 `opencv-python` / `opencv-contrib-python` 轮子均不包含该模块**（实测 `hasattr(cv2, 'freetype') == False`，4.11.0）——官方轮子因 freetype/harfbuzz 打包依赖问题常年缺失，只有自行编译 OpenCV 才能用。社区流传的"cv2 画中文"代码，底层全是 PIL 往返的变体。

### 候选 2（采纳）：PIL ImageDraw 单次往返

用 Pillow 的 `ImageDraw` + TrueType 字体绘制，必然涉及 BGR(ndarray) ↔ PIL 图像的转换。核心设计是**一次调用批量绘制整组文本、全程只做一次往返**：

- 逐条文本各转一次 = N 条文本 N 次全图颜色空间转换，成本随条数线性放大；
- 批量化后转换成本只与图像像素数相关，与文本条数无关——这是逐帧标注（每帧画检测标签/状态文案）能承受的关键。

工程化要点：

1. **字体探测 + 缓存**：按候选路径表探测系统 CJK 字体（Windows simhei/msyh、Linux wqy/noto/droid、macOS PingFang），结果模块级缓存；字体对象按 `(路径, 字号)` lru_cache，避免逐帧重新解析字体文件。
2. **描边**：`stroke_width` + 黑色描边，保证亮暗背景都可读——监控画面背景不可控，这是必需项。
3. **降级**：探测不到字体时返回原图 + debug 日志，绝不抛错（服务不能因展示层挂掉）。
4. **职责边界**：画框/多边形等几何绘制继续用 cv2（两者效果相当），PIL 只接管文字。

该方案已沉淀为 vrtoolkit `utils/text.py`（`find_cjk_font` / `draw_cjk_texts`）。

## 性能实测

### 中文绘制（含往返，3 条文本）

| 分辨率 | 纯 BGR↔PIL 往返 | 画 3 条中文 | cv2.putText×3 对照 |
|---|---|---|---|
| 768×576 | 1.1ms | 5.9ms | 0.02ms |
| 1280×720 | 2.1ms | 7.1ms | 0.02ms |
| 1920×1080 | 4.7ms | 9.6ms | 0.02ms |
| 5472×3648（20MP） | ~58ms | ~37-58ms | 0.12ms |

规律：**成本随像素线性**，约 2.9µs/MP；文本栅格化（含描边翻倍渲染）占另一半，与条数基本无关。cv2.putText 快 300 倍但画不了中文——没有可比性。

### 20MP → 显示尺寸的 resize

| 插值 | 耗时（→1080p） | 说明 |
|---|---|---|
| **INTER_AREA** | **5.8ms** | 大比例缩小首选：平均池化，无摩尔纹 |
| INTER_LINEAR | 0.6ms | 快 10 倍，但细密纹理（如二维码）走样 |
| INTER_NEAREST | 0.2ms | 质量差 |

→ 720p 同量级（5.4ms）。成本主要取决于**源图**像素数。

## 大图（20MP）的正确姿势：解析与显示分离

20MP 相机（如 5472×3648 工业相机）的正确链路是**两条路径分离**：同一张原图分成解析与显示两路，各走各的，互不拖累。

| 路径 | 做什么 | 耗时量级 | 要不要画标注 |
|---|---|---|---|
| 解析路径 | 全图解码（如 zxing）、推理（如 YOLO） | 数百 ms | 不画——标注会污染输入且拖慢主链路 |
| 显示路径 | INTER_AREA 缩到 1080p → 中文标注 → MJPEG/截图 | 6 ms + ~10 ms ≈ 16 ms/帧 | 在缩小后的图上画 |

- 显示链路总预算 **≈16ms/帧**，对 10fps MJPEG 完全无压力；
- 解析路径（如 zxing 全图解码数百 ms、YOLO 推理）完全不被展示开销拖累；
- 千万不要在 20MP 原图上画字再缩小——既慢 4 倍又浪费。

## 结论

1. Python + OpenCV 生态画中文，PIL 单次往返就是事实标准方案（freetype 轮子缺失）；
2. 批量单往返 + 字体/字号缓存把成本钉在"与文本条数无关、随像素线性"；
3. 大图场景先缩后画，标注成本与相机分辨率解耦；
4. 标注只发生在展示路径，绝不进检测主链路。

## 相关

- yolo-algorithm-principles（个人知识库页，未随本仓库迁移） — 检测侧的推理原理
- [opencv-cuda-parallel-access](practice-cuda-parallel-access.md) — OpenCV GPU 侧的另一条性能路线
- [opencv-session2-core-operations](session-2-core-operations.md) — cv2 基础操作体系
