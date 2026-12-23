---
title: OpenCV 学习阶梯
source_vault: NoteZone/learning/opencv/02-ladder.md
source_mtime: 2026-12-23T15:27
tags: [learning, opencv, ladder, cv]
---

> 本页迁自个人知识库 NoteZone（`learning/opencv/02-ladder.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

> 适配背景：工业视觉工程师，目标是用 OpenCV 解决产线上的实际检测和对位问题

## Level 1: 零基础入门 — "能读图能显示"

### 能力描述
能在 Python/C++ 中搭建 OpenCV 环境，完成图像的读取、显示、保存和最基本的像素操作。理解 BGR 通道顺序和 ndarray/Mat 数据模型。

### 里程碑
用一张工业零件照片，完成：读取 → 转灰度 → 裁剪 ROI → 绘制矩形标注 → 保存输出。

### 动手练习
```
拍摄/找一张工业零件照片，完成：
1. imread 读入，imshow 显示
2. 转灰度并保存
3. 用 Rect 裁剪出零件区域 (ROI)
4. 在原图上用 rectangle/circle/putText 标注检测区域（putText 画不了中文，中文标注的渲染方案与耗时实测见 [opencv-cjk-text-rendering](practice-cjk-text-rendering.md)）
5. 将标注后的图保存为新文件
```

---

## Level 2: 基础处理 — "能预处理能分割"

### 能力描述
掌握图像预处理 pipeline：颜色空间转换、滤波去噪、阈值分割、形态学操作、边缘检测。能根据噪声类型和光照条件选择合适的预处理策略。

### 里程碑
给一张光照不均的金属表面图，设计预处理 pipeline 提取出划痕/缺陷区域，输出干净的二值化掩膜。

### 动手练习
```
金属表面缺陷检测预处理：
1. 输入：光照不均的金属表面图
2. 先用 CLAHE 做自适应直方图均衡化改善光照
3. Gaussian 模糊去高频噪声
4. 自适应阈值分割 (adaptiveThreshold)
5. 形态学开运算去掉小噪点
6. Canny 边缘检测提取缺陷轮廓
7. 对比不同参数的效果，理解每个参数的影响
```

**关键理解点**：
- 为什么先滤波再阈值？（减少噪声干扰）
- 为什么用自适应阈值？（全局阈值无法应对光照不均）
- 开运算 vs 闭运算选哪个？（开运算去小点，闭运算填小洞）

---

## Level 3: 特征与检测 — "能检测能测量"

### 能力描述
能使用轮廓分析、Blob 检测、Hough 变换、特征匹配来检测和定位物体。能测量零件尺寸、检测孔位、做模板匹配对位。能阅读 OpenCV 官方文档自学新函数。

### 里程碑
完成一个零件孔位检测项目：输入零件图 → 输出每个孔的圆心坐标、半径、数量。处理多尺度、部分遮挡的情况。

### 动手练习
```
工业零件孔位检测（综合项目）：
1. 输入：带多个圆孔的金属零件图
2. 预处理：灰度 → 滤波 → 自适应阈值
3. HoughCircles 检测所有圆孔
4. 轮廓分析验证：面积/圆度过滤误检
5. 输出每个孔的 (cx, cy, r)
6. 挑战：调整参数使在以下场景都能工作：
   a) 不同光照条件
   b) 孔的大小不一致
   c) 孔被部分遮挡

进阶：
7. 用 SIFT/ORB 特征匹配做零件模板定位
8. 用 matchTemplate 做快速粗定位，再用 Hough 精定位
```

---

## Level 4: 标定与 3D — "能给机器人引导"

### 能力描述
掌握相机标定全流程（内参 + 畸变），能用 solvePnP 做姿态估计，理解像素坐标到世界坐标的转换链。能完成手眼标定的视觉端准备工作。

### 里程碑
用你的工业相机 + 棋盘格完成完整标定，测量出内参矩阵和畸变系数，然后对已知尺寸的目标做 PnP 求解，输出旋转向量和平移向量。

### 动手练习
```
完整的视觉引导基础 pipeline：
1. 标定阶段：
   a) 打印棋盘格 (9x6 内角点)
   b) 从 15+ 个不同角度拍照
   c) findChessboardCorners → cornerSubPix 精细化
   d) calibrateCamera 得到内参 mtx + 畸变 dist
   e) 验证重投影误差 < 0.5px

