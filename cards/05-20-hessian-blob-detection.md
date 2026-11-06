---
id: 05-20
title: Hessian blob 检测
chapter: "05"
family:
  - Hessian 行列式
  - 尺度空间
  - 斑点检测
status: 复核
first_published: 1990s-2000s（具体首次归属待核验）
source: Lindeberg 等尺度空间 Hessian/blob 检测工作，题录待核验
implementations:
  - scikit-image blob_log / blob_doh
  - OpenCV SimpleBlobDetector
  - 自定义 Gaussian Hessian 尺度极值
formulation: 连续 Hessian / 离散尺度空间
---

# Hessian blob 检测

Hessian blob 检测器在多个尺度上计算平滑图像的 Hessian 行列式，寻找空间位置与尺度上的联合极值。它响应各向同性的亮斑或暗斑，而不是细线或单方向边缘。尺度归一化、尺度维抑制和阈值共同决定可检测的斑点半径。

## 1. 问题与假设

输入为单通道图像 $I:\Omega\to\mathbb{R}$，目标是输出斑点中心、尺度、极性、响应和可选椭圆形状。假设斑点局部近似二维强度凸起/凹陷，大小处于尺度搜索范围，背景变化可由平滑尺度抑制。强纹理、细线交叉和不规则区域会形成非圆峰。边界外延必须明确；二阶导数对零填充尤其敏感。颜色图需先定义跨通道响应。

## 2. 数学定义

对 $I_\sigma=G_\sigma*I$，连续 Hessian 为

$$
\mathbf H_\sigma(x)=
\begin{bmatrix}
\partial_{11}I_\sigma&\partial_{12}I_\sigma\\
\partial_{12}I_\sigma&\partial_{22}I_\sigma
\end{bmatrix}.
$$

尺度归一化 Hessian 写作

$$
\widetilde{\mathbf H}_\sigma=
\sigma^2\mathbf H_\sigma,
\qquad
D_\sigma(x)=
\det\widetilde{\mathbf H}_\sigma
=\sigma^4\left(
\partial_{11}I_\sigma\partial_{22}I_\sigma
-[\partial_{12}I_\sigma]^2
\right).
$$

在多尺度网格上，斑点候选满足

$$
(x,\sigma)=\operatorname{localmax}
\left\{|D_\sigma(x)|:\sigma\in\Sigma,\ D_\sigma(x)>0\right\},
$$

亮斑和暗斑均满足 $D_\sigma>0$；$D_\sigma<0$ 对应鞍点，极性由 $\operatorname{tr}\widetilde{\mathbf H}_\sigma$ 或特征值符号判断。若使用 LoG 归一化 $\sigma^2\nabla^2I_\sigma$，它与 Hessian 迹相关，但对细线比行列式更敏感。

## 3. 核心推导

对二维 Gaussian 亮斑 $I(x)\propto\exp(-\|x-c\|^2/(2s^2))$，中心处 Hessian 的两个特征值均为负且大小与 $1/s^2$ 有关；乘 $\sigma^2$ 后，当 $\sigma$ 与 $s$ 匹配时响应达到尺度极值。行列式是两个特征值之积，要求两个方向都有曲率；单方向边缘只有一个显著特征值，因此行列式接近零。精确峰值与斑点形状、尺度和响应归一化有关，不能把 $\sigma$ 直接当作直径。

## 4. 解的性质

连续旋转下 Hessian 特征值不变，行列式和尺度极值在理想情形下旋转不变；离散核与方形采样使其近似。亮度缩放 $aI$ 使行列式响应按 $a^2$ 缩放；强度反转只交换极性，行列式仍为正。阈值与输出极性需分别保留。两个重叠斑点在同一尺度可能形成单一峰；尺度维极值可能因步长过粗而偏移。尺度空间极大值不保证唯一，坐标和尺度均需非极大值抑制。

## 5. 离散算法

