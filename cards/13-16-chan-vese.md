---
id: 13-16
title: Chan-Vese 模型
chapter: "13"
family:
  - 区域型变分
  - 水平集
  - 分段常数模型
status: 复核
first_published: 2001
source: Chan 与 Vese（2001），题录待核验
implementations:
  - 自定义水平集 PDE
  - scikit-image chan_vese
formulation: 两区域变分 / 水平集
---

# Chan-Vese 模型

> Chan-Vese 模型用两个常数近似区域内外的平均颜色，并通过水平集更新边界。它不依赖强梯度，因而能处理模糊或弱边缘；代价是假设区域内近似分段常数，复杂纹理和渐变会被错误压平。

## 1. 问题与假设
给定图像 $I:\Omega\to\mathbb R$ 和初始闭合曲线，估计内部平均 $c_1$、外部平均 $c_2$ 及隐式边界 $\phi$。边界长度控制分割复杂度，面积项可调节对内部区域的偏好。

假设目标与背景在颜色或灰度上近似分段常数，区域内部的渐变和纹理不是主要信号。图像边界采用 Neumann 条件；图像外不定义 $c_1,c_2$。多通道图像可直接用向量范数，或先在明确颜色空间定义距离。

## 2. 数学定义
采用 $\phi>0$ 表示内部、$\phi<0$ 表示外部，并用正则化 Heaviside 函数 $H_\varepsilon(\phi)$。两区域能量写为

$$
E(c_1,c_2,\phi)=
\mu\oint_C ds
+\nu\int_\Omega H_\varepsilon(\phi)\,dx
+\lambda_1\int_\Omega |I-c_1|^2H_\varepsilon(\phi)\,dx
+\lambda_2\int_\Omega |I-c_2|^2(1-H_\varepsilon(\phi))\,dx.
$$

固定 $\phi$ 时，区域均值由加权平均给出：

$$
c_1=
\frac{\int I(x)H_\varepsilon(\phi(x))dx}
{\int H_\varepsilon(\phi(x))dx},
\qquad
c_2=
\frac{\int I(x)(1-H_\varepsilon(\phi(x)))dx}
{\int (1-H_\varepsilon(\phi(x)))dx}.
$$

图像边界使用 $\partial_n\phi=0$；零水平集接近边界时，Heaviside 面积按有效像素计算。

## 3. 核心推导
固定 $\phi$ 对 $c_1,c_2$ 求导，得到上面的区域均值。对 $\phi$ 取变分并用梯度下降，得到

$$
\frac{\partial\phi}{\partial t}
=
\delta_\varepsilon(\phi)
\left[
\mu\nabla\cdot\frac{\nabla\phi}{\|\nabla\phi\|}
-\nu
-\lambda_1|I-c_1|^2
+\lambda_2|I-c_2|^2
\right].
$$

前两项控制边界长度与内部面积，后两项让像素倾向被更接近的均值解释。交替更新 $c_1,c_2$ 与水平集 PDE，可形成常用的数值流程。

## 4. 解的性质
- 固定区域均值时，PDE 仍是非凸水平集演化，可能停在局部极小值。
- $\nu>0$ 促使内部缩小，$\nu<0$ 促使内部扩张；符号依赖本文约定。
- 目标内部有明显亮度梯度时，单个 $c_1$ 无法准确拟合。
- 两区域模型不自动处理多相、透明或重叠结构。
- 结果依赖初始轮廓、$\mu,\nu,\lambda_1,\lambda_2$ 和正则化宽度。

## 5. 离散算法
```text
Algorithm 1: Two-region Chan-Vese
1. 初始化 phi，内部正、外部负，并取正则化 Heaviside/Dirac。
2. 用 H(phi) 加权计算 c1，用 1-H(phi) 加权计算 c2。
3. 计算两个区域的数据项差和曲率项。
4. 用稳定的显式/半隐式格式更新 phi，检查 dt。
5. 可选地对 phi 做平滑或符号距离重初始化。
6. 更新 c1,c2，直到能量或轮廓变化足够小。
7. 输出零水平集、c1、c2 和能量分量。
```

多通道时将 $|I-c_k|^2$ 替换为通道平方和，并统一各通道尺度。

## 6. 参数与尺度
$\mu$ 与边界长度乘子匹配，$\nu$ 与面积乘子匹配；$\lambda_1,\lambda_2$ 平衡内外拟合。若图像动态范围乘以 2，平方数据项会乘以 4，边界项也应重新标定。$\varepsilon$ 控制水平集的数值软化宽度，不应小于一个空间步长。分辨率变化会改变边界像素长度，固定 $\mu$ 可能产生不同平滑程度。

## 7. 复杂度与数值问题
设像素数为 $N$、迭代数为 $T$、通道数为 $C$。每轮计算区域均值、数据项、曲率和水平集更新为 $O(CN)$，总时间 $O(CTN)$，空间 $O(N)$。若每轮重新初始化或使用多尺度，需另计成本。

风险包括 $H_\varepsilon$ 与图像面积权重混淆、内部/外部符号写反、某一区域为空导致除零、$|I-c|^2$ 溢出、边界外推和 $\delta_\varepsilon$ 过宽。诊断需输出 $c_1,c_2$、内外像素数、能量分量和零水平集长度。

## 8. 历史来源与关系
Chan 与 Vese 在 2001 年提出 Active Contours Without Edges，以区域拟合替代纯边缘停止；正式卷期和页码待核验，本卡不填写 DOI。后续多相 Chan-Vese、分段光滑模型和多尺度实现扩展了单一常数假设。

[水平集方法](13-15-level-set-method.md)提供隐式曲线数值基础；[Geodesic Active Contours](13-14-geodesic-active-contours.md)主要依赖边缘指示函数；[Snake 主动轮廓](13-13-snake-active-contour.md)通常是显式曲线和边缘势。

## 9. 工程选型
| 需求 | 选择 | 注意点 |
|---|---|---|
| 弱边缘、区域近似均匀 | 两区 Chan-Vese | 渐变/纹理需增强模型 |
| 多物体分相 | 多相水平集 | 初始化与标签竞争 |
| 快速预览 | 降采样 + 少迭代 | 细节需局部精化 |
| 复杂纹理 | 先用纹理特征或图割 | 原始灰度假设不成立 |

## 10. 失效场景与诊断
| 症状 | 可能原因 | 最小诊断 |
|---|---|---|
| 内部全部被吞并 | $\nu$ 过大或均值碰撞 | 检查 $c_1,c_2$ 和面积项 |
| 边界穿过渐变区 | 分段常数假设不成立 | 查看内外残差图 |
| 轮廓不变化 | $\delta$ 支撑过窄或数据项相等 | 输出水平集更新幅度 |
| 区域均值不稳定 | 区域几乎为空 | 统计加权像素数 |

## 11. 与其他算法的关系
章节入口见[第 13 章](../README.md)。本卡以 [水平集方法](13-15-level-set-method.md)为数值骨架，并与 [Geodesic Active Contours](13-14-geodesic-active-contours.md)形成“区域拟合”和“边缘加权长度”的对照。
