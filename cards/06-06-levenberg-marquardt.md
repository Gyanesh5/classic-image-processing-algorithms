---
id: "06-06"
title: Levenberg-Marquardt
chapter: "06"
family:
  - 非线性最小二乘
  - 信赖域
  - 几何优化
status: 复核
formulation: 阻尼 Gauss-Newton / 信赖域
first_published: 1944/1963；正式题录待核验
source: Levenberg 与 Marquardt 的非线性最小二乘工作
implementations:
  - SciPy least_squares(method="lm" 或 trf)
  - Ceres Solver / OpenCV LevMarq
---

# Levenberg-Marquardt

> Levenberg-Marquardt 在 Gauss-Newton 与阻尼梯度下降之间插值。阻尼大时步长保守，阻尼小时接近二次收敛；每步用实际目标下降与线性模型预测下降的比值决定接受步和调整阻尼。

相关页面：[第 06 章](../README.md)、[06-03 镜头畸变模型](06-03-lens-distortion-model.md)、[06-04 张正友相机标定](06-04-zhang-camera-calibration.md)。

## 1. 问题与假设

给定可微残差 $\mathbf r:\mathbb R^n\to\mathbb R^m$，非线性最小二乘目标为

$$F(\boldsymbol\theta)=\frac12\|\mathbf r(\boldsymbol\theta)\|_2^2=\frac12\sum_{i=1}^{m}r_i(\boldsymbol\theta)^2.$$

记 $J=\partial\mathbf r/\partial\boldsymbol\theta\in\mathbb R^{m\times n}$，梯度 $\mathbf g=J^{\mathsf T}\mathbf r$，Gauss-Newton 方程为 $J^{\mathsf T}J\boldsymbol\delta=-\mathbf g$。LM 加入阻尼：

$$
\left(J^{\mathsf T}J+\lambda D\right)\boldsymbol\delta=-\mathbf g,\qquad
D=\operatorname{diag}\left(\operatorname{diag}(J^{\mathsf T}J)\right)
$$

或 $D=I$。$\lambda>0$ 是阻尼参数。假设 $F$ 在局部可微、参数化无严重冗余、初值处于可收敛盆地、残差单位和权重合理；LM 是局部优化器，不保证全局最优。

## 2. 数学定义

在 $\boldsymbol\theta$ 处做一阶展开：

$$\mathbf r(\boldsymbol\theta+\boldsymbol\delta)\approx\mathbf r(\boldsymbol\theta)+J\boldsymbol\delta,$$

局部二次模型为

$$m(\boldsymbol\delta)=\frac12\|\mathbf r+J\boldsymbol\delta\|_2^2.$$

Gauss-Newton 最小化 $m$；LM 则解一个带椭球约束的近似问题：

$$
\min_{\boldsymbol\delta}m(\boldsymbol\delta)\quad\text{s.t.}\quad\|\boldsymbol\delta\|_{D}^2\leq\Delta^2.
$$

KKT 条件给出 $(J^{\mathsf T}J+\lambda D)\boldsymbol\delta=-J^{\mathsf T}\mathbf r$。约束活跃时 $\lambda>0$，半径 $\Delta$ 与 $\lambda$ 单调对应；直接调 $\lambda$ 是常见实现方式。

## 3. 核心推导

模型预测的下降量为

$$
q(\boldsymbol\delta)=F(\boldsymbol\theta)-m(\boldsymbol\delta)=-\mathbf g^{\mathsf T}\boldsymbol\delta-\frac12\boldsymbol\delta^{\mathsf T}J^{\mathsf T}J\boldsymbol\delta.
$$

实际下降量为

$$\Delta F=F(\boldsymbol\theta)-F(\boldsymbol\theta+\boldsymbol\delta).$$

定义增益比

$$\rho=\frac{\Delta F}{q(\boldsymbol\delta)}.$$