```text
Algorithm 1: Hessian blob 检测
1. 固定像素间距、sigma 序列、比例因子、边界和极性策略。
2. 对每层生成 Gaussian 二阶导数并按 sigma 的导数阶数归一化。
3. 计算 D_sigma；可选同时保存 Hessian 特征值/各向异性。
4. 在 (x,y,sigma) 三维邻域做非极大值抑制，处理尺度边界层。
5. 用相邻尺度二次插值估计亚像素中心和亚尺度峰。
6. 按响应阈值、重叠和半径范围过滤，输出极性与尺度。
7. 若需要椭圆 blob，用 Hessian/结构张量特征值修正半径。
```

## 6. 参数与尺度

初始 $\sigma$ 对应最小斑点，相邻尺度比例如 $2^{1/S}$ 决定尺度分辨率；层数过大增加冗余和重复峰。行列式阈值依赖位深、强度单位和归一化约定。$\sigma$ 与斑点半径的换算应由核定义和测试标定，不能固定写成半径等于 $\sigma$。非方形像素要在导数中乘 $1/h_1,1/h_2$，否则行列式和方向被拉伸。

## 7. 复杂度与数值问题

每层 Gaussian 平滑与二阶导数若可分离计算为 $O(HW)$（直接二维卷积为 $O(HWK_\sigma)$），总时间随尺度层数 $N_\sigma$ 线性；存储可流式保留相邻层，空间 $O(HW)$，若全保存为 $O(HWN_\sigma)$。行列式是两个相近乘积之差，大尺度、低对比区域会出现抵消误差，宜用双精度或稳定缩放。尺度归一化指数必须与 Hessian 导数阶数一致；尺度边界层不能当内部峰。

## 8. 历史来源与关系

尺度空间 Hessian 和 Hessian 行列式斑点检测与 Lindeberg 等工作密切相关，后续数字斑点检测明确了尺度归一化与空间-尺度极值。具体首次归属、题名与出版信息待核验。与 [LoG](05-06-laplacian-of-gaussian.md) 相比，本方法使用完整二阶矩阵，能区分线状结构和各向同性斑点；与 [SIFT](05-22-sift.md) 相比，SIFT 的 DoG 主要服务关键点，而本卡强调斑点半径与响应。本卡不列未核验 DOI。

## 9. 工程选型

| 需求 | 选择 | 后果 |
|---|---|---|
| 圆形亮/暗斑 | 多尺度 Hessian 行列式 | 尺度明确，纹理敏感 |
| 只知道大致半径 | 狭小 sigma 区间 | 更快但易漏多尺度目标 |
| 细线抑制 | 行列式而非 Hessian 迹 | 线状响应降低 |
| 椭圆形状 | Hessian/结构张量各向异性 | 需额外轴长估计 |
| 低对比图像 | 相对阈值与浮点 | 依赖噪声和尺度 |

## 10. 失效场景与诊断

| 现象 | 原因 | 最小诊断 |
|---|---|---|
| 线交叉被当 blob | 局部两方向曲率同时强 | 检查 Hessian 特征值比 |
| 斑点半径系统偏小 | 尺度归一化错误 | 合成 Gaussian blob 扫描 |
| 图像边界出现假斑 | 二阶零填充 | 常数图检查边界 |
| 重叠斑点只输出一个 | 空间 NMS 过强 | 显示尺度空间响应切片 |
| 响应随曝光改变 | 绝对阈值 | 做线性亮度缩放回归 |

## 11. 与其他算法的关系

相关入口：[第 05 章](../README.md)、[LoG](05-06-laplacian-of-gaussian.md)、[SIFT](05-22-sift.md)、[SURF](05-23-surf.md)、[结构张量](04-07-structure-tensor.md)、[采样与混叠概念](../concepts/采样、重建与混叠.md)。Hessian blob 是 SURF 快速 Hessian 和 SIFT 尺度选择的上位数学结构。
