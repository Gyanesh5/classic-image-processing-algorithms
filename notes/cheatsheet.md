---
title: OpenCV 速查表
source_vault: NoteZone/learning/opencv/01-cheatsheet.md
source_mtime: 2026-12-22T13:00
tags: [learning, opencv, cheatsheet, cv]
---

> 本页迁自个人知识库 NoteZone（`learning/opencv/01-cheatsheet.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

## 模块结构一览

| 模块 | 职责 |
|---|---|
| `core` | 数据结构、数组操作、绘图 |
| `imgproc` | 滤波、几何变换、阈值、形态学、轮廓 |
| `imgcodecs` | 图像读写（`imread`/`imwrite`） |
| `videoio` | 视频捕获/录制 |
| `highgui` | 窗口、鼠标、Trackbar |
| `video` | 光流、背景建模、跟踪 |
| `calib3d` | 相机标定、立体视觉、PnP |
| `features2d` | 角点、SIFT/ORB、描述子匹配 |
| `dnn` | 深度学习推理（ONNX/Darknet/TF） |
| `objdetect` | Haar/HOG 检测 |
| `cuda*` | GPU 加速（`GpuMat` + CUDA 算子） |
| `stitching` | 图像拼接全景 |

## 图像 I/O

```python
img = cv2.imread('test.png')           # 默认 BGR, uint8, 3通道
img_gray = cv2.imread('test.png', 0)   # 灰度
img_unchanged = cv2.imread('test.png', -1)  # 含 alpha
cv2.imwrite('out.png', img)             # 保存
```

## 颜色空间转换

```
BGR → RGB:    cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
BGR → HSV:    cv2.cvtColor(img, cv2.COLOR_BGR2HSV)    # H:0-180, S:0-255, V:0-255
BGR → GRAY:   cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
BGR → LAB:    cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
```
> ⚠️ OpenCV HSV 的 H 范围是 0-179 (不是 0-360)，S/V 是 0-255

## 几何变换

```
缩放:   cv2.resize(img, (w,h), interpolation=cv2.INTER_LINEAR)
旋转:   M = cv2.getRotationMatrix2D(center, angle, scale)
        cv2.warpAffine(img, M, (w,h))
仿射:   M = cv2.getAffineTransform(pts_src, pts_dst)  # 需3个点
透视:   M = cv2.getPerspectiveTransform(pts_src, pts_dst)  # 需4个点
        cv2.warpPerspective(img, M, (w,h))
翻转:   cv2.flip(img, flipCode)  # 0=垂直, 1=水平, -1=两者
```

## 滤波速查

| 滤波器 | 接口 | 适用场景 | 关键参数 |
|--------|------|----------|----------|
| Gaussian | `cv2.GaussianBlur(img, (k,k), sigma)` | 通用高斯去噪 | ksize(奇数), sigma |
| Median | `cv2.medianBlur(img, k)` | 椒盐噪声 | ksize(奇数) |
| Bilateral | `cv2.bilateralFilter(img, d, sigmaColor, sigmaSpace)` | 保边去噪 | d, sigmaColor, sigmaSpace |
| Box | `cv2.blur(img, (k,k))` | 快速均值模糊 | ksize |
| 自定义 | `cv2.filter2D(img, -1, kernel)` | 卷积核自定义 | kernel |

## 阈值分割

```python
# 全局阈值
ret, binary = cv2.threshold(gray, thresh, 255, cv2.THRESH_BINARY)
# OTSU 自动阈值
ret, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
# 自适应阈值
binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv2.THRESH_BINARY, blockSize, C)
```

## 形态学操作

```python
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5,5))

cv2.erode(img, kernel, iterations=1)       # 腐蚀：缩小白色区域
cv2.dilate(img, kernel, iterations=1)      # 膨胀：扩大白色区域
cv2.morphologyEx(img, cv2.MORPH_OPEN, kernel)   # 开 = 腐蚀+膨胀：去小点
cv2.morphologyEx(img, cv2.MORPH_CLOSE, kernel)  # 闭 = 膨胀+腐蚀：填小洞
cv2.morphologyEx(img, cv2.MORPH_GRADIENT, kernel) # 梯度：边缘
```

## 边缘检测

```python
edges = cv2.Canny(gray, threshold1, threshold2)  # T1 < T2, 推荐 1:2 或 1:3

