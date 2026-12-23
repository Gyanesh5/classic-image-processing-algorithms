---
title: OpenCV Session 2 — 像素操作、颜色空间与几何变换
source_vault: NoteZone/concepts/opencv-session2-core-operations.md
source_mtime: 2026-12-22T15:19
tags: [opencv, cv, coding/python]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-session2-core-operations.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

图像就是数组，所以操作方式和 numpy 完全一样。从像素级操作出发，到颜色空间转换，再到几何变换——这三块是预处理 pipeline 的基础。

## 像素操作与 ROI

单像素和通道访问：

```python
pixel = img[100, 200]        # [y, x] → [B, G, R]
img[100, 200] = [0, 0, 255]  # 涂红

blue = img[:, :, 0]          # 所有行所有列的第0通道（蓝）
```

ROI（Region of Interest）就是 numpy 切片，格式 `[y1:y2, x1:x2]`：

```python
roi = img[50:200, 100:400]   # 裁剪 y:50-200, x:100-400 的区域
img[0:150, 0:300] = roi      # 粘贴到另一个位置
```

用 mask 做条件性修改——只操作 ROI 内的像素：

```python
mask = np.zeros(img.shape[:2], dtype=np.uint8)
mask[50:200, 100:400] = 255                    # 白色=要操作
result = cv2.bitwise_and(img, img, mask=mask)  # 只保留 mask 区域
```

## 颜色空间转换

### HSV 为什么比 BGR 好用

产线上识别某种颜色的零件，在 BGR 里描述"红色"很费劲——得同时管 B、G、R 三个范围，亮度一变全废。HSV 把颜色和亮度拆开：

| 分量 | 含义 | OpenCV 范围 |
|------|------|------------|
| H (Hue) | 色相——颜色本身 | 0-180（0-360 被 ÷2） |
| S (Saturation) | 饱和度——颜色浓淡 | 0-255 |
| V (Value) | 明度——亮暗 | 0-255 |

![opencv-s2-hsv-colorspace](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s2-hsv-colorspace.png)

只需框定 H 的范围就能锁定颜色，亮度变化不干扰：

```python
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
lower_red = np.array([0, 100, 100])
upper_red = np.array([10, 255, 255])
mask = cv2.inRange(hsv, lower_red, upper_red)     # 二值掩膜
result = cv2.bitwise_and(img, img, mask=mask)     # 只保留红色区域
```

其他常用颜色空间：

| 转换 | 用途 |
|------|------|
| `COLOR_BGR2GRAY` | 降维到灰度，减少计算量 |
| `COLOR_BGR2HSV` | 颜色检测 |
| `COLOR_BGR2LAB` | 感知均匀空间，颜色差异计算更接近人眼 |
| `COLOR_BGR2RGB` | 给 matplotlib / PIL 用 |

## 几何变换

缩放和翻转：

```python
h, w = img.shape[:2]
resized = cv2.resize(img, (w//2, h//2))            # 指定目标尺寸
resized = cv2.resize(img, None, fx=0.5, fy=0.5)    # 按比例

flip_h = cv2.flip(img, 1)   # 水平翻转
flip_v = cv2.flip(img, 0)   # 垂直翻转
```

resize 插值方法：

| 参数 | 适用场景 |
|------|---------|
| `INTER_NEAREST` | 最快，最近邻，适合标签图 |
| `INTER_LINEAR` | 默认，双线性，适合缩小和一般用途 |
| `INTER_CUBIC` | 双三次，适合放大，质量好但慢 |

### 仿射变换与透视变换

数学本质都是矩阵乘法，详见 math-foundations（个人知识库页，未随本仓库迁移）。

![opencv-s2-affine-perspective](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s2-affine-perspective.png)

仿射变换用 2×3 矩阵，保持平行性，3 个点确定：

```python
# 旋转
M = cv2.getRotationMatrix2D(center=(w//2, h//2), angle=45, scale=1.0)
rotated = cv2.warpAffine(img, M, (w, h))

# 用三个点对计算仿射矩阵
M = cv2.getAffineTransform(src_pts, dst_pts)
dst = cv2.warpAffine(img, M, (w, h))
```

透视变换用 3×3 矩阵加齐次坐标，平行线不再保持，4 个点确定：

```python
M = cv2.getPerspectiveTransform(src_pts, dst_pts)
dst = cv2.warpPerspective(img, M, (w, h))
```

工业上透视变换常用于斜视角校正——把斜拍的零件图拉正成正视图，相当于从正上方看。

## 算术运算与图像融合

numpy 加法和 OpenCV 加法行为不同：

```python
# numpy 加法：溢出取模
#   250 + 10 = 260 → 4   (uint8 溢出归零)

# OpenCV 加法：饱和截断
#   250 + 10 = 260 → 255 (封顶)
result = cv2.add(img1, img2)
```

加权融合：

```python
# dst = α·img1 + β·img2 + γ
blend = cv2.addWeighted(img1, 0.7, img2, 0.3, 0)
```

两图尺寸必须相同。

## 复习要点

1. HSV 把颜色和亮度分离，做颜色检测只需框定 H 范围
2. 仿射保持平行线（2×3 矩阵，3 点），透视不保持（3×3 矩阵，4 点）
3. resize 插值：缩小用 LINEAR，放大用 CUBIC
4. ROI 就是 numpy 切片 `[y1:y2, x1:x2]`
5. numpy 加法溢出取模，cv2.add 饱和截断

## 关联

- [opencv-session1-image-io](session-1-image-io.md) — 数据模型与 GpuMat
- [opencv-session3-filtering-enhancement](session-3-filtering-enhancement.md) — 滤波与增强
- [opencv-session6-feature-detection](session-6-feature-detection.md) — 边缘、角点、特征匹配
- math-foundations（个人知识库页，未随本仓库迁移） — 矩阵乘法与齐次坐标详解
