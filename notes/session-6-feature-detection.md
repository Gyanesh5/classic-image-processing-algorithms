---
title: OpenCV Session 6 — 特征检测与模板匹配
source_vault: NoteZone/concepts/opencv-session6-feature-detection.md
source_mtime: 2026-12-22T15:19
tags: [opencv, cv, coding/python]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-session6-feature-detection.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

Session 4 学了边缘检测（Canny），这一节进一步提取**可匹配的特征点**——角点和描述符。

## 角点检测 — Harris 与 Shi-Tomasi

角点就是"边缘的边缘"——梯度方向在各个方向都变化剧烈的点。相比于边缘点只有一个主要梯度方向，角点有多方向梯度。

![opencv-s6-corner-detection](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s6-corner-detection.png)

### Harris 角点检测

**核心思路**：在某个像素周围取一个小窗口，把窗口往各个方向移动，看像素值变化大不大。

**变化量定义**（泰勒展开用于后续简化）：

$$E(u,v) = \sum_{x,y} [I(x+u, y+v) - I(x,y)]^2$$

通过泰勒一阶展开近似后：

$$E(u,v) \approx \begin{bmatrix} u & v \end{bmatrix} \begin{bmatrix} \sum I_x^2 & \sum I_x I_y \\ \sum I_x I_y & \sum I_y^2 \end{bmatrix} \begin{bmatrix} u \\ v \end{bmatrix} = \vec{w}^T M \vec{w}$$

M 就是**结构张量**，完全决定了窗口对各个方向位移的敏感程度。

**M 的特征值与椭圆**：令 E=常数（比如 1），(u,v) 构成一条等高线，在特征向量坐标系下就是椭圆方程：

$$\lambda_1 u'^2 + \lambda_2 v'^2 = 1$$

- 椭圆**小**（特征值大）→ 很小的位移就产生很大变化 → 角点
- 椭圆**又瘦又长**（一大一小）→ 一个方向敏感，另一个不敏感 → 边缘
- 椭圆**大**（特征值小）→ 需要很大位移才有变化 → 平坦

![opencv-s6-harris-eigenvalue](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s6-harris-eigenvalue.png)

**Harris 响应函数**（避免直接算特征值）：

$$R = \det(M) - k \cdot \text{trace}(M)^2 = \lambda_1 \lambda_2 - k(\lambda_1 + \lambda_2)^2$$

| R 值 | 含义 |
|------|------|
| R 很大且为正 | 角点（两个特征值都大） |
| R 很大且为负 | 边缘（一个特征值大、一个小） |
| \|R\| 很小 | 平坦区域（两个特征值都小） |

**Shi-Tomasi 改进**：直接取 min(λ₁, λ₂) 作为响应值，比 Harris 的 R 公式更简单更稳定。OpenCV 中叫 `goodFeaturesToTrack`。

```python
# Harris 角点检测
gray = np.float32(gray)
dst = cv2.cornerHarris(gray, blockSize=2, ksize=3, k=0.04)

# 阈值化并标记角点
dst = cv2.dilate(dst, None)  # 膨胀让角点更明显
img[dst > 0.01 * dst.max()] = [0, 0, 255]  # 标记为红色
```

参数直觉：
- `blockSize`：邻域窗口大小，2-5 合适
- `ksize`：Sobel 核大小，必须是奇数
- `k`：Harris 常数，0.04-0.06 是经验值

### Shi-Tomasi 角点检测

Harris 的改进版，直接用特征值的较小值 `min(λ1, λ2)` 作为角点响应函数，计算更简单效果更好。OpenCV 中叫 `goodFeaturesToTrack`。

```python
corners = cv2.goodFeaturesToTrack(gray, maxCorners=100, qualityLevel=0.01, minDistance=10)
```

参数直觉：
- `maxCorners`：最多返回多少个角点
- `qualityLevel`：角点质量阈值（最小特征值 / 最大特征值）
- `minDistance`：角点之间最小距离，避免拥挤

工业应用：螺丝孔定位、标签角点检测、二维码定位。

---