# Sobel
grad_x = cv2.Sobel(gray, cv2.CV_16S, 1, 0, ksize=3)
grad_y = cv2.Sobel(gray, cv2.CV_16S, 0, 1, ksize=3)
```

## 轮廓分析

```python
contours, hierarchy = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
# ⚠️ OpenCV 4.x: 返回 2 个值 (contours, hierarchy)，不是 3 个

for c in contours:
    area = cv2.contourArea(c)
    peri = cv2.arcLength(c, True)
    x, y, w, h = cv2.boundingRect(c)
    rect = cv2.minAreaRect(c)       # 旋转外接矩形
    (cx, cy), r = cv2.minEnclosingCircle(c)
    hull = cv2.convexHull(c)
    approx = cv2.approxPolyDP(c, 0.02 * peri, True)  # 多边形近似
```

## 特征检测速查

```python
# SIFT (4.4+ 免费)
sift = cv2.SIFT_create(nfeatures=500)
kp, des = sift.detectAndCompute(gray, None)

# ORB (快速，专利免费)
orb = cv2.ORB_create(nfeatures=500)
kp, des = orb.detectAndCompute(gray, None)

# Harris 角点
dst = cv2.cornerHarris(gray, blockSize, ksize, k)

# 模板匹配
result = cv2.matchTemplate(img, template, cv2.TM_CCOEFF_NORMED)
min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

# 特征匹配
bf = cv2.BFMatcher(cv2.NORM_L2, crossCheck=True)
matches = bf.match(des1, des2)
```

## Hough 变换

```python
# 直线
lines = cv2.HoughLinesP(edges, rho, theta, threshold, minLineLength, maxLineGap)
# 圆
circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp, minDist,
                           param1=Canny_high, param2=accumulator_thresh,
                           minRadius, maxRadius)
```

| 参数 | 含义 | 调大效果 |
|------|------|----------|
| dp | 累加器分辨率 (1=同分辨率) | 检测更快但粗略 |
| minDist | 圆心间最小距离 | 减少重叠圆 |
| param1 | Canny 高阈值 | 边缘要求更严格 |
| param2 | 累加器阈值 | 检测更严格（检出少但误检少） |

## 相机标定

```python
ret, corners = cv2.findChessboardCorners(gray, (9,6), None)
ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, gray.shape[::-1])
undistorted = cv2.undistort(img, mtx, dist)
# PnP 求解姿态
ret, rvec, tvec = cv2.solvePnP(obj_points, img_points, mtx, dist)
```

## DNN 推理

```python
net = cv2.dnn.readNetFromONNX('model.onnx')
net.setPreferableBackend(cv2.dnn.DNN_BACKEND_CUDA)
net.setPreferableTarget(cv2.dnn.DNN_TARGET_CUDA)

blob = cv2.dnn.blobFromImage(img, 1/255.0, (640,640), swapRB=True)
net.setInput(blob)
output = net.forward(net.getUnconnectedOutLayerNames())
# 后处理: NMS
indices = cv2.dnn.NMSBoxes(boxes, confidences, conf_thresh, nms_thresh)
```

## CUDA (GpuMat) 速查

```python
# 上传到 GPU
gpu_img = cv2.cuda_GpuMat()
gpu_img.upload(cpu_img)

# GPU 操作
gpu_gray = cv2.cuda.cvtColor(gpu_img, cv2.COLOR_BGR2GRAY)
gpu_blur = cv2.cuda_GaussianBlur(gpu_gray, (5,5), 1.0)
gpu_edges = cv2.cuda.Canny(gpu_blur, 50, 150)

# 下载回 CPU
result = gpu_edges.download()

# CUDA Stream 多流并行
stream1 = cv2.cuda.Stream()
gpu_img.upload(cpu_img, stream=stream1)
```

## BGR vs RGB 速记

```
OpenCV 默认: BGR
matplotlib:  RGB
PIL:         RGB
imwrite:     按 BGR 保存，文件正常

→ 用 plt.imshow 时必须先 BGR→RGB 转换！
→ blobFromImage 用 swapRB=True 自动转
```

## 常用数据类型

| 场景 | dtype | 范围 |
|------|-------|------|
| 普通图像 | uint8 | 0-255 |
| 深度学习输入 | float32 | 0.0-1.0 |
| HDR/深度图 | float32/uint16 | 全范围 |
| 掩膜 | uint8 | 0 或 255 |
| 标签矩阵 | int32 | 类别 ID |