若 $\rho>0$，步长降低目标，接受 $\boldsymbol\theta\leftarrow\boldsymbol\theta+\boldsymbol\delta$；否则拒绝。典型更新为：$\rho>0.75$ 时缩小 $\lambda$（更大步），$\rho<0.25$ 时增大 $\lambda$（更保守），中间区域保持。停止条件应同时包括梯度、步长、残差变化和最大迭代数。

## 4. 解的性质

$\lambda\to0^+$ 时 LM 趋近 Gauss-Newton，局部二次模型可靠时收敛快；$\lambda\to\infty$ 时

$$\boldsymbol\delta\approx-\frac1\lambda D^{-1}\mathbf g,$$

即带预条件的梯度下降。因此 LM 比裸 Gauss-Newton 更适合病态或初值较差的问题，但当 $J$ 秩亏、参数化存在规范自由度或残差非平滑时仍可能停滞。

残差非凸时，目标可能有多个局部极小；通过重投影误差得到的“最优”可能依赖初值和参数化。使用 $D=\operatorname{diag}(J^{\mathsf T}J)$ 不改变理论极小，但改变步长尺度和数值行为。

## 5. 离散算法
```text
1. 定义残差 r(theta)、Jacobian、参数化、权重和停止容差。
2. 由初值计算 F、g、J 和 D。
3. 解 (J^T J + lambda D) delta = -g；可用 Cholesky/QR/稀疏求解。
4. 计算候选 theta+delta 的实际残差和目标变化。
5. 按 rho 接受/拒绝步，并调整 lambda。
6. 检查梯度、步长、相对目标下降和最大迭代数。
7. 输出参数、协方差近似、残差、接受步比例和停止原因。
```

## 6. 参数与尺度
$\lambda$ 是相对阻尼，初值应随 $J^{\mathsf T}J$ 的量级设置。参数单位和尺度差异很大时，应使用对角阻尼或显式参数归一化。$\rho$ 的阈值是算法超参数，不是物理量。协方差常用 $\sigma^2(J^{\mathsf T}J)^{-1}$ 近似，前提是残差模型和局部线性化成立。

## 7. 复杂度与数值问题

每步 Jacobian 计算成本取决于模型；解 $n\times n$ 正规方程通常为 $O(mn^2+n^3)$，稀疏实现可显著降低。$J^{\mathsf T}J$ 会放大条件数，必要时用 QR 或稀疏分解。参数接近规范自由度、残差权重极端或 Jacobian 不连续时，阻尼可能反复增大而未下降。

## 8. 历史来源与关系

候选清单给出 Levenberg 1944、Marquardt 1963 的年份线索。Levenberg 提出阻尼最小二乘，Marquardt 将其发展成实用的非线性最小二乘算法；现代实现常融合信赖域、稀疏线性代数和边界约束。具体正式题录、题名和 DOI 待核验。

## 9. 工程选型

相机标定、Bundle Adjustment、配准和曲线拟合都可把重投影/几何残差交给 LM。稠密小问题可直接正规方程；大稀疏问题用 Schur 补、QR 或专用求解器。若存在边界约束、非平滑鲁棒损失或明显异常值，应选带相应机制的现代变体，而不是只改 $\lambda$。

## 10. 失效场景与诊断

- 目标不下降且 $\lambda$ 不断增大：Jacobian 错误、残差尺度异常或不在可收敛盆地。
- 参数漂移但残差不变：规范自由度/不可辨识参数；固定基准或加先验。
- 首步过大：未按参数尺度归一化；使用对角阻尼或信赖域。
- 收敛到坏局部解：初值或残差模型错误；多种子、多阶段优化。
- 协方差异常：秩亏、权重错误或局部线性化不成立。

## 11. 与其他算法的关系

LM 可精化 [06-02 单应性变换](06-02-homography.md) 的重投影误差和 [06-04 张正友相机标定](06-04-zhang-camera-calibration.md) 的内外参；镜头畸变逆解也可用同类 Newton/最小二乘思想参见 [06-03 镜头畸变模型](06-03-lens-distortion-model.md)。RANSAC 负责粗筛内点，LM 负责内点上的连续优化。