## 特征描述符与匹配 — ORB

Harris/Shi-Tomasi 只能检测角点**位置**，无法回答"两张图里的这个角点是不是同一个点"。ORB 给每个角点生成一个"指纹"（描述符），通过比较指纹来匹配。

### 为什么需要描述符

模板图和实拍图都有几十个角点。光知道坐标无法对应——拍摄角度不同，同一个角点的坐标不同。需要给每个角点一个描述"周围长什么样"的描述符，去另一张图找最像的。

---

### ORB = Oriented FAST + Rotated BRIEF

ORB 不是从零发明的，是把两个已有算法（FAST + BRIEF）组合起来，再各自打补丁解决它们的缺陷：

| 组件 | 原始算法 | 解决什么问题 | 补丁 |
|------|---------|-------------|------|
| 角点检测 | FAST（快但无方向） | 找角点位置 | + **Oriented**：算主方向，为旋转不变做准备 |
| 描述符 | BRIEF（快但怕旋转） | 生成角点指纹 | + **Rotated**：按主方向旋转采样点，实现旋转不变 |

---

### 第 1 部分：FAST — 快速角点检测

#### 基本原理

FAST（Features from Accelerated Segment Test）的思路极其简单：**只看一圈像素的亮度，够亮（或够暗）就是角点**。

以中心像素 p 为圆心，半径 3 像素画一个圆，圆上有 **16 个像素**（称为 Bresenham 圆）：

```
                ×15  ×0  ×1
           ×14            ×2
        ×13                  ×3
        ×12      [p]          ×4      ← p 是中心候选像素
        ×11                  ×5
           ×10            ×6
                ×9   ×8  ×7
```

**判定规则**：如果圆上**连续 ≥ 12 个像素**的亮度都满足以下条件之一，p 就是角点：

- 比 `p 的亮度 + 阈值` 还亮（亮很多）
- 比 `p 的亮度 - 阈值` 还暗（暗很多）

```
阈值 t = 20（fastThreshold 参数）
p 的亮度 = 100

圆上某像素亮度 = 130 → 130 > 100+20=120 → "比 p 亮" ✓
圆上某像素亮度 = 85  → 85 < 100-20=80? → 否 → 不算
圆上某像素亮度 = 75  → 75 < 100-20=80 → "比 p 暗" ✓
```

**为什么 FAST 快？** 不算梯度、不建矩阵、不求特征值。就是 16 次整数比较。而且 FAST 有个加速技巧：先只查 4 个关键位置（1、5、9、13 号像素），如果这 4 个里至少 3 个不满足条件，直接判定不是角点，跳过剩余 12 次比较。

#### FAST 的缺陷

1. **没有方向信息**：FAST 只回答"是不是角点"，不回答"这个角点朝哪个方向"。后面 BRIEF 需要知道方向才能做旋转校正。
2. **没有尺度信息**：FAST 只在原图分辨率检测，远处的角点和近处的同一个角点检测出来的位置不一样。

ORB 用以下方式补这两个缺陷：
- **方向**：灰度质心法（下一节讲）
- **尺度**：图像金字塔（在缩小后的各层上独立检测）

---

### 第 2 部分：灰度质心法 — 算角点主方向

这一步是 ORB 对原始 FAST + BRIEF 的核心改进，**旋转不变性全靠它**。

#### 什么是灰度质心

**质心（Centroid）** = 加权重心。普通几何中心是所有像素坐标的平均值，灰度质心是"用像素亮度做权重"的加权平均——亮的地方权重大，质心会偏向亮的一侧。

计算方法：在角点周围取一个矩形区域（patchSize × patchSize），区域内每个像素 $(x, y)$ 的亮度值为 $I(x,y)$：

$$m_{10} = \sum_{x,y} x \cdot I(x,y) \quad \text{（x 坐标的亮度加权和）}$$

$$m_{01} = \sum_{x,y} y \cdot I(x,y) \quad \text{（y 坐标的亮度加权和）}$$

灰度质心坐标：

$$C = \left( \frac{m_{10}}{m_{00}}, \frac{m_{01}}{m_{00}} \right)$$

