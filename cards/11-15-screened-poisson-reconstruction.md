---
id: "11-15"
title: Screened Poisson Reconstruction
chapter: "11"
family:
  - 梯度域
  - 筛选泊松方程
  - 像素数据项
status: 复核
first_published: 2008
source: 筛选泊松重建题录及数值分析状态见第 12 节
implementations:
  - 自定义稀疏线性求解
  - 频域筛选泊松求解
formulation: 变分 / 离散凸二次优化
---

# Screened Poisson Reconstruction

> Screened Poisson Reconstruction 在 Poisson 梯度积分中加入像素数据项，使低频颜色由参考图像或屏幕函数锚定，而不是只依赖区域边界。它适合边界不可靠、噪声较大或梯度场不可积的情况。

## 1. 问题与假设
给定引导梯度场 $\mathbf v$、参考图像 $S$ 和权重 $\lambda\ge0$，目标是重建 $F$，使其在内部接近 $\mathbf v$，同时不远离 $S$。$S$ 可以来自目标图、初步融合结果或降噪后的样本。

本卡假设：

- 图像定义在规则网格上，梯度与像素值使用同一颜色空间和强度尺度。
- 参考图 $S$ 与重建图 $F$ 定义在同一像素域；若只在区域 $\Omega$ 内重建，应使用掩码 $m(x)\in\{0,1\}$。
- $\lambda>0$ 时数据项提供绝对强度信息；$\lambda=0$ 时退化为普通 Poisson 重建，需要边界或额外约束。
- 连续公式默认平方可积；离散求解需要声明差分、邻域、边界和颜色通道处理。
- 若使用软边界，应把它写成数据项或加权边界，不能与硬 Dirichlet 条件混为一谈。

## 2. 数学定义
在区域 $\Omega$ 上定义筛选能量：

$$ E(F) = \int_{\Omega} \|\nabla F-\mathbf v\|_2^2\,dx +\lambda \int_{\Omega} (F-S)^2\,dx. $$

若使用空间权重 $m(x)$，第二项写为 $\lambda m(x)(F-S)^2$；本卡后续默认 $\Omega$ 内 $m=1$。一阶变分得到筛选泊松方程：

$$ \lambda F-\Delta F = \lambda S-\nabla\cdot\mathbf v \quad\text{in }\Omega. $$

自然边界条件来自分部积分：

$$ (\nabla F-\mathbf v)\cdot\mathbf n=0 \quad\text{on }\partial\Omega, $$

其中 $\mathbf n$ 是外法向。若额外指定 Dirichlet 边界，则边界值固定，但 $\lambda>0$ 已使解可辨识，二者不能重复理解为同一约束。

## 3. 核心推导
对 $E$ 取一阶变分：

$$ \delta E = 2\int_{\Omega} \langle\nabla F-\mathbf v,\nabla\delta F\rangle\,dx +2\lambda\int_{\Omega}(F-S)\delta F\,dx. $$

对第一项分部积分：

$$ \delta E = 2\int_{\partial\Omega} \langle\nabla F-\mathbf v,\mathbf n\rangle\delta F\,ds +2\int_{\Omega} \left[ -\Delta F+\nabla\cdot\mathbf v +\lambda(F-S) \right]\delta F\,dx. $$

内部变分任意，于是得到 $\lambda F-\Delta F=\lambda S-\nabla\cdot\mathbf v$；若边界变分不固定，则得到自然边界条件。$\lambda$ 越大，解越接近 $S$；$\lambda\to0^+$ 时，数据项退化，方程趋近普通 Poisson 方程。

## 4. 解的性质
- 当 $\lambda>0$ 时，连续能量关于 $F$ 严格凸，解唯一。
- 当 $\lambda=0$ 且没有边界或数据约束时，加上常数仍得到同一梯度解，因此不唯一。
- 参考图 $S$ 负责确定低频和绝对亮度；梯度场负责细节与结构。
- 自然 Neumann 边界不等于强制边界值与目标图一致；它只约束边界上的梯度通量。
- 若 $S$ 与 $\mathbf v$ 冲突，解是在数据保真和梯度保真之间的加权二次折中。
- 多通道可共享 $\lambda$ 或共享引导梯度统计，但通道尺度差异会改变相对权重。

