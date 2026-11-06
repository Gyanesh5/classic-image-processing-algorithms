---
id: 05-11
title: 脊线检测
chapter: "05"
family:
  - Hessian 二阶结构
  - 多尺度曲率
  - 线状结构
status: 复核
first_published: 待核验
source: Hessian/尺度空间脊线检测相关工作，具体首次归属与题录待核验
implementations:
  - scikit-image frangi / sato / meijering
  - 自定义 Gaussian Hessian + 法向非极大值抑制
  - OpenCV GaussianBlur + Sobel/Scharr Hessian
formulation: 连续 Hessian / 离散尺度空间
---

# 脊线检测

> 脊线是图像中沿一个方向延伸、在正交方向形成局部极值的线状结构。检测通常使用平滑后的 Hessian：一个主曲率显著，另一个沿脊线切线方向接近零。它检测的是线或谷的中心及其方向，不是一阶边缘，也不是所有二阶零交叉。

## 1. 问题与假设

给定单通道标量图像 $f:\Omega\to\mathbb{R}$，目标是输出亮脊、暗谷或一般线状结构的中心线、宽度/尺度和方向。典型对象包括血管、道路、指纹脊线和细长纹理。

基本假设：

- 脊线在某个尺度 $\sigma$ 上比背景或周围更亮（亮脊）或更暗（暗谷），且沿切线方向变化较慢。
- 局部图像在法向可以用二次函数近似；Gaussian 平滑后的 Hessian 能稳定估计两个主曲率。
- 曲线宽度、曲率和交叉点与尺度 $\sigma$ 相容；多个邻近线结构可能在同一窗口内混合。
- 边界外有明确延拓。Hessian 的二阶差分对边界和噪声更敏感。
- 颜色图像需要先定义多通道融合。逐通道独立检测后的并集不保留跨通道线结构的一致性。

## 2. 数学定义

令

$$
f_\sigma=G_\sigma*f
$$

为平滑图像。连续 Hessian 为

$$
\mathbf H_\sigma(x)
=
\begin{bmatrix}
\partial_{x_1x_1}^2f_\sigma(x)&
\partial_{x_1x_2}^2f_\sigma(x)\\[2mm]
\partial_{x_1x_2}^2f_\sigma(x)&
\partial_{x_2x_2}^2f_\sigma(x)
\end{bmatrix}.
$$

由于 Hessian 对称，可做正交特征分解：

$$
\mathbf H_\sigma
=
\lambda_1\mathbf e_1\mathbf e_1^{\mathsf T}
+
\lambda_2\mathbf e_2\mathbf e_2^{\mathsf T},
\qquad
\lambda_1\leq\lambda_2,
$$

其中 $\mathbf e_1,\mathbf e_2$ 是单位正交特征向量。$\lambda_1,\lambda_2$ 的单位是“图像强度/长度平方”。

在理想亮脊中心，取 $\mathbf e_1$ 为法向，$\mathbf e_2$ 为切线方向：

$$
\partial_{\mathbf e_1}f_\sigma=0,
\qquad
\lambda_1=\partial_{\mathbf e_1}^2f_\sigma<0,
\qquad
\partial_{\mathbf e_2}^2f_\sigma=\lambda_2\approx0.
$$

也就是法向二阶导数为负且绝对曲率较大，切向二阶导数较小。对暗谷，法向曲率为正：

$$
\lambda_2>0,
\qquad
|\lambda_1|\lesssim\lambda_2.
$$

为避免固定把 $\mathbf e_1$ 当法向而造成 90° 错误，按极性统一选择：

$$
(\mathbf e_n,\lambda_n,\mathbf e_t,\lambda_t)
=
\begin{cases}
(\mathbf e_1,\lambda_1,\mathbf e_2,\lambda_2),&\text{亮脊},\\
(\mathbf e_2,\lambda_2,\mathbf e_1,\lambda_1),&\text{暗谷}.
\end{cases}
$$

亮脊使用负法向曲率 $-\lambda_n>0$，暗谷使用正法向曲率 $\lambda_n>0$；另一种征向量始终是切线。亮脊响应可写成

$$
R_+(x)
=
\max(-\lambda_1,0)
\exp\left(
-\beta\frac{\lambda_2^2}{\lambda_1^2+\varepsilon}
\right),
$$

暗谷响应则显式写成

$$
R_-(x)
=
\max(\lambda_2,0)
\exp\left(
-\beta\frac{\lambda_1^2}{\lambda_2^2+\varepsilon}
\right),
$$

