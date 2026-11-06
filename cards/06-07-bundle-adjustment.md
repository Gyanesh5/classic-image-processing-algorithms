---
id: 06-07
title: Bundle Adjustment
chapter: "06"
family:
  - 非线性最小二乘
  - 多视图几何
  - 稀疏优化
status: 复核
first_published: 2000（现代综述；早期思想见 1950 年代）
source: Triggs 等（2000）Bundle Adjustment — A Modern Synthesis；完整题录待核验
implementations:
  - Ceres Solver
  - g2o
  - GTSAM
formulation: 非线性最小二乘 / 稀疏图优化
---

# Bundle Adjustment

> Bundle adjustment 把相机姿态、内参和三维路标放在同一个重投影误差目标中联合估计。它的核心不是某个单次闭式变换，而是在规范固定、外点受控和初值合理时求解大型稀疏非线性最小二乘问题。

## 1. 问题与假设

给定 $m$ 个相机对 $n$ 个三维点的观测。相机 $i$ 的参数记为 $\boldsymbol{\theta}_i$，三维点 $j$ 记为 $\mathbf X_j\in\mathbb R^3$，观测像素为 $\tilde{\mathbf x}_{ij}$。可见性集合记为 $\mathcal V$。目标是估计 $\{\boldsymbol{\theta}_i\}$ 与 $\{\mathbf X_j\}$，使命中观测的重投影残差最小。

基本假设是：相机投影模型已知；观测已去畸变或把畸变参数纳入状态；匹配关系已知；主要误差可近似为零均值高斯；错误匹配通过鲁棒核、删点或随机采样控制。图像边界本身不是优化约束，但落在图像外的投影没有有效观测，必须由可见性掩码排除。状态还会受到全局相似变换或坐标系变换影响，因此至少要固定一个规范。

## 2. 数学定义

设相机投影函数为 $\pi_i(\boldsymbol{\theta}_i,\mathbf X_j)\in\mathbb R^2$。单个残差为
$\mathbf r_{ij}=\tilde{\mathbf x}_{ij}-\pi_i(\boldsymbol{\theta}_i,\mathbf X_j)$。
若使用各向异性噪声协方差 $\boldsymbol{\Sigma}_{ij}$，数据项可取马氏距离

$$
E(\boldsymbol{\Theta},\mathbf X)=\sum_{(i,j)\in\mathcal V}\mathbf r_{ij}^{\mathsf T}\boldsymbol{\Sigma}_{ij}^{-1}\mathbf r_{ij}+\sum_k\rho_k(\|\mathbf s_k\|_2^2),
$$

其中 $\mathbf s_k$ 是额外先验残差，$\rho_k$ 是鲁棒核。把所有状态压成 $\mathbf z$ 后，
$\widehat{\mathbf z}=\arg\min_{\mathbf z}\frac12\sum_{k\in\mathcal R}\rho_k(\|\mathbf r_k(\mathbf z)\|_2^2)$。

对应像素坐标必须声明原点、像素中心、坐标轴方向和物理像素间距；时间戳同步误差应另建状态或先校正，不能混入纯几何残差。

## 3. 核心推导

在当前估计处线性化：$\mathbf r(\mathbf z+\Delta\mathbf z)\approx\mathbf r(\mathbf z)+\mathbf J\Delta\mathbf z$。把鲁棒核转成权重 $\mathbf W$，正规方程为

$$
(\mathbf J^{\mathsf T}\mathbf W\mathbf J)\Delta\mathbf z=-\mathbf J^{\mathsf T}\mathbf W\mathbf r.
$$

令 $\mathbf H=\mathbf J^{\mathsf T}\mathbf W\mathbf J$、$\mathbf g=\mathbf J^{\mathsf T}\mathbf W\mathbf r$，相机块与路标块的结构为
$\begin{bmatrix}\mathbf B&\mathbf E\\\mathbf E^{\mathsf T}&\mathbf C\end{bmatrix}
\begin{bmatrix}\Delta\mathbf z_c\\\Delta\mathbf z_p\end{bmatrix}
=-\begin{bmatrix}\mathbf g_c\\\mathbf g_p\end{bmatrix}$。
若 $\mathbf C$ 可逆，Schur 补给出

$$
\left(\mathbf B-\mathbf E\mathbf C^{-1}\mathbf E^{\mathsf T}\right)\Delta\mathbf z_c=-\mathbf g_c+\mathbf E\mathbf C^{-1}\mathbf g_p,
\qquad
\Delta\mathbf z_p=\mathbf C^{-1}(-\mathbf g_p-\mathbf E^{\mathsf T}\Delta\mathbf z_c).
$$

