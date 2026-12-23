---
title: OpenCV Session 3 — 图像滤波与增强
source_vault: NoteZone/concepts/opencv-session3-filtering-enhancement.md
source_mtime: 2026-12-22T15:19
tags: [opencv, cv, coding/python]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-session3-filtering-enhancement.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

工业检测 80% 的时间花在预处理上。预处理的核心是滤波（去噪/平滑）和增强（改善对比度），决定了后面阈值分割和轮廓提取能不能做。

## 卷积 — 一切滤波的数学本质

卷积核（kernel）就是一个在图像上滑动的小窗口。每到一个位置，把窗口内像素做加权求和，结果替换中心像素。

![opencv-s3-convolution-demo](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s3-convolution-demo.png)

上图用 3×3 锐化核 `[0,-1,0; -1,5,-1; 0,-1,0]` 演示：核覆盖的 9 个像素分别乘以核对应位置的权重，加起来就是输出像素值。边缘两侧的像素差异被放大，所以输出图中边缘更锐利。

## 线性滤波

```python
# Box filter — 均值模糊
blur = cv2.blur(img, (5, 5))

# Gaussian blur — 加权均值，越远权重越低
gauss = cv2.GaussianBlur(img, (5, 5), sigmaX=1.0)

# 自定义卷积核
kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
sharpened = cv2.filter2D(img, -1, kernel)
```

### Gaussian 为什么比 Box 好用

Box filter 窗口内权重相等，频域响应不平滑（有振铃效应）。Gaussian 在空域和频域都是高斯形，物理上更自然。

![opencv-s3-gaussian-kernel](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s3-gaussian-kernel.png)

`sigmaX` 控制高斯的"胖瘦"。sigma 大，核范围大，模糊更厉害。kernel size 和 sigma 的经验关系：size ≈ 6σ + 1（取奇数）。

## 非线性滤波

线性滤波在去噪的同时把边缘也模糊了。非线性滤波解决这个问题。

### Median — 椒盐噪声克星

```python
median = cv2.medianBlur(img, 5)
```

窗口内取中值而不是均值。椒盐噪声是极端值，取中值天然排除：

```
窗口内像素值: [10, 10, 10, 255, 10]  ← 255 是噪点
均值 = 59  ← 被噪点拉偏
中值 = 10  ← 完美忽略噪点
```

### Bilateral — 保边去噪

```python
bilateral = cv2.bilateralFilter(img, d=9, sigmaColor=75, sigmaSpace=75)
```

普通 Gaussian 只看空间距离，离得近就模糊。Bilateral 加了第二个维度：像素值差异。两个像素值差很大（跨过了边缘），即使空间上挨着也不模糊。代价是慢，比 Gaussian 慢约 10 倍。

选型参考：

| 噪声类型 | 选什么 | 典型场景 |
|----------|--------|---------|
| 高斯噪声（传感器噪声） | `GaussianBlur` | 低光环境拍摄 |
| 椒盐噪声（传输坏点） | `medianBlur` | 工业相机坏像素 |
| 需要保边缘去噪 | `bilateralFilter` | 表面划痕检测 |

## 形态学操作

作用在二值图上，用结构元素去"雕刻"前景区域。

```python
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))

eroded  = cv2.erode(img, kernel, iterations=1)    # 腐蚀：白色缩小
dilated = cv2.dilate(img, kernel, iterations=1)   # 膨胀：白色扩大

opened  = cv2.morphologyEx(img, cv2.MORPH_OPEN, kernel)    # 开 = 先腐蚀后膨胀
closed  = cv2.morphologyEx(img, cv2.MORPH_CLOSE, kernel)   # 闭 = 先膨胀后腐蚀
```

![opencv-s3-morphology](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s3-morphology.png)

怎么记：

- 开运算：腐蚀把小噪点杀了，膨胀回不来（已经没了）→ 去外部小噪点
- 闭运算：膨胀把小洞填了，腐蚀恢复轮廓 → 填内部小洞
- 形态学梯度（膨胀 - 腐蚀）→ 提取边缘轮廓

```python
gradient = cv2.morphologyEx(img, cv2.MORPH_GRADIENT, kernel)
```

## 直方图与均衡化

### 直方图的统计原理

直方图统计每个灰度值出现了多少次，就是一个长度 256 的计数数组。归一化后变成 PMF（概率质量函数）。概率概念详见 math-foundations（个人知识库页，未随本仓库迁移）。

```python
hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
```

### 均衡化的 CDF 原理

均衡化的数学核心是累积分布函数 CDF：`CDF(g) = P(X ≤ g)`。把原始灰度值 g 替换成 CDF(g) × 255。CDF 在像素密集的区间快速上升，映射后窄范围被拉伸到全范围。推导过程详见 math-foundations（个人知识库页，未随本仓库迁移）。

```python
equalized = cv2.equalizeHist(gray)
```

![opencv-s3-equalizehist](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s3-equalizehist.png)

`equalizeHist` 的问题是全局操作。图像中有一小块极亮区域（金属反光），全局均衡化会为了这一小块把其他区域对比度压扁。

### CLAHE — 工业首选

CLAHE（Contrast Limited Adaptive Histogram Equalization）把图像切成小块（tile），每块独立做均衡化，用 clipLimit 限制对比度增强幅度，最后双线性插值拼回。

![opencv-s3-clahe](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s3-clahe.png)

```python
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
result = clahe.apply(gray)
```

工业现场光照不均的零件图，CLAHE 是预处理第一步的标准选择。

## 复习要点

1. 卷积 = 滑动窗口加权求和，核决定效果（模糊/锐化/边缘）
2. Gaussian 用高斯加权，sigma 控制模糊强度（size ≈ 6σ+1）
3. Median 克椒盐（取中值排除极端值），Bilateral 保边（加值域权重）
4. 开运算去噪点，闭运算填小洞，梯度提边缘
5. CLAHE 分块均衡 + clipLimit，工业首选

## 关联

- [opencv-session2-core-operations](session-2-core-operations.md) — ROI 与颜色空间
- [opencv-session6-feature-detection](session-6-feature-detection.md) — 边缘、角点、特征匹配
- math-foundations（个人知识库页，未随本仓库迁移） — PMF/CDF/方差/矩阵的完整推导
- [opencv-session1-image-io](session-1-image-io.md) — 数据模型