此时法向必须是 $\mathbf e_2$，不能继续用 $\mathbf e_1$。$\beta>0,\varepsilon>0$ 是各向异性惩罚和数值保护。它不是唯一脊线响应，只是说明“法向曲率强、切向曲率弱”的数学组合。

若考虑尺度可比性，常使用

$$
\widetilde{\mathbf H}_\sigma
=
\sigma^2\mathbf H_\sigma.
$$

对应的归一化一阶梯度和特征曲率为

$$
\widetilde{\mathbf g}_\sigma
=
\sigma\nabla f_\sigma,
\qquad
\widetilde\lambda_{n,\sigma}
=
\sigma^2\lambda_{n,\sigma},
\qquad
\widetilde{\mathbf H}_\sigma
\mathbf e_n
=
\widetilde\lambda_{n,\sigma}\mathbf e_n.
$$

二阶导数乘以 $\sigma^2$ 使归一化响应在局部二次模型和相应尺度下具有可比性。具体指数要与维数、导数阶数和采用的尺度空间规范一致。

## 3. 核心推导

### 3.1 从局部二次模型到 Hessian

在 $p$ 的邻域内，令 $\delta$ 为物理小位移，把图像沿主方向展开：

$$
f_\sigma(p+\delta)
\approx
f_\sigma(p)
+
\nabla f_\sigma(p)^{\mathsf T}\delta
+
\frac12\delta^{\mathsf T}\mathbf H_\sigma(p)\delta.
$$

沿所选法向 $\mathbf e_n$ 的一维泰勒式在脊中心应满足一阶项为零，二阶项对亮脊为负、对暗谷为正。若 $\nabla f$ 在离散采样中未被准确消零，原始尺度的物理法向偏移为

$$
s^\star
=
-\frac{\mathbf e_n^{\mathsf T}\nabla f_\sigma}
{\mathbf e_n^{\mathsf T}\mathbf H_\sigma\mathbf e_n}
=
-\frac{\mathbf e_n^{\mathsf T}\nabla f_\sigma}
{\lambda_{n,\sigma}}.
$$

若使用前面的尺度归一化量，应先在无量纲坐标 $u=s/\sigma$ 中计算

$$
u^\star
=
-\frac{\mathbf e_n^{\mathsf T}\widetilde{\mathbf g}_\sigma}
{\widetilde\lambda_{n,\sigma}},
\qquad
s^\star=\sigma u^\star.
$$

不能把归一化曲率 $\widetilde\lambda_{n,\sigma}$ 与未归一化的 $\nabla f_\sigma$ 直接代入同一比值。候选中心修正为 $p+s^\star\mathbf e_n$；该式只在局部二次近似和非退化曲率下有效，且需要限制步长以防跳到邻近结构。

### 3.2 为什么用两个特征值

按代数值 $\lambda_1\leq\lambda_2$ 排序后，亮斑、亮脊和暗谷可用两个特征值区分：

- $\lambda_1\approx\lambda_2<0$：各向同性亮斑点，不是细脊；
- $\lambda_1<0,\ |\lambda_2|\ll|\lambda_1|$：亮脊候选；
- $\lambda_2>0,\ |\lambda_1|\ll\lambda_2$：暗谷候选。

排序和符号必须先固定。不同库常把“绝对值较大”的特征值命名为 $\lambda_1$，与本节按代数值排序不同；直接复制 vesselness 公式很容易发生索引和符号错误。

### 3.3 切线与非极大值抑制

特征向量只给出方向，不自动给出脊中心。得到 Hessian 后必须按亮脊或暗谷先选择 $\mathbf e_n$，再沿该法向比较响应或做加权插值。若把候选响应写成 $R(x)$，可要求

$$
R(p)\geq R(p-\delta\mathbf e_n),
\qquad
R(p)\geq R(p+\delta\mathbf e_n).
$$

更精确的做法是沿法向拟合一维二次曲线并求顶点。单纯在固定像素邻域比较会产生方向量化误差，尤其斜向脊线容易呈阶梯状。

### 3.4 尺度选择

固定脊线宽度为 $w$ 时，Gaussian 平滑尺度过小会被噪声和中心像素纹理打碎，过大则会把邻近结构平均在一起，使响应不再对应单条脊线。多尺度检测应在空间位置和尺度上共同判断候选，而不是只把多个尺度的二值图并集：

