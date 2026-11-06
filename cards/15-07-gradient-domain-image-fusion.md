---
id: "15-07"
title: 梯度域图像融合
chapter: "15"
family:
  - 图像融合
  - 梯度重建
  - Poisson 方程
status: 复核
formulation: 加权梯度场 / 变分重建
first_published: 2000s（具体首次工作待核验）
source: 经典梯度域融合与 Poisson 重建文献；题录待核验
implementations:
  - 自定义 Poisson 求解器
  - FFT、共轭梯度或稀疏直接求解
---

# 梯度域图像融合

> 梯度域融合先合并各输入的梯度或高频场，再从该场重建一张可积图像。它直接约束局部变化，因此能减少强度域加权产生的接缝，但重建结果依赖边界条件，原始绝对亮度并不唯一决定。

## 1. 问题与假设

给定已配准图像 $\mathbf I_k:\Omega\to\mathbb R^C$ 和目标梯度权重 $w_k(p)\geq0$，构造融合梯度场

$$
\mathbf v=\sum_{k=1}^{K}w_k\nabla I_k.
$$

输出 $\mathbf F$ 应使 $\nabla\mathbf F\approx\mathbf v$。假设输入在线性光或同一可比较编码域，配准误差较小，且边界条件与求解器一致。梯度的 `curl` 不为零时，一般不存在精确势函数，只能最小二乘重建。

## 2. 数学定义

对各通道独立定义能量

$$
\widehat{\mathbf F}
=\arg\min_{\mathbf F}\int_{\Omega}
\|\nabla\mathbf F-\mathbf v\|_2^2\,dx
+\lambda\int_{\Omega}\|\mathbf F-\mathbf F_0\|_2^2\,dx.
$$

其二阶必要条件为

$$
\Delta\mathbf F=\nabla\cdot\mathbf v
+\lambda(\mathbf F-\mathbf F_0),
$$

并在边界使用 Neumann 条件 $\partial_n\mathbf F=0$，或固定 Dirichlet 边界。无锚定项且只有 Neumann 条件时，解可相差一个全局常数。

## 3. 核心推导

对能量做变分，分部积分后边界项给出自然边界条件。离散时以 $D_x,D_y$ 表示前向差分，$\mathbf v_x,\mathbf v_y$ 为对应融合梯度，求解

$$
\left(D_x^{T}D_x+D_y^{T}D_y+\lambda I\right)\mathbf F
=D_x^{T}\mathbf v_x+D_y^{T}\mathbf v_y+\lambda\mathbf F_0.
$$

矩阵右侧应先检查散度符号和差分方向，否则图像会出现整体翻转或边界错位。无锚定时可固定一个像素或减去均值。

## 4. 解的性质

带正 $\lambda$ 的数据项使二次问题严格凸且通常唯一；纯 Neumann Poisson 问题只有相差常数的解。权重只控制局部梯度，不直接保证颜色一致，因此彩色图还需共享权重或按亮度权重处理。边界像素不可忽略，错误的补零会产生明显暗边。

## 5. 离散算法

```text
1. 配准输入并统一颜色空间、动态范围和掩码。
2. 用同一差分算子计算各图梯度。
3. 由活动度或一致性构造 w_k，并在邻域平滑。
4. 合并梯度，计算散度；选择锚定和边界条件。
5. 用 FFT、共轭梯度或稀疏直接法求解线性系统。
6. 检查残差、可积性、边界和全局偏移后输出。
```

## 6. 参数与尺度

$w_k$ 无量纲，但必须与梯度差分尺度一致；图像缩放后梯度幅值会改变，不能盲目复用阈值。$\lambda$ 的单位与离散 Laplacian 的归一化有关，通常用残差曲线选择。FFT 版本应说明周期边界，稀疏求解器应说明 Neumann/Dirichlet 边界和像素间距。

## 7. 复杂度与数值问题

稠密空间求解的直接法可能达到 $O((HW)^3)$，不可用于普通大图。稀疏 Cholesky、共轭梯度等迭代法通常每步 $O(HW)$，总代价取决于条件数和迭代次数；周期边界的 FFT 求解为 $O(HW\log(HW))$。矩阵接近奇异、梯度不可积、权重尺度失衡和浮点裁剪都会放大偏移。

## 8. 历史来源与关系

本卡将 2000s 梯度域融合与 Poisson 重建视为同一数学脉络，具体首次工作和正式题录待核验。它连接[梯度域概念卡](../concepts/梯度域.md)、[Poisson Image Editing](11-13-poisson-image-editing.md) 和[多曝光图像融合](15-06-multi-exposure-image-fusion.md)，但任务目标分别是场重建、局部编辑和曝光选择。

## 9. 工程选型

| 条件 | 选择 | 代价 |
|---|---|---|
| 小图、周期边界 | FFT Poisson | 快，但边界受限 |
| 大图、一般边界 | 稀疏/迭代求解 | 需预条件和调参 |
| 只求局部修补 | 区域 Poisson | 区域外保持不变 |
| 需要绝对颜色 | 增加锚定或数据项 | 破坏纯梯度独立性 |

## 10. 失效场景与诊断

结果整体偏亮或偏暗，优先检查散度符号、差分方向和常数零空间；边缘出现暗带，检查边界外梯度与法向条件；大区域颜色漂移，检查权重是否只来自亮度而颜色通道独立求解。最小诊断包括梯度场旋度、线性系统残差、边界切向差分和解的均值。

## 11. 与其他算法的关系

章节入口见[第 15 章](../README.md)；与[多曝光图像融合](15-06-multi-exposure-image-fusion.md)相比，本卡不先重建像素再加权，而是先合并梯度。离散小波和其他多尺度梯度表示可参考[离散小波变换](04-04-discrete-wavelet-transform.md)。
