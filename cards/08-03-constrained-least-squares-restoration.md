---
id: "08-03"
title: 约束最小二乘复原
chapter: "08"
family:
  - 正则化反卷积
  - 约束优化
  - 线性复原
status: 复核
formulation: 带二次约束的线性最小二乘
first_published: 1970s-1980s（候选范围，待核验）
source: 候选清单记为约束最小二乘图像复原；具体文献待核验
implementations:
  - Tikhonov 正规方程
  - 共轭梯度或 FFT 预条件求解
---

# 约束最小二乘复原

> 约束最小二乘复原在解释观测与抑制噪声之间显式设定约束：在噪声能量或平滑度范围内，选择与模糊模型最一致的图像。拉格朗日乘子把约束转成带边界的二次正则化问题。

相关页面：[第 08 章](../README.md)、[08-01 逆滤波](08-01-inverse-filtering.md)、[08-06 全变差图像复原](08-06-total-variation-restoration.md)。

## 1. 问题与假设

离散线性退化模型为

$$
\mathbf y=\mathbf H\mathbf x+\mathbf n,
$$

其中 $\mathbf x\in\mathbb R^N$，$\mathbf y\in\mathbb R^M$，$\mathbf H$ 是已知卷积、下采样或空间变化模糊算子，$\mathbf n$ 是噪声。假设噪声能量有上界 $\|\mathbf n\|_2^2\le\varepsilon$，且可用二次算子 $\mathbf C$ 表达对解的光滑性或参考先验。$\mathbf C=I$ 对应 Tikhonov 稳定化，$\mathbf C$ 取差分对应平滑约束。

## 2. 数学定义

一个常见形式是

$$
\min_{\mathbf x}\|\mathbf C\mathbf x\|_2^2
\quad\text{s.t.}\quad
\|\mathbf H\mathbf x-\mathbf y\|_2^2\le\varepsilon.
$$

其拉格朗日形式为

$$
\widehat{\mathbf x}
=\arg\min_{\mathbf x}
\left[
\|\mathbf H\mathbf x-\mathbf y\|_2^2
+\gamma\|\mathbf C\mathbf x\|_2^2
\right],
$$

$\gamma\ge0$ 是正则参数。对 $\gamma>0$，最优解满足正规方程

$$
(\mathbf H^{\mathsf T}\mathbf H+\gamma\mathbf C^{\mathsf T}\mathbf C)
\widehat{\mathbf x}
=\mathbf H^{\mathsf T}\mathbf y.
$$

若使用约束 $\|\mathbf x-\mathbf x_0\|_2^2\le\chi$，则把 $\mathbf C(\mathbf x-\mathbf x_0)$ 替换进去。

## 3. 核心推导

目标 $F(\mathbf x)=\|\mathbf H\mathbf x-\mathbf y\|_2^2+\gamma\|\mathbf C\mathbf x\|_2^2$ 的梯度为

$$
\nabla F(\mathbf x)
=2\mathbf H^{\mathsf T}(\mathbf H\mathbf x-\mathbf y)
+2\gamma\mathbf C^{\mathsf T}\mathbf C\mathbf x.
$$

令梯度为零得到正规方程。若 $\gamma$ 由不等式约束界定，则存在拉格朗日乘子使径向方程成立，内点解满足 $\gamma=0$；边界活跃时 $\gamma>0$，通常通过二分或残差拟合使 $\|\mathbf H\mathbf x_\gamma-\mathbf y\|_2^2\approx\varepsilon$。对角占优或足够大的 $\gamma$ 可改善条件数。

## 4. 解的性质

