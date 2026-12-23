---
title: OpenCV Session 4 — 阈值分割与边缘检测
source_vault: NoteZone/concepts/opencv-session4-threshold-edge.md
source_mtime: 2026-12-22T15:19
tags: [opencv, cv, coding/python]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-session4-threshold-edge.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

工业检测 80% 的 pipeline 是：**阈值分割/边缘检测 → 形态学 → 轮廓提取**。这一节是这条链路的起点。

## 阈值分割

### 全局阈值 — `cv2.threshold()`

```python
retval, dst = cv2.threshold(src, thresh, maxval, type)
```

| 参数 | 含义 |
|------|------|
| `src` | 单通道灰度图（8位或32位浮点） |
| `thresh` | 阈值大小 |
| `maxval` | BINARY 系列类型下超过阈值赋予的最大值（通常 255） |
| `type` | 阈值类型（基础类型 + 可选修饰符，用 `+` 组合） |
| 返回 `retval` | 实际使用的阈值（手动设=thresh；OTSU/TRIANGLE=自动算出的值） |
| 返回 `dst` | 输出图，和 src 同尺寸 |

### `type` 基础类型（5 种）

**`THRESH_BINARY`** — 二值化

```
像素 > thresh → maxval（通常 255）
像素 ≤ thresh → 0
```

用途：最常见的黑白二值化，目标提取。

---

**`THRESH_BINARY_INV`** — 反色二值化

```
像素 > thresh → 0
像素 ≤ thresh → maxval（通常 255）
```

用途：背景亮、目标暗的场景。比如黑色零件放在白色传送带上——反色后零件变白、背景变黑，方便 findContours 提取轮廓。

---

**`THRESH_TRUNC`** — 截断

```
像素 > thresh → 截断为 thresh
像素 ≤ thresh → 保持不变
```

用途：压掉过亮的金属反光区域，暗区不动。**输出仍是灰度图，不是二值图。**

---

**`THRESH_TOZERO`** — 低于阈值归零

```
像素 > thresh → 保持不变
像素 ≤ thresh → 0
```

用途：只保留亮区域的灰度信息，暗区清零。**输出仍是灰度图。**

---

**`THRESH_TOZERO_INV`** — 高于阈值归零

```
像素 > thresh → 0
像素 ≤ thresh → 保持不变
```

用途：去掉反光高光区域，保留暗区纹理。**输出仍是灰度图。**

### `type` 修饰符（2 种，用 `+` 和基础类型组合）

加了修饰符后 `thresh` 参数被忽略，由算法自动计算。

**`THRESH_OTSU`** — 大津法自动阈值

```python
ret, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
# ret = OTSU 自动算出的阈值
```

原理：遍历 0~255 所有可能阈值，找到让前景和背景**类间方差最大**的值。两类差异最大 = 分割最干净。

适用场景：直方图呈**双峰分布**（前景和背景各有明显亮度集中区）。

不适用场景：单峰分布、均匀分布、前景占比极小（<5%），OTSU 会把阈值偏向占比大的一方。

![opencv-s4-threshold-otsu-triangle](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s4-threshold-otsu-triangle.png)

---

**`THRESH_TRIANGLE`** — 三角法自动阈值

```python
ret, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_TRIANGLE)
```

原理：直方图上找最高峰到最低谷之间的最大垂直距离，用几何三角形法确定阈值。

适用场景：直方图呈**单峰分布**（一个主峰 + 一侧长尾）。常见于目标占比很小的场景（荧光检测、显微成像）。

不适用场景：双峰分布（OTSU 更准）。

---

### 自适应阈值 — `cv2.adaptiveThreshold()`

全局阈值对光照不均匀的场景无能为力。自适应阈值**每个像素看周围一小块区域，动态算局部阈值**。

```python
dst = cv2.adaptiveThreshold(src, maxValue, adaptiveMethod, thresholdType, blockSize, C)
```

