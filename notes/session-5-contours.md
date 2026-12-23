---
title: OpenCV Session 5 — 轮廓分析与 Blob 检测
source_vault: NoteZone/concepts/opencv-session5-contours.md
source_mtime: 2026-12-23T15:28
tags: [opencv, cv, coding/python]
---

> 本页迁自个人知识库 NoteZone（`concepts/opencv-session5-contours.md`），是学习笔记而非上游算法卡；与 `cards/` 中对应算法卡互补：卡片讲数学与选型，本页记课程练习、参数实测与踩坑。

S4 的终点是二值图/边缘图，S5 就是问：**前景像素连成块之后，怎么把这个"块"变成数字——面积、周长、圆心、形状**。工业检测 80% pipeline 的最后一环（阈值/边缘 → 形态学 → 轮廓提取）就在这。

## 1. findContours：从像素块到轮廓线

```python
contours, hierarchy = cv2.findContours(binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
```

三个关键认知：

- **输入**：二值图。**非零像素 = 前景**（物体），零 = 背景。S4 里 `THRESH_BINARY` 还是 `THRESH_BINARY_INV` 决定了"白色是零件还是背景"——方向反了，检测的就是背景的轮廓
- **返回值**：OpenCV 4.x 返回两个值（contours, hierarchy）；3.x 返回三个（image, contours, hierarchy）——3.x 的第一个是原图回显，4.x 删掉了
- **轮廓是什么**：一圈有序的点（numpy 数组，形如 `(N, 1, 2)`），沿物体边界逆时针排布

`method` 两个常用值：`CHAIN_APPROX_SIMPLE` 只存拐点（直线段压成两个端点，省 90%+ 内存），`CHAIN_APPROX_NONE` 存边界上每一个点。工业场景几乎总是前者。

## 2. 四种检索模式：一张图看懂层级

同一个场景——方框带一个孔，孔里还有个实心圆：

![opencv-s5-retrieval-modes](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s5-retrieval-modes.png)

`hierarchy` 里每条轮廓对应一个四元组：

```
hierarchy[i] = [next, previous, first_child, parent]
                同级下一个  同级上一个  第一个孩子   父亲
```

无对应关系时为 -1。四种模式的本质区别：

| 模式 | 检出什么 | 用途 |
|------|---------|------|
| `RETR_EXTERNAL` | 只留最外层 | 数"有几个物体"，不管内部结构 |
| `RETR_LIST` | 全部检出，平铺，**无层级** | 只想遍历所有轮廓 |
| `RETR_CCOMP` | 两级：外边界 L0 / 孔 L1（孔内的物回到 L0） | 判孔 |
| `RETR_TREE` | 完整嵌套层级 | 孔套孔、物体套物体 |

**判孔就是查 hierarchy**：某轮廓有 parent 且 parent 不是 -1，它就是别人肚子里的东西。

## 3. 轮廓特征全家福——把"形状"变成数字

对每条轮廓 `cnt`：

```python
area     = cv2.contourArea(cnt)          # 面积（像素²）
perimeter= cv2.arcLength(cnt, True)      # 周长（True=闭合）
M        = cv2.moments(cnt)              # 矩
cx, cy   = M['m10']/M['m00'], M['m01']/M['m00']   # 质心
x,y,w,h  = cv2.boundingRect(cnt)         # 轴对齐外包矩形
rect     = cv2.minAreaRect(cnt)          # 最小面积旋转矩形 → ((cx,cy),(w,h),角度)
box      = cv2.boxPoints(rect)           # 旋转矩形的四个角点
(x,y), r = cv2.minEnclosingCircle(cnt)   # 最小外接圆
hull     = cv2.convexHull(cnt)           # 凸包
```

一个旋转了 30° 的 L 形，全部特征画出来：

![opencv-s5-contour-features](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s5-contour-features.png)

图里的数值链（L 形面积 $A = 18.0$ px²）：

- **extent** $= A / A_{\text{AABB}} = 18.0 / 41.0 = 0.44$。其中 $A_{\text{AABB}}$ 为轴对齐外包矩形面积（px²）
- **solidity** $= A / A_{\text{hull}} = 18.0 / 24.0 = 0.75$。其中 $A_{\text{hull}}$ 为凸包面积（px²）——L 形有凹陷，凸包补上那个角，所以不到 1；凹陷越深（月牙、梳子）越小
- 轴对齐矩形 41.0 vs 旋转矩形 30.0：**目标一歪，boundingRect 虚胖 37%**。这就是倾斜物料必须用 `minAreaRect` 的原因——你要的是"物料本身多大"，不是"它占了屏幕多大一块"

两个派生指标做形状过滤非常好用：

| 指标 | 公式 | 直觉 |
|------|------|------|
| extent | $A / A_{\text{AABB}}$ | 物体填满外接框的程度（矩形≈1，圆≈0.785，斜条很低） |
| solidity | $A / A_{\text{hull}}$ | 表面凹进去的程度（凸=1，L形≈0.75，月牙更低） |

## 4. approxPolyDP：轮廓"瘦身"与形状判别

Douglas-Peucker 算法，一句话：**用最少的顶点画出"误差不超过 ε"的多边形**。递归逻辑：首尾连线（弦）→ 找到弦最远的点 → 距离 > ε 就保留该点、对两侧递归；≤ ε 就把中间点全丢掉。

![opencv-s5-douglas-peucker](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s5-douglas-peucker.png)

实测数字（60 点圆轮廓，周长 $P = 12.56$ px）：

- $\varepsilon = 0.5\% \times P = 0.063$ px → **16 个顶点**，还是个像样的圆
- $\varepsilon = 5\% \times P = 0.628$ px → **4 个顶点**，圆被压成方形

