---
title: 形态学膨胀优化圆轮廓完整度检测
source_vault: NoteZone/concepts/opencv-morphology-dilated-circle-completeness.md
source_mtime: 2026-12-10T02:35
tags: [opencv, cv, coding/guidelines]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-morphology-dilated-circle-completeness.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

## 背景

工业视觉中需要检测圆形轮廓（如工件圆孔）是否完整。做法是在圆周上均匀采样一批点，检查每个采样点附近是否存在边缘像素，计算"完整度"。

原始实现用 Python for 循环逐点检查，半径 100 的圆采样 628 次，每次做数组切片 + `.any()`，性能差。

## 核心思路

**用形态学膨胀（Dilation）替代逐点循环检查**：先把边缘图膨胀一圈，再从膨胀后的图上直接查采样点。一次 dilate + 一次向量化索引，比 N 次循环快约 7 倍。

## 算法原理

### 1. 圆周采样

在参数方程 `(cx + r·cos(θ), cy + r·sin(θ))` 上均匀取点：

```python
n = max(36, int(2 * np.pi * r))
angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
sx = (cx + r * np.cos(angles)).astype(np.int32)
sy = (cy + r * np.sin(angles)).astype(np.int32)
```

- `n ≈ 2πr`（圆周长），约每 1 像素弧长取一个点
- `max(36, ...)` 保底：半径很小时也至少取 36 个点（每 10° 一个）
- `endpoint=False`：避免首尾重复

### 2. 边界裁剪

```python
valid = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
```

圆可能部分超出图像边界，用布尔掩码标记有效点，越界的忽略。

### 3. 形态学膨胀（核心优化）

```python
k = 2 * tolerance_px + 1
dilated = cv2.dilate(edges, np.ones((k, k), dtype=np.uint8))
```

#### 膨胀是什么

数学定义：对二值图像，用结构元素 B（这里是 k×k 全 1 方形核）扫描整张图：

$$\text{output}(x,y) = \max\{\text{input}(x+i, y+j) \mid (i,j) \in B\}$$

对二值图（0 和 1/255）：**窗口里有 1 就输出 1，否则输出 0。**

等价理解：把结构元素当"图章"，在每个值为 1 的像素位置盖一次章，所有盖章区域的并集就是膨胀结果。

#### 具体例子

`tolerance_px = 1`，核 3×3：

```
原始边缘：              膨胀后（3×3 核）：
0 0 0 0 0              0 0 0 0 0
0 0 0 0 0              0 1 1 1 0
0 0 1 0 0        →     0 1 1 1 0
0 0 0 0 0              0 1 1 1 0
0 0 0 0 0              0 0 0 0 0
```

每个边缘像素向四周扩展了 tolerance_px 个像素。

#### 核大小公式

```
tolerance_px = 1 → k = 3×3 → 扩展 1 像素
tolerance_px = 2 → k = 5×5 → 扩展 2 像素
tolerance_px = 5 → k = 11×11 → 扩展 5 像素
```

`k = 2 * tolerance_px + 1`：向左右各扩展 tolerance_px，加中心共 `2t+1`。

#### OpenCV 内部加速

`cv2.dilate` 内部使用**分离滤波**（对矩形核）：

- 3×3 核：先水平取 3 像素 max，再垂直取 3 像素 max → O(6) per pixel vs O(9)
- 再加上 SIMD 指令和缓存友好的访问模式

### 4. 向量化查表

```python
vals = dilated[sy[valid], sx[valid]]
hit = int((vals > 0).sum())
return hit / int(valid.sum())
```

NumPy 高级索引，**一次操作**取出所有采样点在膨胀图上的值：
- 值 > 0 → 该点附近有边缘 → hit
- hit / 总点数 = 完整度

## 完整代码

```python
def _completeness_fast(edges, cx, cy, r, tolerance_px=2):
    n = max(36, int(2 * np.pi * r))
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    sx = (cx + r * np.cos(angles)).astype(np.int32)
    sy = (cy + r * np.sin(angles)).astype(np.int32)

    H, W = edges.shape[:2]
    valid = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
    if not valid.any():
        return 0.0

    # 一次膨胀替代 N 次循环
    k = 2 * tolerance_px + 1
    dilated = cv2.dilate(edges, np.ones((k, k), dtype=np.uint8))
    vals = dilated[sy[valid], sx[valid]]
    hit = int((vals > 0).sum())
    return hit / int(valid.sum())
```

## 性能对比

测试条件：1280×960 图像，半径 100，采样 628 点，tolerance_px=2，循环 500 次取平均。

| 指标 | 原始方法（逐点循环） | 优化方法（膨胀+向量化） |
|------|---------------------|----------------------|
| 耗时 | 1.234 ms | 0.175 ms |
| **加速比** | — | **7.1x** |
| 单次节省 | — | 1.059 ms |
| 结果一致性 | 1.0000 | 1.0000 |

## 为什么快？

| | 原始方法 | 优化方法 |
|---|---|---|
| 操作 | 628 次 Python 循环 | 1 次 dilate + 1 次数组索引 |
| 边缘邻域检查 | 每次切片 + .any() | 膨胀预计算，查表即可 |
| Python 调用开销 | 628 次 | 0 次 |
| 底层实现 | Python 解释器 + NumPy 单次调用 | OpenCV C++ (SIMD + 并行) |

**本质**：用 O(W×H) 的一次膨胀预处理，把 N 次 O(1) 的 Python 循环查询，变成 N 次 O(1) 的 C 层数组索引。省掉的是 N 次 Python 函数调用的固定开销。

## 推广思路

形态学操作在工业视觉里用得很多：
- **腐蚀（Erode）**：膨胀的反操作，缩小区域
- **开运算（Open）**：先腐蚀再膨胀，去噪点
- **闭运算（Close）**：先膨胀再腐蚀，填小孔

类似的性能优化思路：**尽量把 Python 循环变成 OpenCV/NumPy 的一次性批量操作**。

## 关联

- [opencv-session3-filtering-enhancement](session-3-filtering-enhancement.md) — dilate 背后的腐蚀/开/闭运算系统讲解
- [opencv-session5-contours](session-5-contours.md) — 完整度检测所处的轮廓处理流水线（圆度过滤、外接圆）
