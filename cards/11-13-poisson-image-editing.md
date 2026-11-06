---
id: 11-13
title: Poisson Image Editing
chapter: 11
family:
  - 梯度域
  - 变分
  - PDE
status: 复核
first_published: 2003
source: Pérez, Gangnet, Blake
implementations:
  - OpenCV seamlessClone
---

# Poisson Image Editing

> 本页是算法卡格式样例。公式、历史信息和实现说明仍需在稳定版前完成逐项核验。

## 1. 问题与假设

给定目标图像 $f^*$、源图像 $g$ 和待编辑区域 $\Omega$，把源区域的纹理、渐变或局部结构嵌入目标图像，同时保持目标区域边界连续。

基本假设：

- 源区域的梯度比其绝对颜色值更能表达需要迁移的结构。
- 目标区域边界是可信的，可直接作为重建约束。
- 各颜色通道可独立求解，或按统一结构耦合求解。
- 图像在线性光空间或至少一致的编码空间中比较。

## 2. 数学定义

定义区域：

$$
\Omega\subset\mathbb{R}^2,
\qquad
\partial\Omega
=
\overline{\Omega}\setminus\operatorname{int}(\Omega).
$$

引导梯度取源图像梯度：

$$
\mathbf{v}(x)
=
\nabla g(x).
$$

目标函数为：

$$
\min_f
\int_{\Omega}
\|\nabla f-\mathbf{v}\|_2^2\,dx
\quad
\text{s.t.}
\quad
f|_{\partial\Omega}
=
f^*|_{\partial\Omega}.
$$

该模型只约束区域内部梯度，边界值负责确定低频项。

## 3. 核心推导

对泛函：

$$
J[f]
=
\int_{\Omega}
\|\nabla f-\mathbf{v}\|_2^2\,dx
$$

做一阶变分，得到 Euler-Lagrange 方程：

$$
\Delta f
=
\nabla\cdot\mathbf{v}
\quad
\text{in }\Omega.
$$

这解释了为什么离散实现最终是稀疏线性系统。令 $L_{\Omega}$ 为区域内部像素构成的图拉普拉斯矩阵，则：

$$
L_{\Omega}\mathbf{f}_{\Omega}
=
\mathbf{b}.
$$

对像素 $p\in\Omega$：

$$
|N_p|f_p
-
\sum_{q\in N_p\cap\Omega}f_q
=
\sum_{q\in N_p\cap\partial\Omega}f_q^*
+
\sum_{q\in N_p}v_{pq},
$$

其中 $N_p$ 是像素邻域，$v_{pq}$ 是沿 $p\to q$ 的离散引导梯度。

## 4. 解的性质

- 目标函数关于 $f$ 是凸二次型。
- 固定边界后，内部解通常唯一。
- 重建结果匹配的是积分意义下的梯度，不是逐像素颜色。
- 区域内部可能出现低频颜色漂移。
- 边界颜色、颜色空间和引导场定义会显著影响结果。
- 若引导场来自多个不可积方向，重建给出最小二乘意义下的近似势函数。

## 5. 离散算法

```text
Algorithm 1: Discrete Poisson Image Editing
1. 指定目标图像 f*、源图像 g 和编辑区域 mask。
2. 对区域内每个像素构造引导梯度 v_pq。
3. 建立稀疏矩阵 L_Omega 和右端项 b。
4. 将边界像素值写入 b。
5. 用共轭梯度、多重网格或稀疏直接法求解 L_Omega f_Omega = b。
6. 将结果写回目标图像。
```

对于矩形区域且边界条件规则，可使用 Fourier 或 DCT 方法。一般掩码区域通常使用通用稀疏求解器。

## 6. 参数与尺度

经典 Poisson 编辑的主要离散选择不是连续阈值，而是：

- 邻域结构：4 邻域或 8 邻域。
- 引导梯度：源梯度、目标梯度或混合梯度。
- 边界宽度和掩码羽化方式。
- 线性求解器容差。
- 颜色空间与通道处理方式。

若使用 Screened Poisson，还会增加数据项权重 $\lambda$。$\lambda$ 的量纲与拉普拉斯算子的离散尺度有关，不能脱离像素间距和邻域定义单独比较。

## 7. 复杂度与数值问题

设区域内像素数为 $n$，邻域边数为 $m$。稀疏矩阵存储为 $O(n+m)$，共轭梯度每轮乘法为 $O(n)$，迭代次数依赖条件数。

常见数值问题：

- 条件数随区域尺度和边界复杂度增加。
- 大掩码用直接法可能占用过高内存。
- 颜色跨度大时，单个全局 Poisson 解可能产生不自然低频漂移。
- 掩码锯齿会导致边界约束与区域内部不一致。

## 8. 历史来源与关系

Poisson Image Editing 由 Pérez、Gangnet 和 Blake 在 2003 年提出，把梯度域图像编辑写成带 Dirichlet 边界的 Poisson 方程。

其直接前序包括 Laplacian Pyramid Blending 和图像修复中的 PDE 方法。后续扩展包括：

- Mixed Gradient Poisson Editing：逐点选择源梯度或目标梯度。
- Screened Poisson Reconstruction：加入数据项，减少无边界和低频漂移问题。
- Poisson Matting：把同一重建思想用于 alpha 通道。
- 梯度域融合和 HDR 压缩：改变引导场的构造方式。

## 9. 工程选型

| 需求 | 数学选择 | 常见实现 |
|---|---|---|
| 普通无缝粘贴 | 源梯度 + Dirichlet 边界 | 稀疏 Poisson 求解 |
| 保留目标强边缘 | 源/目标混合梯度 | 逐边选择后重建 |
| 减少颜色漂移 | 加入数据项 | Screened Poisson |
| 大面积规则区域 | 快速频域求解 | DCT / Fourier |
| 实时交互预览 | 降采样 + 多重网格 | 多尺度求解 |

工程选择必须说明它改变了目标函数的哪一项，而不只是替换一个库函数参数。

## 10. 失效场景与诊断

| 现象 | 可能原因 | 诊断方式 |
|---|---|---|
| 区域颜色整体漂移 | 梯度缺少低频信息 | 检查边界值和 Screened 数据项 |
| 接缝仍然可见 | 掩码边界或颜色空间错误 | 可视化边界约束与梯度残差 |
| 纹理被压平 | 引导场退化或过度平滑 | 比较源/重建梯度直方图 |
| 解发散或过慢 | 条件数高、容差过严 | 记录 CG 残差和迭代数 |
| 强边缘缺失 | 混合梯度选择错误 | 可视化边界处梯度选择 |

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 前序 | Laplacian Pyramid Blending | 多尺度梯度和边界融合 |
| 同族 | Screened Poisson Reconstruction | 增加像素数据项 |
| 同族 | Poisson Matting | 对 alpha 通道做梯度域重建 |
| 后续 | 梯度域融合与编辑 | 扩展引导场构造 |