当 $\mathbf H^{\mathsf T}\mathbf H+\gamma\mathbf C^{\mathsf T}\mathbf C$ 正定时正规方程有唯一解；这要求 $\mathbf H$ 与 $\mathbf C$ 无共同零空间，例如 $\gamma>0$ 且 $\mathbf C$ 满列秩。问题关于 $\mathbf x$ 是凸二次优化；$\gamma$ 增大时数据项权重相对下降，解更平滑但对真实细节偏差更大。若 $\mathbf H$ 与 $\mathbf C$ 同时有共同零空间，则对应分量不可辨识。结果依赖 $\mathbf H$ 的边界建模：零、周期、复制和镜像边界会得到不同矩阵与不同边缘复原。

## 5. 离散算法

```text
1. 构建或传入 H，并明确其边界条件；构建差分 C。
2. 估计噪声能量 epsilon 或直接给出 gamma。
3. 解 (H^T H + gamma C^T C)x = H^T y。
4. 若 H 可卷积且采用周期边界，在 FFT 中逐频点求解。
5. 若约束设定 epsilon，用二分搜索 gamma 使残差匹配上界。
6. 检查目标、正规方程残差、条件数和边界外延。
7. 可选择非负投影或参考解，但那会把问题改为带额外约束的变体。
```

空间变化模糊时使用稀疏矩阵或矩阵-free 算子；大图可用共轭梯度。$\mathbf C$ 通常采用前向差分，边界处必须定义镜像、复制或 Neumann 条件。

## 6. 参数与尺度

$\gamma$ 的量纲由 $\mathbf H^{\mathsf T}\mathbf H$ 与 $\mathbf C^{\mathsf T}\mathbf C$ 的尺度决定，不能跨分辨率直接复用。$\varepsilon$ 是观测噪声能量，随像素数和通道数增加。若图像与核归一化改变，应重新标定。差分算子乘以像素间距后，连续域正则权重才具有可比尺度。

## 7. 复杂度与数值问题

卷积算子的周期 FFT 解法为 $O(N\log N)$；稀疏矩阵共轭梯度每步 $O(\operatorname{nnz}(\mathbf H)+N)$，总成本取决于迭代数和条件数。储存大型 $\mathbf H$ 可能为 $O(N^2)$，应使用算子形式。$\gamma$ 过小接近奇异逆滤波，$\gamma$ 过大导致过光滑；浮点精度和边界设置会显著影响残差。

## 8. 历史来源与关系

候选清单给出 1970s-1980s 的约束最小二乘图像复原线索，具体原始文献与正式题录待核验。它把早期逆滤波的频域稳定化表述为确定性的约束优化，与 Wiener 滤波共享二次目标；与全变差复原相比，平滑项保持二次可微，但难以保持锐利边缘。本卡不填入未核验 DOI。

## 9. 工程选型

若退化核近似空间不变且希望稳定、可解释、易求解，应优先构造带边界条件的 Tikhonov 或差分正则化。对实时任务可使用频域闭式解；对空间变化 PSF 使用稀疏或矩阵-free 共轭梯度。工程师应同时保存未裁剪浮点结果、残差和核，以便区分模糊核误差与正则化过强。

## 10. 失效场景与诊断

- 结果边缘暗环或重复：边界算子与实际卷积不一致；切换边界并用脉冲验证。
- 过平滑：$\gamma$ 或 $\varepsilon$ 太大；检查残差是否低于模型可解释范围。
- 噪声仍然放大：$\gamma$ 太小或 $\mathbf C$ 漏掉高频；查看频谱条件数。
- 迭代不收敛：$\mathbf H^{\mathsf T}\mathbf H+\gamma\mathbf C^{\mathsf T}\mathbf C$ 近奇异；增加正则或改用预条件。
- 解出现负值：二次模型不约束范围；若需要非负性，应使用专门的约束求解器。

## 11. 与其他算法的关系

[08-02 Wiener 反卷积](08-02-wiener-deconvolution.md) 在平稳统计假设下给出频域权重，约束最小二乘则允许显式差分算子。[08-06 全变差图像复原](08-06-total-variation-restoration.md) 用 $\ell_1$ 型梯度先验保护边缘。若需要空间变化核，可与空间变化去卷积或盲反卷积联合。