$$
\widehat\sigma(x)
=
\arg\max_{\sigma\in\Sigma}
\widetilde R_\sigma(x),
$$

并附加尺度响应比值、跨尺度稳定性和相互重叠的抑制规则。尺度极值不一定等于物体宽度的真实值，它是与滤波器和响应定义耦合的估计。

## 4. 解的性质

- 旋转：连续 Hessian 的特征值在正交坐标旋转下不变，特征向量随之旋转；离散 Hessian 只近似具有这一性质。
- 符号：亮脊与暗谷的响应不同。交换图像 $f\to-f$ 会交换两种极性，但若只检测亮脊会改变结果。
- 对比度：在局部二次模型和正比例亮度缩放下，Hessian 与响应按 $a$ 缩放；阈值依赖绝对强度尺度。
- 尺度：Hessian 是二阶导数，噪声放大强；$\sigma$ 同时改变曲率幅度、定位和邻近结构混合。
- 中心性：Hessian 可定位曲率方向，但只有结合一阶导数或响应法向极值条件才定义脊中心。
- 拓扑：交叉点处 Hessian 常是两个结构的混合，单一主方向不足以描述分叉；需要专门后处理。
- 可辨识性：Hessian 只提供局部二阶信息，不能唯一恢复单条曲线或判断该结构来自血管、道路还是纹理。
- 边界：二阶差分与零填充组合会制造边界曲率；复制/镜像也会在法向引入人工平坦或弯曲假设。

## 5. 离散算法

```text
Algorithm 1: 多尺度 Hessian 脊线检测
1. 指定 sigma 集合、像素间距 h1,h2、边界模式、极性和响应阈值。
2. 对每个 sigma 生成 Gaussian 导数核，卷积得到一阶导数和 f11,f12,f22。
3. 计算 tilde_g=sigma*g 与 tilde_H=sigma^2*H，并求 lambda1<=lambda2 和 e1,e2。
4. 亮脊取 (e_n,lambda_n)=(e1,lambda1)，暗谷取 (e2,lambda2)；另一向量作切线。
5. 计算抑制各向同性斑点、强调线状结构的响应 R_sigma。
6. 在无量纲坐标中求 u*=-tilde_g_n/tilde_lambda_n，再令物理偏移 s*=sigma*u*，沿 e_n 做非极大值抑制。
7. 在尺度维选择极值或累积响应；仅在跨尺度条件通过时保留候选。
8. 对中心线做阈值、连通或滞后处理，并输出方向、尺度、极性和边界掩码。
```

如果仅需要快速血管增强而不需要亚像素中心线，可跳过法向顶点修正；如果下游需要测量直径或追踪，必须保留尺度、像素间距和方向定义。

## 6. 参数与尺度

- $\sigma$：Gaussian 导数尺度。中心波长/线宽与 $\sigma$ 的关系依赖响应定义，不能用一个固定像素数适用于所有分辨率。
- $\beta$：各向异性惩罚强度，控制对切向曲率的敏感度。过大偏向极细直线，过小会保留斑点。
- $\varepsilon$：防止除零，应相对归一化 Hessian 的典型平方尺度定义。
- 响应阈值：可作用于绝对曲率、尺度归一化曲率或跨尺度最大值；单位不同，不能直接互换。
- 极性：亮脊用 $(\mathbf e_1,\lambda_1)$ 作法向，暗谷用 $(\mathbf e_2,\lambda_2)$ 作法向。改变极性需同步改变法向、曲率符号和中心响应。
- 像素间距：Hessian 的空间导数要按 $h_1,h_2$ 计算；非方形像素不校正会使主方向和响应幅值偏斜。
- 尺度序列：步长过大可能漏掉最佳线宽；步长过小增加计算量与重复候选。
- 中心线后处理：法向插值、脊线追踪和交叉点规则都会改变拓扑，不属于 Hessian 本身。

## 7. 复杂度与数值问题

对每个尺度，若 Gaussian 导数支撑面积为 $O(R_\sigma^2)$，直接二维卷积为 $O(HWR_\sigma^2)$；可分离 Gaussian/导数或递归近似通常接近 $O(HW)$ 与小尺度系数。每个像素只需计算 $2\times2$ 对称 Hessian 的解析特征值和方向，额外时间 $O(HW)$，存储主要来自图像、三个二阶导数和输出。

常见数值问题：

