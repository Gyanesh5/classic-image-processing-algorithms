---
title: OpenCV 系统学习路线图
source_vault: NoteZone/learning/opencv/00-roadmap.md
source_mtime: 2026-11-26T01:26
tags: [learning, opencv, cv, roadmap]
---

> 本页迁自个人知识库 NoteZone（`learning/opencv/00-roadmap.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

> 适配背景：工业视觉工程师，Python/C++/OpenCV/CUDA 技术栈，Jetson Orin Nano + OpenCV 4.12

## 核心 20% 概念清单（驱动 80% 实际产出的杠杆点）

### 1. 图像 I/O 与基本操作 (core + imgcodecs)
**为什么是杠杆**：所有视觉项目都从"读图→处理→显示/保存"开始。理解 Mat/np.ndarray 的内存布局、通道顺序 (BGR)、数据类型 (uint8/float32) 是一切的基础。
**工业类比**：就像机器人控制中的坐标系建立——没有正确的坐标系，后面所有计算都是错的。

### 2. 图像处理基础 (imgproc)
**为什么是杠杆**：滤波、阈值、形态学操作是视觉预处理的核心。工业场景中 80% 的检测任务都依赖这些基础操作来提取 ROI。
**关键子模块**：颜色空间转换 → 滤波 (Gaussian/Median/Bilateral) → 阈值分割 → 形态学 → 边缘检测 → 轮廓

### 3. 特征检测与匹配 (features2d)
**为什么是杠杆**：模板匹配、角点检测、特征描述子是工业对位、缺陷检测的基础。Hough 圆检测就是你正在用的。
**工业类比**：像在两条传送带上找同一个零件的对应孔位——特征匹配就是在图像间找对应关系。

### 4. 相机标定与 3D 几何 (calib3d)
**为什么是杠杆**：视觉引导机器人的核心。像素坐标→世界坐标的转换、手眼标定、畸变校正都依赖这一模块。
**关键接口**：`calibrateCamera` → `undistort` → `solvePnP` → 手眼标定

### 5. DNN 模块与 CUDA 加速 (dnn + cuda)
**为什么是杠杆**：YOLO 推理、深度学习模型部署、GPU 加速——直接关系到你 Jetson 上的多流 pipeline。
**关键接口**：`dnn.readNet` → `setPreferableBackend(DNN_BACKEND_CUDA)` → `cuda.GpuMat` → `cvtColor` GPU 版本

---

## 10 节学习计划（每节 2 小时）

### Session 1: 环境搭建与图像 I/O
- **目标**：在 Jetson Orin Nano 上验证 OpenCV 4.12 CUDA build，掌握基本图像读写
- **学习内容**：
  - 验证 CUDA 支持：`print(cv2.cuda.getCudaEnabledDeviceCount())`
  - `imread` / `imwrite` / `imshow` / `waitKey`
  - Mat/ndarray 内存模型：BGR vs RGB、HWC vs CHW、uint8 vs float32
  - `GpuMat` 基本操作：`upload()` / `download()` / GPU 上基本运算
- **推荐资源**：[OpenCV-Python 官方教程 - Introduction](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html) + [LearnOpenCV Getting Started](https://learnopencv.com/getting-started-with-opencv/)
- **5 题复习**：
  1. OpenCV 默认的颜色通道顺序是什么？为什么和 matplotlib 不同？
  2. `imread` 的第二个参数 `flags` 有哪几种常用值？默认是什么？
  3. `GpuMat` 和普通 `Mat/ndarray` 的数据存储在哪里？如何互相转换？
  4. `waitKey(0)` 和 `waitKey(1)` 的区别是什么？
  5. 如何查看当前 OpenCV build 是否包含 CUDA 和 cuDNN 支持？

### Session 2: 图像基本操作与 ROI
- **目标**：像素访问、ROI 提取、颜色空间、几何变换
- **学习内容**：
  - 像素访问：`img[y,x]` vs `img.at<>()` (C++)
  - ROI：切片、`Rect()`、`mask` 操作
  - 颜色空间：BGR ↔ HSV ↔ GRAY ↔ LAB，何时用哪个
  - 几何变换：`resize`、`warpAffine`、`getRotationMatrix2D`、透视变换 `getPerspectiveTransform`
- **推荐资源**：[LearnOpenCV - Color Spaces](https://learnopencv.com/color-spaces-in-opencv-cpp-python/) + [官方 Core Operations](https://docs.opencv.org/4.x/d7/d16/tutorial_py_table_of_contents_core.html)
- **5 题复习**：
  1. HSV 空间中 H/S/V 各自的取值范围？为什么做颜色检测时通常用 HSV？
  2. `resize` 的 `INTER_LINEAR` vs `INTER_CUBIC` vs `INTER_NEAREST` 分别适用于什么场景？
  3. 仿射变换和透视变换的区别？各自需要几个控制点？
  4. 在 Python 中，`img[100:200, 100:200]` 选出的是什么区域？
  5. 如何用 mask 做条件性的像素修改（只修改 ROI 内的像素）？

### Session 3: 图像滤波与增强
- **目标**：理解卷积核原理，掌握各类滤波器
- **学习内容**：
  - 线性滤波：Box / Gaussian / 自定义 kernel → `filter2D`
  - 非线性滤波：Median / Bilateral
  - 形态学操作：腐蚀、膨胀、开闭运算、形态学梯度
  - 直方图：`calcHist` / `equalizeHist` / CLAHE
- **推荐资源**：[LearnOpenCV - Image Filtering](https://learnopencv.com/image-filtering-using-convolution-in-opencv/)
- **5 题复习**：
  1. Gaussian 滤波的 sigma 调大/调小对图像有什么影响？kernel size 和 sigma 的关系？
  2. Bilateral 滤波为什么能"保边去噪"？它比 Gaussian 慢多少？
  3. 开运算和闭运算分别适用于什么缺陷检测场景？
  4. Median 滤波为什么特别适合去除椒盐噪声？
  5. CLAHE 比 `equalizeHist` 好在哪里？`clipLimit` 参数的作用？

### Session 4: 阈值分割与边缘检测
- **目标**：二值化、自适应阈值、Canny、梯度算子
- **学习内容**：
  - 全局阈值：`threshold()` 及各种 flag (BINARY / OTSU / TRIANGLE)
  - 自适应阈值：`adaptiveThreshold()` (MEAN / GAUSSIAN)
  - Canny 边缘检测：完整流程（Gaussian → Sobel → NMS → 双阈值）
  - Sobel / Laplacian / Scharr 算子
- **推荐资源**：[LearnOpenCV - Thresholding](https://learnopencv.com/image-thresholding-in-opencv/) + [LearnOpenCV - Edge Detection](https://learnopencv.com/edge-detection-using-opencv/)
- **5 题复习**：
  1. OTSU 和 TRIANGLE 阈值算法分别适用于什么样的直方图分布？
  2. `adaptiveThreshold` 的 `blockSize` 调大/调小有什么影响？
  3. Canny 的双阈值 (T_low, T_high) 如何影响检测结果？常用比例是多少？
  4. Sobel 算子为什么需要分别计算 x 和 y 方向？
  5. 工业场景中，阈值分割 + 形态学 + 轮廓提取是最经典的 pipeline，为什么？

### Session 5: 轮廓分析与 Blob 检测
- **目标**：轮廓提取、形状分析、Blob 检测
- **学习内容**：
  - `findContours()` / `drawContours()`：RETR_TREE / CHAIN_APPROX_SIMPLE
  - 轮廓特征：面积、周长、外接矩形、最小外接圆、凸包、近似多边形
  - `approxPolyDP()` 做形状识别（圆/方/三角）
  - SimpleBlobDetector 参数详解
- **推荐资源**：[LearnOpenCV - Contour Detection](https://learnopencv.com/contour-detection-using-opencv/) + [LearnOpenCV - Blob Detection](https://learnopencv.com/blob-detection-using-opencv/)
- **5 题复习**：
  1. `findContours` 在 OpenCV 3.x 和 4.x 中返回值有什么不同？
  2. `CHAIN_APPROX_SIMPLE` 和 `CHAIN_APPROX_NONE` 的区别？
  3. 如何计算一个轮廓的面积和周长？面积的单位是什么？
  4. `approxPolyDP` 的 `epsilon` 参数如何选择？它和轮廓周长的关系？
  5. Blob detector 的 `minArea` / `maxArea` 和 `minCircularity` 在实际检测中怎么配？

### Session 6: 特征检测与模板匹配
- **目标**：角点、特征描述子、模板匹配
- **学习内容**：
  - Harris / Shi-Tomasi 角点检测
  - SIFT / ORB 特征检测与描述（SIFT 专利已过期，4.4+ 免费使用）
  - BFMatcher / FLANN 特征匹配
  - `matchTemplate()`：TM_SQDIFF / TM_CCORR / TM_CCOEFF
- **推荐资源**：[官方 Feature Detection Tutorial](https://docs.opencv.org/4.x/d2/d29/tutorial_py_table_of_contents_feature2d.html)
- **5 题复习**：
  1. SIFT 和 ORB 在速度和精度上的 trade-off？工业实时场景选哪个？
  2. `matchTemplate` 的 6 种方法中，TM_CCOEFF_NORMED 为什么最常用？
  3. 特征匹配后的 RANSAC 过滤是什么？为什么要做？
  4. Harris 角点检测的 k 参数代表什么？
  5. FLANN 比 BFMatcher 快在哪里？它的近似最近邻是什么意思？

### Session 7: Hough 变换与几何检测
- **目标**：直线检测、圆检测（你正在用的）
- **学习内容**：
  - Hough 直线：`HoughLines()` (标准) vs `HoughLinesP()` (概率)
  - Hough 圆：`HoughCircles()` 参数详解
  - 拟合：`fitLine()` / `fitEllipse()` / `minAreaRect()`
  - 工业应用：零件孔位检测、边缘定位、对齐检测
- **推荐资源**：官方文档 + [你正在读的 Packt CUDA/OpenCV 书](https://www.packtpub.com)
- **5 题复习**：
  1. `HoughCircles` 的 `param1` (Canny high threshold) 和 `param2` (accumulator threshold) 如何影响检测结果？
  2. `minDist` 参数的作用？为什么必须设置？
  3. 概率 Hough (`HoughLinesP`) 比标准 Hough 快在哪里？
  4. `dp` 参数（累加器分辨率倒数）调大/调小有什么影响？
  5. Hough 圆检测的局限性？什么情况下检测不到圆？

### Session 8: 相机标定与 3D 几何
- **目标**：内参标定、畸变校正、PnP 求解
- **学习内容**：
  - 标定流程：`findChessboardCorners` → `calibrateCamera` → `undistort`
  - 畸变模型：径向 (k1-k6) + 切向 (p1-p2)
  - `solvePnP()`：像素坐标 → 世界坐标的姿态估计
  - 手眼标定概念（calib3d 不直接提供，但理解 PnP 是基础）
- **推荐资源**：[官方 Camera Calibration Tutorial](https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html)
- **5 题复习**：
  1. 标定时为什么需要从不同角度拍棋盘格？最少需要多少张？
  2. 内参矩阵中 fx/fy 和 cx/cy 的物理含义？
  3. 径向畸变的 k1/k2/k3 参数调大代表什么？什么镜头畸变大？
  4. `solvePnP` 需要哪些输入？输出是什么？
  5. 工业场景中，为什么标定精度直接决定视觉引导机器人的精度？

### Session 9: DNN 模块与 YOLO 推理
- **目标**：用 OpenCV DNN 模块跑深度学习模型
- **学习内容**：
  - `dnn.readNetFromONNX()` / `readNetFromDarknet()` / `readNetFromTensorflow()`
  - 前处理：`blobFromImage()` (resize/normalize/swapRB/crop)
  - 后处理：NMS (`NMSBoxes()`)、置信度过滤
  - CUDA 后端配置：`setPreferableBackend(DNN_BACKEND_CUDA)` + `setPreferableTarget(DNN_TARGET_CUDA)`
  - 实际示例：YOLOv8 ONNX 推理
- **推荐资源**：[LearnOpenCV - DNN Definitive Guide](https://learnopencv.com/deep-learning-with-opencvs-dnn-module-a-definitive-guide/)
- **5 题复习**：
  1. `blobFromImage` 的 4 个核心参数 (scalefactor, size, mean, swapRB) 分别做什么？
  2. DNN 模块的 CUDA 后端和 OpenCV CUDA 模块 (`cv2.cuda`) 是什么关系？
  3. NMS 的 IOU 阈值如何影响检测结果？
  4. YOLOv8 的输出张量形状是什么？如何解析？
  5. 为什么在 Jetson 上 OpenCV DNN 可能比原生 TensorRT 慢？

### Session 10: CUDA 加速与多流 Pipeline
- **目标**：构建 YOLO + Hough 的 GPU pipeline
- **学习内容**：
  - `cv2.cuda` 模块：`GpuMat` 全流程操作
  - GPU 上可用的操作：`cvtColor` / `resize` / `GaussianBlur` / `threshold` / `Canny` / `HoughCircles`
  - CUDA Stream：`cv2.cuda.Stream` 多流并行
  - 数据流转：CPU → GPU upload → GPU 处理 → GPU download → CPU
  - 实际项目：YOLO 检测 (DNN+CUDA) + ROI 区域 Hough 圆检测 (cuda) 多流 pipeline
- **推荐资源**：[你正在读的 Packt 书](https://www.packtpub.com) + [PyImageSearch DNN CUDA](https://pyimagesearch.com/2020/02/03/how-to-use-opencvs-dnn-module-with-nvidia-gpus-cuda-and-cudnn/)
- **5 题复习**：
  1. 哪些 imgproc 操作有 CUDA 实现？哪些没有？（如何查？）
  2. `GpuMat` 的 `upload/download` 是同步还是异步的？如何利用 Stream 做重叠？
  3. 多流 pipeline 中，如何安排 upload / compute / download 来实现流水线并行？
  4. GPU 版 `HoughCircles` 和 CPU 版的接口有什么不同？
  5. 实际项目中，CPU-GPU 数据传输延迟 vs GPU 计算时间，如何做 latency budget 分析？

---

## 学习策略建议

1. **不要只看 Python**：C++ 接口理解有助于阅读源码和性能优化，尤其 Jetson 上
2. **每个概念都用真实图片做实验**：从简单测试图 → 工业零件图逐步进阶
3. **CUDA 贯穿始终**：你已经在用 CUDA，每学一个操作都查一下是否有 GPU 版本
4. **DNN 从 YOLO 入手**：你有实际项目需求，学了马上能用到
5. **标定从实际开始**：用你的工业相机和棋盘格做一次完整标定流程