## 5. 离散算法
```text
Algorithm 1: Screened Poisson reconstruction
1. 输入梯度 v、参考图 S、权重 lambda、区域掩码和边界规则。
2. 用指定差分计算散度 div(v)，并组装图拉普拉斯 L。
3. 构造 SPD 系统 A = lambda*I + L，右端 b = lambda*S - div(v)。
4. 对每个颜色通道求解 A*f_c = b_c。
5. 若使用自然边界，不加入 Dirichlet 边界像素；若使用固定边界，则重新排列未知量。
6. 检查残差、能量和区域内低频均值，再写回目标图像。
```

规则区域可用 DCT 或 FFT 求解；一般掩码区域通常使用预条件共轭梯度、多重网格或稀疏直接法。

## 6. 参数与尺度
$\lambda$ 的量纲依赖于拉普拉斯算子和像素间距。若把图像缩放到不同分辨率，离散拉普拉斯每轴约缩放 $1/h^2$，因此保持同一固定 $\lambda$ 通常会改变数据项与梯度项的相对强弱。跨尺度使用时应根据差分定义重新标定。

参考图 $S$ 的可靠性决定较小的 $\lambda$ 是否合理。若 $S$ 含接缝或强噪声，可通过边缘感知权重降低其影响，但这会改变方程为非均匀筛选模型。

## 7. 复杂度与数值问题
设区域内像素数为 $n$，边数为 $m$。稀疏矩阵存储为 $O(n+m)$，矩阵向量乘为 $O(n+m)$，共轭梯度总时间约为 $O(I(n+m))$，其中 $I$ 为迭代次数；直接法通常需要更高的时间和内存。规则网格频域求解可接近 $O(n\log n)$。

$\lambda$ 很小时矩阵接近奇异，残差和常数偏移会放大；$\lambda$ 很大时解接近 $S$，可能只剩很少梯度修正。数值诊断应记录系统条件数、残差、边界通量、参考图残差与梯度残差。

## 8. 历史来源与关系
筛选泊松方程在梯度域重建中的作用是把纯梯度积分变成带绝对强度锚定的凸问题。候选清单将本条目记为 2008 年方法，概念卡列出 Bhat 等 2008 年关于筛选泊松方程的 Fourier 分析；具体算法题录和正式出版信息仍待核验。本卡不填写未经核验的 DOI。

它与 [Poisson Image Editing](11-13-poisson-image-editing.md) 的区别是增加 $\lambda(F-S)^2$；与 [Membrane Interpolation](11-16-membrane-interpolation.md) 的区别是同时保留引导梯度和数据项；与 WLS 的差别在于 WLS 通常使用加权梯度正则，而筛选模型使用固定梯度目标。

## 9. 工程选型
| 需求 | $\lambda$ 的选择 | 求解策略 |
|---|---|---|
| 边界可靠、保持纯梯度 | 接近 0 | Poisson + Dirichlet |
| 减少颜色漂移 | 中等 | SPD 稀疏系统 |
| 参考图噪声较高 | 较小或空间降权 | 加权数据项 |
| 规则大区域 | 任意固定值 | DCT/FFT |
| 任意掩码 | 中等 | 预条件 CG 或多重网格 |

## 10. 失效场景与诊断
| 现象 | 可能原因 | 最小诊断 |
|---|---|---|
| 结果几乎等于参考图 | $\lambda$ 过大 | 降低 $\lambda$ 并比较梯度残差 |
| 低频漂移 | $\lambda$ 过小或参考图错误 | 检查区域内均值与边界通量 |
| 自然边界不贴合目标 | 误以为 Neumann 等于 Dirichlet | 画出边界值和边界通量 |
| 求解不收敛 | 条件数高或预条件不匹配 | 记录残差、迭代数和尺度 |
| 高通细节变淡 | 梯度与参考图冲突 | 分别固定一项做消融 |

## 11. 与其他算法的关系
- 普通 Poisson 重建见 [Poisson Image Editing](11-13-poisson-image-editing.md)。
- 混合梯度变体见 [Mixed Gradient Poisson Editing](11-14-mixed-gradient-poisson-editing.md)。
- 无梯度引导的调和对照见 [Membrane Interpolation](11-16-membrane-interpolation.md)。
- 共享数学结构见[梯度域](../concepts/梯度域.md)。