- 特征值排序若只按绝对值，可能把切向和法向交换，导致 90 度方向错误。
- 暗谷仍沿 $\mathbf e_1$ 做非极大值抑制，会把切线当法向并产生约 90 度方向错误。
- 两个特征值接近时主方向不稳定；各向同性斑点处不应强行赋给唯一脊线方向。
- 不同库的 Hessian 符号和 vesselness 归一化不同，阈值不可直接迁移。
- 未乘 $\sigma^2$ 时，多尺度曲率幅度不可直接比较。
- 二阶中心差分噪声增益很高，低对比图像应先检查输出方差。
- 在 8 位或窄整数上计算二阶导数极易溢出；应使用浮点。
- 边界零填充把外部零当作结构，可能造成一圈假“亮脊/暗谷”。
- 交叉点处只取单一法向会错误抑制其中一条分支。

## 8. 历史来源与关系

Hessian 二阶结构广泛用于脊线、谷线、血管增强、道路提取和指纹分析。Haralick、Lindeberg、Frangi 等工作分别从离散曲率、尺度空间和血管增强角度讨论相关思想，具体首次归属、题名与出版信息需逐项核验。本卡不把任一 vesselness 公式当作唯一“脊线检测”。

与拉普拉斯的关系：拉普拉斯是 Hessian 的迹，只保留两个主曲率之和，会丢失各向异性；与结构张量的关系：结构张量是梯度外积的邻域平均，擅长方向/边缘，而 Hessian 描述强度面的二阶曲率；与 Canny 的关系：Canny 寻找一阶梯度幅值沿法向的极大，脊线检测寻找二阶法向曲率的极值并关注中心线。

## 9. 工程选型

| 需求 | 数学选择 | 工程后果 |
|---|---|---|
| 亮血管/道路增强 | Gaussian Hessian + 亮脊响应 | 可给方向和尺度，交叉点仍难 |
| 暗线/谷线 | 暗谷极性或取反图像 | 阈值和方向符号需同步改变 |
| 斑点与线状结构分离 | 两个特征值/各向异性比 | 依赖 $\sigma$ 和线宽模型 |
| 亚像素中心线 | 法向二次插值/极值抑制 | 定位更好，需防止跳线 |
| 多尺度宽度估计 | 尺度维响应极值 | 结果与滤波器和归一化绑定 |
| 实时二维提取 | 固定少量尺度 + 解析 $2\times2$ 特征值 | 可并行，阈值和边界须校准 |

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 细线被系统漏检 | $\sigma$ 过大或响应阈值过高 | 用已知宽度亮线扫描 $\sigma$ 与阈值 |
| 噪声斑点被当细线 | 未做各向异性比或未取法向中心 | 显示 $\lambda_1,\lambda_2$ 和比值 |
| 所有方向偏转 90 度 | 暗谷未使用 $\mathbf e_2$，或特征向量排序错误 | 用亮脊与暗谷分别测试水平和 45 度线 |
| 多尺度阈值不可比 | 未使用 $\sigma^2$ 归一化 | 比较原始与归一化曲率的尺度曲线 |
| 方形斑点出现脊线 | 各向同性斑点的两曲率都大 | 用圆盘/高斯斑块检查 $\beta$ 响应 |
| 图像边界出现假线 | 零填充导致边界二阶变化 | 常数图测试不同边界模式 |
| 交叉点断成两段 | 单一主方向与非极大值抑制 | 构造 X 型线并检查局部 Hessian |
| 中心线台阶明显 | 只做固定像素邻域比较 | 比较法向插值前后的连续性和角度误差 |

## 11. 与其他算法的关系

相关入口：[第 05 章](../README.md)、[Canny](05-07-canny-edge-detection.md)、[LoG](05-06-laplacian-of-gaussian.md)、[结构张量](04-07-structure-tensor.md)、[梯度域概念](../concepts/梯度域.md)、[采样与混叠概念](../concepts/采样、重建与混叠.md)。

| 关系 | 算法 | 连接点 |
|---|---|---|
| 前序 | Gaussian 平滑 | 控制二阶导数的噪声和尺度 |
| 相关 | Hessian 角点/斑点检测 | 同样用特征值，但目标是各向同性极值 |
| 相关 | 结构张量 | 梯度方向统计与强度二阶曲率互补 |
| 同章 | Canny | 边缘极大 vs 线状脊中心 |
| 同章 | 拉普拉斯 | 曲率迹，丢失各向异性 |
| 后续 | 血管/道路追踪 | 使用脊中心、方向和尺度构建曲线 |