```python
epsilon = 0.02 * cv2.arcLength(cnt, True)      # 工程惯用：周长的 2%
approx  = cv2.approxPolyDP(cnt, epsilon, True) # True=闭合
n       = len(approx)                          # 顶点数
```

**顶点数直接判形状**：3 = 三角，4 = 矩形（再配合面积/旋转矩形比例判长宽），≥8 且接近凸、圆度高 = 圆。

闭合轮廓的一个实现细节：DP 算法假设开放折线（有明确首尾），对闭合轮廓要先选一对相距最远的锚点把环劈成两半，分别跑 DP 再拼接——否则首尾重合（弦长为零）会让算法直接退化成 2 个顶点。（OpenCV 内部已处理，自己复现时才会踩到。）

## 5. 圆度：孔位检测的误检过滤器

$$\text{circularity} = \frac{4\pi A}{P^2}$$

其中 $A$ = 轮廓面积（px²），$P$ = 轮廓周长（px），$4\pi$ 是归一化常数。推导不跳步：圆的 $A = \pi r^2$、$P = 2\pi r$，代入 → $4\pi \cdot \pi r^2 / (2\pi r)^2 = 4\pi^2 r^2 / 4\pi^2 r^2 = 1$，正好归一。正方形：$4\pi a^2 / (4a)^2 = \pi/4 \approx 0.785$。

![opencv-s5-circularity](https://image-1256466424.cos.ap-guangzhou.myqcloud.com/notezone/2026/08/opencv-s5-circularity.png)

实测四档：圆 1.000 / 正方形 0.785 / 等边三角形 0.605 / 4:1 长条 0.449。

直觉：**等面积下，周长越长形状越"不圆"，数值越小**。这个量和绝对尺寸无关，所以缩放不变——同一种孔，远近不同大小不同，圆度始终一个值。

## 6. SimpleBlobDetector：另一条路

轮廓分析是"先二值化再找边界"，Blob 检测是"直接找连通的亮/暗团块"：

```python
params = cv2.SimpleBlobDetector_Params()
params.minArea, params.maxArea = 100, 5000          # 面积门限
params.minCircularity = 0.8                          # 圆度门限
params.minConvexity, params.minInertiaRatio = 0.87, 0.01
params.filterByArea = params.filterByCircularity = True
detector = cv2.SimpleBlobDetector_create(params)
keypoints = detector.detect(gray)   # 直接输出亚像素圆心 (x, y) + 尺寸
```

内部机制：用几档不同阈值反复二值化 → 每档提连通域 → 按质心聚类合并 → 对每簇算特征（圆度/凸度/惯性比）过滤。**优点**：天生抗阈值选择，圆心是质心加权结果（亚像素精度）；**缺点**：参数隐晦、只回圆心不回轮廓。经验：要"检测并测量轮廓"用 findContours 链路，只要"找到圆点位置"用 Blob。

## 7. 综合起来：一条完整的孔位检测 pipeline

```python
gray   = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                               cv2.THRESH_BINARY_INV, 31, 5)   # 孔是暗的→INV 让孔变白
binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)       # 开运算去碎屑
contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

holes = []
for cnt in contours:
    A, P = cv2.contourArea(cnt), cv2.arcLength(cnt, True)
    if A < 50 or A > 20000:        continue   # 1. 面积门限：噪点和背景大块
    if 4*np.pi*A / P**2 < 0.75:    continue   # 2. 圆度门限：非圆轮廓
    (x, y), r = cv2.minEnclosingCircle(cnt)
    holes.append((x, y, r))                     # 3. 圆心 + 半径
```

S4 的阈值/形态学 → S5 的轮廓三重过滤（面积 → 圆度 → 外接圆），这就是 roadmap 里"零件孔位检测"项目的骨架。多尺度靠归一化指标（圆度）天然免疫，部分遮挡会拉低圆度——门限留余量。

## 常见坑

1. **前景方向反了**：INV 忘加/多加，检测的是背景轮廓——症状是"物体数量对不上，总多一个巨大的"
2. **椒盐噪点变成小轮廓**：不开运算直接找轮廓，会得到几十个面积 1-5 的假轮廓——靠面积门限兜底
3. `drawContours(img, contours, -1, ...)` 的 `-1` 是画全部；画单个用索引
4. 检出结果要写中文标签（孔位编号、NG/OK）时 `putText` 画不出，只能出 `???`；PIL 单次往返的方案与从 576p 到 2000 万像素的耗时实测见 [opencv-cjk-text-rendering](practice-cjk-text-rendering.md)
5. `minAreaRect` 返回 `((cx,cy),(w,h),angle)`，OpenCV 4.5+ 角度范围变了（0~90），跨版本代码别硬编码角度判断

## 复习要点

1. 4.x 返回两个值；`CHAIN_APPROX_SIMPLE` 压缩直线段，`NONE` 存全部点
2. 判孔/判嵌套必须 RETR_TREE / RETR_CCOMP，查 hierarchy 的 parent 字段
3. 面积门限滤尺寸 → 圆度滤形状 → 外接圆定圆心，三重过滤是孔位检测的标准骨架
4. extent 衡量填满外接框的程度，solidity 衡量凹陷程度
5. ε 以周长百分比设（惯用 2%），顶点数判形状
6. 要轮廓测量用 findContours，只要圆点位置用 SimpleBlobDetector

## 关联

- [opencv-session4-threshold-edge](session-4-threshold-edge.md) — 阈值分割/Canny 的输出是 findContours 的输入
- [opencv-session6-feature-detection](session-6-feature-detection.md) — 轮廓是全局形状，特征点是局部纹理，两条互补的路线
- 工作平面高度倾斜变化导致的定位误差计算（个人知识库页，未随本仓库迁移） — 圆心检出精度如何放大成下游定位误差