其中 $m_{00} = \sum I(x,y)$ 是区域内总亮度。

#### 从质心到主方向

角点的几何中心是 $(0, 0)$（局部坐标系原点）。从几何中心指向灰度质心的向量，就是角点的**主方向**：

$$\theta = \text{atan2}(m_{01}, m_{10})$$

**直觉**：想象一个"L"形角点，一边亮一边暗。灰度质心会偏向亮的那边，几何中心到质心的连线就指向了"亮区方向"。不管图片怎么旋转，这个相对方向关系不变。

#### 为什么要算主方向

BRIEF 在角点周围选像素对时，如果不考虑方向，图片一转，选到的像素就变了，描述符就不同了。

有了主方向后，**先算出主方向，再把所有采样对旋转到主方向坐标系下**。这样不管图片怎么转，采样到的都是"同一个相对位置"的像素，描述符就稳定了。

---

### 第 3 部分：BRIEF — 生成二进制指纹

#### 基本原理

BRIEF（Binary Robust Independent Elementary Features）的思路：**在角点周围随机选一堆像素对，逐对比较大小，把结果编码成 0/1 串**。

#### 具体步骤

**步骤 1**：在角点周围取一个 patchSize×patchSize（默认 31×31）的区域。

**步骤 2**：按照预定义的概率分布（高斯分布），在这个区域内随机选 **256 对像素点**。

**步骤 3**：每对比较亮度大小，输出 1 bit：

$$\tau(p, x_i, y_i) = \begin{cases} 1 & \text{if } p(x_i) < p(y_i) \\ 0 & \text{otherwise} \end{cases}$$

**步骤 4**：256 个 bit 拼成 32 字节的二进制串，这就是描述符。

#### 为什么用二进制

| 特性 | 好处 |
|------|------|
| 存储：32 字节/角点 | 比 SIFT 的 128 维浮点向量（512 字节）省 16 倍 |
| 比较：XOR + popcount | CPU 硬件指令直接算，比浮点距离快几十倍 |
| 匹配：Hamming 距离 | "两个指纹有几位不同"——数 1 的个数即可 |

#### Rotated BRIEF — 旋转校正

原始 BRIEF 的致命缺陷：**像素对位置是固定的，图片一转就乱**。

ORB 的解决方案（Rotated BRIEF）：

1. 用灰度质心法算出角点主方向 $\theta$
2. 把 256 对采样点的坐标**全部旋转 $\theta$ 角度**：