这就是把路标消元、只显式求解相机增量的基本推导。LM 阻尼、固定规范、置信域和鲁棒权重重估共同决定实际迭代。

## 4. 解的性质

目标函数关于状态通常非凸，结果依赖初值与匹配质量；即使没有外点，投影几何也可能存在多解。固定一个相机或联合施加先验后，规范自由度消失。局部极小点附近，若加权 Hessian 在商空间上正定，则 Gauss-Newton/LM 有局部收敛保证。

误差协方差可近似为 $\mathbf H^{+}$ 在规范固定子空间中的逆；没有规范固定时 $\mathbf H$ 奇异。参数标定的尺度、焦距与深度之间存在耦合，不能把任意单个参数的方差解释成独立可辨识性。鲁棒核降低大残差权重，但不自动判定何者为外点。

## 5. 离散算法

```text
1. 读取相机初值、三维点初值、内参、观测和可见性掩码。
2. 固定规范，建立残差、Jacobian 和鲁棒核尺度。
3. 每轮迭代统计每个观测的残差与 Huber/Cauchy 权重。
4. 组装相机块、路标块及交叉块，执行 Schur 消元。
5. 用预条件迭代或稀疏分解求相机增量，再回代路标增量。
6. 试探更新；仅在目标下降或置信域接受条件满足时更新。
7. 重估外点、协方差和收敛指标，输出商空间协方差。
```

稀疏排序、消元顺序和预条件会改变实际速度，但不改变目标本身；任何近似求解都要报告停止阈值。

## 6. 参数与尺度

相机通常有 6 自由度位姿，加内参和畸变项；每个点有 3 个未知量。固定规范后相机增量维度相应减少。鲁棒核阈值应与像素噪声尺度一致：在像素坐标中工作就按像素设阈值，在归一化坐标中工作就换算阈值。LM 的 $\lambda$ 是求解器的无量纲阻尼，不是物理正则化参数。降采样图像上的阈值不能直接复用到原分辨率。

## 7. 复杂度与数值问题

设状态维度为 $d$、残差数为 $q$。稠密正规方程求解约 $O(d^3)$，显式 Hessian 内存 $O(d^2)$；Schur 消元把主求解降到相机块规模，但仍需处理路标块和填充。每个观测的 Jacobian 成本取决于投影模型。大规模问题常采用稀疏 Cholesky、预条件共轭梯度或增量式 BA。

常见问题包括相机位姿用欧拉角表示时的万向节奇异、四元数未归一化、焦距与深度尺度漂移、像素坐标单位混用、坏匹配拖拽局部解，以及 LM 阻尼过大导致停滞。必须检查正规方程残差、条件数和更新前后目标，而不是只看迭代次数。

## 8. 历史来源与关系

光束法平差源自摄影测量中的多片联合平差。现代计算机视觉综述常引用 Triggs、McLauchlan、Hartley 与 Fitzgibbon 在 2000 年发表的 *Bundle Adjustment — A Modern Synthesis*；正式出版题录仍待核验。它与 RANSAC、特征匹配和非线性最小二乘共同构成多视图重建后端，但 RANSAC 负责离散内点假设，BA 负责连续参数精化。

## 9. 工程选型

| 条件 | 选择 | 代价 |
|---|---|---|
| 小规模、快速原型 | 稠密 Gauss-Newton/LM | 实现简单，Hessian 昂贵 |
| 多相机、大路标集 | Schur 补 + 稀疏求解 | 需要稳定消元与排序 |
| 外点较多 | 鲁棒核 + 内点复检 | 非凸性增强，阈值敏感 |
| 在线系统 | 滑动窗口/增量 BA | 需维护边缘化先验 |

## 10. 失效场景与诊断

所有点都集中在少数平面时，深度与位姿可能病态；纯旋转、焦距未定或重复纹理会产生规范/匹配歧义。若优化后重投影误差下降而生成长条拉伸点云，通常是视角基线不足或退化。诊断最小集合是：逐视图内点数、残差分布、Hessian 条件数、规范固定前后目标差、外点重投影与相机轨迹连续性。

## 11. 与其他算法的关系

BA 的观测通道依赖特征匹配，鲁棒初始化通常由随机采样完成；相机模型和畸变系数需与投影函数一致。可回看[第 06 章](../README.md)的几何主线，并以[算法清单](../README.md)中的 `06-05`、`06-06`、`06-11` 为交叉入口。