2. 畸变校正：
   a) undistort 校正图像
   b) 对比校正前后，观察边缘区域变化

3. PnP 姿态估计：
   a) 在标定后的图像上找 4+ 个已知世界坐标的点
   b) solvePnP 求解 rvec + tvec
   c) 验证：用 rvec/tvec 投影回图像，和实际像素对比

4. 进阶思考：
   a) 如果要给 AUBO 机器人做手眼标定，还需要什么？
   b) 像素精度 vs 空间精度的关系？
```

---

## Level 5: CUDA 加速与系统级集成 — "能部署产线"

### 能力描述
能在 Jetson 上构建 GPU 加速的视觉检测 pipeline，将 OpenCV CUDA 模块与 DNN 推理结合，实现多流并行处理。能做 latency budget 分析，知道哪里是瓶颈。

### 里程碑
构建一个实际可用的产线 pipeline：YOLO 目标检测 (DNN+CUDA) → ROI 提取 → GPU Hough 圆检测 → 输出坐标。端到端在 GPU 上完成，不回退 CPU。

### 动手练习
```
YOLO + Hough 多流 GPU Pipeline（综合项目）：

1. YOLO 检测阶段 (DNN + CUDA)：
   a) readNetFromONNX 加载 YOLOv8
   b) setPreferableBackend(CUDA)
   c) blobFromImage 预处理
   d) forward → NMS 后处理
   e) 得到检测框 (ROI)

2. ROI 区域 GPU 处理：
   a) GpuMat 从 YOLO 输入图直接裁剪 ROI
   b) cuda.cvtColor → cuda.GaussianBlur → cuda.threshold
   c) cuda.HoughCircles 检测圆孔
   d) 不回 CPU，直接在 GPU 上完成

3. 多流并行：
   a) 创建 2-3 个 cuda.Stream
   b) 帧 N+1 的 upload 和帧 N 的 compute 重叠
   c) 测量 throughput 提升

4. Latency Budget 分析：
   a) 计时每个阶段：upload / blobFromImage / YOLO forward / Hough / download
   b) 画出时间线，找瓶颈
   c) 优化方案：batch inference? 降低分辨率? 量化?

5. 工程化：
   a) 异常帧处理（检测失败时怎么办）
   b) 多线程/多进程架构
   c) 和机器人通信（坐标输出、时序同步）
```

---

## 各级别核心能力矩阵

| 能力维度 | L1 | L2 | L3 | L4 | L5 |
|----------|----|----|----|----|-----|
| 图像 I/O | ✅ | ✅ | ✅ | ✅ | ✅ |
| 滤波/阈值 | ❌ | ✅ | ✅ | ✅ | ✅ |
| 形态学 | ❌ | ✅ | ✅ | ✅ | ✅ |
| 轮廓/Hough | ❌ | ❌ | ✅ | ✅ | ✅ |
| 特征匹配 | ❌ | ❌ | ✅ | ✅ | ✅ |
| 相机标定 | ❌ | ❌ | ❌ | ✅ | ✅ |
| PnP/3D | ❌ | ❌ | ❌ | ✅ | ✅ |
| DNN 推理 | ❌ | ❌ | ❌ | ❌ | ✅ |
| CUDA 加速 | ❌ | ❌ | ❌ | ❌ | ✅ |
| Pipeline 设计 | ❌ | ❌ | ❌ | ❌ | ✅ |

## 自评校准

- **L1→L2 过关标志**：不查文档能写出 imread → filter → threshold → findContours 的完整 pipeline
- **L2→L3 过关标志**：能独立选择预处理策略应对不同光照/材质/噪声条件
- **L3→L4 过关标志**：能阅读 OpenCV 官方 C++ 文档，理解参数原理而非盲目调参
- **L4→L5 过关标志**：有实际部署经验，做过 latency 分析和优化