| 参数 | 含义 |
|------|------|
| `src` | 单通道灰度图（8位） |
| `maxValue` | 满足条件时赋予的最大值（通常 255） |
| `adaptiveMethod` | 局部阈值计算方法（见下方 2 种） |
| `thresholdType` | **只能** `THRESH_BINARY` 或 `THRESH_BINARY_INV` |
| `blockSize` | 局部窗口边长（必须 ≥3 的奇数） |
| `C` | 从局部阈值中减去的常数（可正可负可为零） |

### `adaptiveMethod` 所有可选值（2 种）

**`ADAPTIVE_THRESH_MEAN_C`** — 均值法

局部阈值 = 窗口内所有像素的**算术平均值** - C

所有邻居权重相同。计算快，但对窗口内异常值（单个亮点/暗点）比较敏感。

适用场景：光照不均匀但纹理简单，窗口内大部分区域亮度接近。

---

**`ADAPTIVE_THRESH_GAUSSIAN_C`** — 高斯加权法

局部阈值 = 窗口内像素的**高斯加权平均值** - C

离中心越远权重越低（钟形分布），对窗口边缘异常值不敏感。比 MEAN 更平滑，计算量略大。

适用场景：光照不均匀 + 窗口内有噪声或纹理变化。

### `blockSize` 详解

局部窗口边长，**必须 ≥3 的奇数**（3、5、7、...、31）。

| blockSize | 效果 |
|-----------|------|
| 太小（3、5） | 对噪声极敏感，输出碎裂、斑点多 |
| 适中（11~31） | 平衡局部适应性和稳定性 |
| 太大（51+） | 退化为全局阈值，失去自适应意义 |

经验：先从 11 开始，根据效果逐步调整。

### `C` 详解

从局部阈值中减去的常数，**可正可负可为零**：

| C 值 | 效果 |
|------|------|
| C > 0 | 局部阈值降低 → 更严格 → 需要比周围更亮才算前景 → 前景变小但噪声少 |
| C = 0 | 纯局部均值，前景和背景各占约一半 |
| C < 0 | 局部阈值升高 → 更宽松 → 比周围稍亮就算前景 → 前景变大但可能含噪声 |

经验：一般用 C=2~5，噪声多就加大 C。

### 三种阈值方法对比

| 方法 | 适用场景 | 局限 |
|------|---------|------|
| 全局 `threshold` | 光照均匀、目标对比度一致 | 光照不均时部分区域失效 |
| OTSU/TRIANGLE | 需要全自动、直方图分布明确 | 极暗/极亮图效果差 |
| 自适应 `adaptiveThreshold` | 光照不均匀、文本/纹理检测 | 计算量大、blockSize/C 需调 |

---

## 边缘检测 — Canny 的四步流程

边缘就是像素值急剧变化的位置（比如从 20 到 200）。Canny 检测是最经典的边缘检测算法，工业现场 90% 的边缘检测都在用。

![opencv-s4-canny-flow](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s4-canny-flow.png)

### 第 1 步 · 高斯滤波（先磨皮）

原始照片总有点噪点（传感器噪声、光照不均）。一个噪点就是一个孤立的像素突变，会被误判成边缘。高斯滤波用 3×3 加权平均把噪点抹平，只留下真正的边缘。

**为什么用高斯滤波，不用别的？**

| 滤波器 | 优点 | 缺点 | Canny 为什么不用 |
|--------|------|------|-----------------|
| 高斯 | 数学平滑、对后续梯度友好 | 也会模糊边缘 | ✅ 速度和效果最佳 |
| 中值 | 去椒盐噪效果好 | 不可微，不适合梯度计算 | ❌ Sobel 需要可微的函数 |
| 双边 | 保边去噪效果最好 | 计算量 10 倍以上 | ❌ Canny 要实时 |

一句话：高斯滤波够快、够平滑、对梯度计算友好。

### 第 2 步 · Sobel 梯度计算（量变化幅度）

用 Sobel 算子分别算水平和垂直方向的梯度（变化率），然后合成：

```python
sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)  # 水平梯度
sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)  # 垂直梯度

magnitude = np.sqrt(sobel_x**2 + sobel_y**2)  # 变化有多剧烈
direction = np.arctan2(sobel_y, sobel_x)       # 朝哪个方向变（弧度）
```

