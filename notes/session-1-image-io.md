---
title: OpenCV Session 1 — 图像 I/O 与数据模型
source_vault: NoteZone/concepts/opencv-session1-image-io.md
source_mtime: 2026-12-22T15:19
tags: [opencv, cv, coding/python]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-session1-image-io.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

OpenCV 眼中的图像就是一个三维数组：前两维是高和宽，第三维是通道。灰度图只有一个通道，彩色图至少三个。后面所有操作都建立在这个模型上。

## ndarray 内存布局：HWC + uint8

OpenCV-Python 中图像是 `numpy.ndarray`，形状 `(H, W, C)`，高在前宽在后：

```python
img = cv2.imread("photo.jpg")
img.shape   # (480, 640, 3)  → 480行(高) x 640列(宽) x 3通道
img.dtype   # uint8           → 每个通道 0-255
```

访问像素是 `img[y, x]`——先行后列，先 y 后 x，和直觉上的 `(x, y)` 反过来。这个搞反了是新手最常见的 bug：

```python
pixel = img[100, 200]       # 取第100行第200列的像素 → [B, G, R]
img[100, 200] = [0, 0, 255] # 把这个像素涂红
```

## BGR 通道顺序

OpenCV 用 BGR 不是 RGB，是早期的摄像头厂商约定。坑在于：

- `cv2.imread()` 读出来是 BGR
- `matplotlib.imshow()` 期望 RGB，直接显示颜色会反
- 转换：`cv2.cvtColor(img, cv2.COLOR_BGR2RGB)`

![opencv-s1-bgr-rgb](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s1-bgr-rgb.png)

灰度图 shape 是 `(H, W)`，没有通道维。`imread` 第二参数控制读取方式：

| 参数 | 含义 |
|------|------|
| `cv2.IMREAD_COLOR` | 默认，强制 3 通道 BGR |
| `cv2.IMREAD_GRAYSCALE` | 强制单通道灰度 |
| `cv2.IMREAD_UNCHANGED` | 原样读（含 alpha 通道） |

## 读写显示三件套

```python
import cv2

img = cv2.imread("photo.jpg", cv2.IMREAD_COLOR)  # 读
cv2.imshow("window", img)                         # 显示
cv2.waitKey(0)                                    # 等按键，0=无限等
cv2.destroyAllWindows()                           # 关窗
cv2.imwrite("output.jpg", img)                    # 存
```

`waitKey(0)` 无限等待直到按键，`waitKey(1)` 等 1ms 就继续。实时视频流用 `waitKey(1)`，单图查看用 `waitKey(0)`。

## CPU 与 GPU 数据传输

数据在 CPU 中只能用 CPU 处理。上传到 GPU 后可以用 GPU 并行计算加速，代价是传输耗时。

![opencv-s1-gpumat-transfer](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s1-gpumat-transfer.png)

关键原则：数据一旦传上 GPU，尽量在上面做完所有操作再传回来。每个操作都来回倒，反而比纯 CPU 慢。这也是 OpenCV CUDA 模块设计成流水线（stream）模式的原因——多个核函数在 GPU 上排队连续执行，中间不回 CPU。

```python
# GpuMat 基本操作
gpu_img = cv2.cuda_GpuMat()
gpu_img.upload(cpu_img)       # CPU → GPU
# ... GPU 上处理 ...
result = gpu_img.download()   # GPU → CPU
```

验证 CUDA 支持：

```python
print(cv2.cuda.getCudaEnabledDeviceCount())  # > 0 说明 CUDA 可用
```

## 复习要点

1. shape 是 `(H, W, C)`，访问像素 `img[y, x]` 先行后列
2. BGR 不是 RGB，给 matplotlib 显示前要转换
3. GpuMat upload/download 是性能瓶颈，尽量批量操作
4. `waitKey(0)` 等待按键，`waitKey(1)` 用于实时循环

## 关联

- [opencv-session2-core-operations](session-2-core-operations.md) — ROI、颜色空间、几何变换
- [opencv-session3-filtering-enhancement](session-3-filtering-enhancement.md) — 滤波与增强
- [opencv-session6-feature-detection](session-6-feature-detection.md) — 边缘、角点、特征匹配
- math-foundations（个人知识库页，未随本仓库迁移） — 涉及的数学概念详解