$$\begin{bmatrix} x'_i \\ y'_i \end{bmatrix} = \begin{bmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{bmatrix} \begin{bmatrix} x_i \\ y_i \end{bmatrix}$$

3. 在旋转后的坐标位置上采样比较

---

### 第 4 部分：尺度不变性 — 图像金字塔

FAST 只在原图分辨率检测角点。但同一个零件，近拍大、远拍小，角点的像素尺寸不同，描述符区域覆盖的实际范围也不同。

**解决方法**：图像金字塔。每层缩小倍数 = scaleFactor（默认 1.2），在每一层上独立做 FAST + BRIEF。

nlevels=8 + scaleFactor=1.2 → 覆盖 $1.2^8 ≈ 4.3$ 倍的尺度变化范围。

---

### ORB 完整数据流

| 步骤 | 做什么 |
|---|---|
| 1. 金字塔 | 构建 `nlevels` 层，每层缩放 1/1.2 |
| 2. 每层独立 | FAST 角点检测（`fastThreshold` 控灵敏度）→ 灰度质心法算主方向 θ → Harris 评分排序保留前 `nfeatures` 个（`scoreType=HARRIS_SCORE`）→ Rotated BRIEF：采样点旋转 θ 后比较，得 256 bit 描述符 |
| 3. 合并 | 汇总所有层的角点与描述符 |
| 4. 输出 | `KeyPoint` 列表（坐标、尺度、主方向）+ 描述符矩阵 (N, 32) |

### 为什么 ORB 是工业首选

| 特性 | 说明 |
|------|------|
| 速度快 | 比 SIFT 快 100 倍，比 SURF 快 10 倍 |
| 免费开源 | SIFT/SURF 有专利限制，ORB 完全免费 |
| 旋转不变 | 灰度质心法 + Rotated BRIEF |
| 尺度不变 | 8 层图像金字塔 |

![opencv-s6-orb-matching](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s6-orb-matching.png)

---

## 匹配 Pipeline 参数详解

### 第 1 步：创建 ORB

```python
orb = cv2.ORB_create(
    nfeatures=500,                    # 最多检测多少个角点
    scaleFactor=1.2,                  # 金字塔缩放比
    nlevels=8,                        # 金字塔层数
    edgeThreshold=31,                 # 边缘忽略宽度（像素）
    patchSize=31,                     # BRIEF 采样区域大小
    scoreType=cv2.ORB_HARRIS_SCORE,   # 角点评分方法
    fastThreshold=20                  # FAST 亮度差阈值
)
```

| 参数 | 默认 | 作用 | 调参直觉 |
|------|------|------|----------|
| `nfeatures` | 500 | 最多保留角点数 | 零件小→100~200；场景复杂→1000+ |
| `scaleFactor` | 1.2 | 每层金字塔缩小倍数 | 值越小尺度匹配越准但越慢 |
| `nlevels` | 8 | 金字塔层数 | 8层+1.2倍=覆盖 1×~10× 尺度变化 |
| `edgeThreshold` | 31 | 边缘多少像素不检测 | 和 patchSize 保持一致 |
| `patchSize` | 31 | BRIEF 采样区域 | 必须 ≤ edgeThreshold |
| `scoreType` | HARRIS | 角点排序方法 | HARRIS 质量好；FAST_SCORE 更快精度低 |
| `fastThreshold` | 20 | FAST 亮度差阈值 | 越大越严格；太低→噪声多 |

### 第 2 步：检测 + 描述

```python
kp, des = orb.detectAndCompute(gray_img, mask)
```

| 参数 | 作用 |
|------|------|
| `mask` | None=全图检测；传入 ROI 只检测零件区域内 |
| 返回 `kp` | KeyPoint 列表，含 `.pt`(坐标)、`.size`(尺度)、`.angle`(主方向) |
| 返回 `des` | numpy 数组 (N, 32)，每行 32 字节 = 256 bit BRIEF 描述符 |

### 第 3 步：暴力匹配

```python
bf = cv2.BFMatcher(normType=cv2.NORM_HAMMING, crossCheck=False)
matches = bf.knnMatch(des1, des2, k=2)
```

| 参数 | 作用 |
|------|------|
| `NORM_HAMMING` | ORB 用二进制描述符→数不同 bit 个数；SIFT/SURF 用 `NORM_L2` |
| `crossCheck` | True=双向验证；False=配合比率测试更灵活 |
| `k=2` | 找 2 个最近邻，用于比率测试 |

### 第 4 步：比率测试（Lowe's Ratio Test）

```python
good = []
for m, n in matches:
    if m.distance < 0.75 * n.distance:
        good.append(m)
```

| 比率阈值 | 效果 |
|---------|------|
| 0.7 | 严格，匹配质量高 |
| 0.75 | 标准（Lowe 论文原始值） |
| 0.8 | 宽松，保留更多但有误匹配 |

### 第 5 步：RANSAC 过滤 + 求变换矩阵

```python
src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)

H, mask = cv2.findHomography(
    src, dst,
    method=cv2.RANSAC,
    ransacReprojThreshold=5.0,
    maxIters=2000,
    confidence=0.995
)
```

### 第 6 步：从 H 分解旋转/平移/缩放

```python
import math

scale = math.sqrt(H[0, 0]**2 + H[1, 0]**2)
theta = math.atan2(H[1, 0], H[0, 0]) * 180 / math.pi
tx, ty = H[0, 2], H[1, 2]
```

H 的左上 2×2 = 缩放 × 旋转：

$$H_{2\times2} = s \cdot R(\theta) = \begin{bmatrix} s\cos\theta & -s\sin\theta \\ s\sin\theta & s\cos\theta \end{bmatrix}$$

### 平移和旋转同时存在时怎么处理

描述符层面已经消除了平移和旋转的影响：
- **平移**：描述符是局部特征，只看角点周围一小圈，和位置无关
- **旋转**：灰度质心法算主方向，采样点旋转校正后比较，指纹不受角度影响

匹配后通过 H 矩阵一次性提取出旋转角和平移量，输出给机器人。

### 完整代码

```python
import cv2, numpy as np, math

img1 = cv2.imread('template.jpg', cv2.IMREAD_GRAYSCALE)
img2 = cv2.imread('captured.jpg', cv2.IMREAD_GRAYSCALE)

orb = cv2.ORB_create(nfeatures=500, scaleFactor=1.2, nlevels=8,
                     edgeThreshold=31, patchSize=31, fastThreshold=20)
kp1, des1 = orb.detectAndCompute(img1, None)
kp2, des2 = orb.detectAndCompute(img2, None)

bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
matches = bf.knnMatch(des1, des2, k=2)

good = [m for m, n in matches if m.distance < 0.75 * n.distance]

src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0, maxIters=2000, confidence=0.995)

scale = math.sqrt(H[0,0]**2 + H[1,0]**2)
theta = math.atan2(H[1,0], H[0,0]) * 180 / math.pi
tx, ty = H[0,2], H[1,2]

print(f"内点: {sum(mask)}/{len(good)}")
print(f"旋转: {theta:.2f}°, 平移: ({tx:.1f}, {ty:.1f}), 缩放: {scale:.3f}x")
```

---

## 模板匹配 — `matchTemplate()`

模板匹配是另一种匹配方式：不需要特征点，直接把模板图在目标图上**滑动**，在每个位置算相似度。

```python
result = cv2.matchTemplate(img, template, method=cv2.TM_CCOEFF_NORMED)
min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
```

| method | 含义 | 推荐 |
|--------|------|------|
| `TM_SQDIFF` | 平方差（越小越好） | |
| `TM_SQDIFF_NORMED` | 归一化平方差（0=完美匹配） | |
| `TM_CCORR_NORMED` | 归一化相关 | |
| `TM_CCOEFF_NORMED` | 归一化相关系数（-1~1，越大越好） | ✅ 最常用 |

**TM_CCOEFF_NORMED 为什么最常用**：它去除了亮度和对比度的影响，只看纹理相似度。1=完美匹配，0=无关，-1=反相。

**模板匹配的局限**：不支持旋转和缩放——模板和目标的尺寸/角度必须接近。

---

## 工业选型指南

| 任务 | 推荐方法 | 典型场景 |
|------|----------|---------|
| 轮廓提取 | `cv2.Canny` + `cv2.findContours` | 零件外形检测、缺陷区域定位 |
| 角点定位 | `cv2.goodFeaturesToTrack` | 螺丝孔、标签角点、二维码 |
| 物体匹配 | `ORB` + BFMatcher | 模板匹配、零件识别、装配检测 |
| 精确对位 | `matchTemplate` (TM_CCOEFF_NORMED) | 无旋转/缩放的场景 |
| 实时跟踪 | 光流法 + 角点跟踪 | 视频流中的目标跟踪 |

---

## 复习要点

1. Harris 角点：两个特征值都大，用 `cornerHarris`
2. Shi-Tomasi：Harris 改进，用 `goodFeaturesToTrack`
3. ORB = Oriented FAST + Rotated BRIEF：旋转不变 + 尺度不变
4. 匹配 pipeline：knnMatch → ratio test → RANSAC → findHomography
5. 模板匹配：TM_CCOEFF_NORMED 最常用，但不支持旋转/缩放

## 关联

- [opencv-session4-threshold-edge](session-4-threshold-edge.md) — 边缘检测是特征检测的前置知识
- [opencv-session5-contours](session-5-contours.md) — 轮廓分析和特征检测互补
- math-foundations（个人知识库页，未随本仓库迁移） — 特征值分析是角点检测的数学基础