**Sobel 算子原理**：3×3 卷积核，覆盖周围 8 个邻居，加权计算左右/上下差异。

**水平核 Gx**（检测竖直边缘）：
```
 -1   0   +1
 -2   0   +2
 -1   0   +1
```

**垂直核 Gy**（检测水平边缘）：
```
 -1  -2  -1
  0   0   0
 +1  +2  +1
```

**举例**：左暗(20)右亮(200)的竖直边缘，用 Gx 核计算 → 值=720；用 Gy 核计算 → 值=0。合成后梯度幅值=720，方向=0°（水平方向）。

![opencv-s4-sobel-demo](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s4-sobel-demo.png)

**梯度方向**：arctan2 输出 -180°~+180°，连续任意角度。但为了非极大值抑制的计算方便，OpenCV 离散化成 8 个方向（0°、45°、90°、135°）。

**为什么 Sobel 产生粗边缘？** 3×3 窗口让边缘两侧的像素也能"看到"另一侧，所以梯度幅值在边缘处形成一个 2~3 像素宽的"峰"。

### 第 3 步 · 非极大值抑制（找峰顶）

Sobel 算出来的边缘往往是 2~3 像素宽的粗带。做法：沿梯度方向只保留幅值最大的那一个像素，其余的抑制为 0。结果就是边缘变成单像素宽的细线。

不是"选一侧"，而是**找峰顶**——沿着梯度方向，三者（中心 + 前一个 + 后一个）中幅值最大的保留，其他压零。

### 第 4 步 · 双阈值（区分真假边缘）

比较的是**梯度幅值**（0~几千），不是像素值。

```python
edges = cv2.Canny(gray, threshold1=50, threshold2=150)
```

- 梯度幅值 > 150 → 铁定边缘，直接保留
- 梯度幅值 < 50 → 铁定不是边缘，丢弃
- 梯度幅值在 50~150 之间 → 看连通性（滞后跟踪）

**中间值的判断依据：连通性搜索（BFS/DFS）**

从强边缘（>150）出发，用 8 邻域搜索，把所有连通的弱边缘（50~150）都保留，孤立的弱像素丢弃。

调参直觉：
- `threshold2`（高阈值）：太低→噪声被当边缘，太高→真实边缘漏检
- `threshold1`（低阈值）：通常设为高阈值的 0.5~0.6 倍
- 经验值：工业场景常用 50-150

### 其他梯度算子

| 算子 | 核大小 | 特点 |
|------|--------|------|
| Sobel | 3×3 | 平衡精度和速度，最常用 |
| Scharr | 3×3 | Sobel 改进版，小核时精度更高（ksize=3 时推荐） |
| Laplacian | 3×3 | 二阶导数，对噪声极敏感，通常先高斯滤波再用 |

```python
# Scharr（更精确的小核梯度）
scharr_x = cv2.Scharr(gray, cv2.CV_64F, 1, 0)

# Laplacian（二阶导数，找零交叉点）
laplacian = cv2.Laplacian(gray, cv2.CV_64F)
```

---

## 复习要点

1. 全局阈值 vs OTSU vs 自适应：光照均匀用全局/OTSU，不均匀用自适应
2. OTSU 适合双峰直方图，TRIANGLE 适合单峰
3. 自适应阈值的 blockSize 控制局部范围，C 控制严格程度
4. Canny 四步：高斯滤波 → 梯度计算 → 非极大值抑制 → 双阈值
5. Sobel 梯度：水平和垂直两个方向，合成幅值和方向
6. 双阈值比较的是梯度幅值，不是像素值

## 关联

- [opencv-session3-filtering-enhancement](session-3-filtering-enhancement.md) — 滤波预处理是阈值分割和边缘检测的前置步骤
- [opencv-session5-contours](session-5-contours.md) — 阈值分割/Canny 的输出喂给 findContours 做轮廓分析
- [opencv-session6-feature-detection](session-6-feature-detection.md) — 从边缘到特征点（角点、描述符）的进阶
