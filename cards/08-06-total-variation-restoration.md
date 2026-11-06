---
id: "08-06"
title: 全变差图像复原
chapter: "08"
family:
  - 变分正则
  - 边缘保持
  - 凸优化
status: 复核
formulation: 非光滑凸变分 / 原始-对偶或 ADMM
first_published: 1992（候选年份，正式题录待核验）
source: 候选清单记为 Rudin-Osher-Fatemi 型 TV 复原；题录待核验
implementations:
  - Chambolle-Pock 原始-对偶
  - ADMM / 分裂 Bregman
---

# 全变差图像复原

> 全变差复原用梯度的 $\ell_1$ 型范数惩罚振荡，同时保留分段常数或分段光滑结构。它把去噪、去模糊和修补统一成凸变分问题，代价是可能产生阶梯化、细纹理损失和较大的迭代成本。

相关页面：[第 08 章](../README.md)、[08-05 盲反卷积](08-05-blind-deconvolution.md)、[08-07 小波收缩去噪](08-07-wavelet-shrinkage-denoising.md)。

## 1. 问题与假设

一般线性观测模型为

$$
\mathbf y=\mathbf A\mathbf x+\mathbf n,
$$

其中 $\mathbf A$ 可以是恒等、模糊、下采样或掩码采样算子，$\mathbf n$ 是噪声。全变差假设真实图像在大部分区域平滑，但允许有限个明显跳变；噪声被视作高频振荡。模型需要指定像素域、边界条件、动态范围和离散梯度；若图像本身充满细纹理，分段光滑假设会过强。

## 2. 数学定义

连续各向同性 TV 为

$$
\operatorname{TV}(x)=\int_\Omega\|\nabla x(\mathbf p)\|_2\,d\mathbf p,
$$

图像复原目标为

$$
\widehat{\mathbf x}
=\arg\min_{\mathbf x\in\mathcal C}
\left[
\frac12\|\mathbf A\mathbf x-\mathbf y\|_2^2
+\lambda\operatorname{TV}(\mathbf x)
\right].
$$

$\mathcal C$ 可包含 $[0,1]$ 或其他动态范围。离散形式使用前向差分

$$
(D_h\mathbf x)_{r,c}=x_{r,c+1}-x_{r,c},\qquad
(D_v\mathbf x)_{r,c}=x_{r+1,c}-x_{r,c},
$$

并定义 $\operatorname{TV}(\mathbf x)=\sum_{r,c}\sqrt{(D_hx)^2+(D_vx)^2+\delta^2}$，$\delta>0$ 是数值光滑项。若使用各向异性 TV，则换成 $|D_hx|+|D_vx|$。

## 3. 核心推导

先看一维去噪的 TV 对偶。记 $p$ 为与梯度同形的对偶变量，满足 $|p_i|\le1$。$\operatorname{TV}(x)=\max_{\|p\|_\infty\le1}\langle Dx,p\rangle$ 的 Fenchel 对偶给出

$$
\min_x\frac12\|x-y\|_2^2+\lambda\|Dx\|_1.
$$

其最优条件为 $x-y+D^{\mathsf T}p=0$，并可写成 $x=y-\lambda D^{\mathsf T}p$；对偶变量通过对偶上升或投影梯度求。对于一般 $\mathbf A$，采用原始-对偶：

$$
p^{(k+1)}=\operatorname{proj}_{\|\cdot\|_\infty\le\lambda}
\left(p^{(k)}+\sigma D\bar{\mathbf x}^{(k)}\right),
$$

$$
\mathbf x^{(k+1)}=\operatorname{proj}_{\mathcal C}
\left(\mathbf x^{(k)}-\tau
\mathbf A^{\mathsf T}(\mathbf A\mathbf x^{(k)}-\mathbf y)
-\tau D^{\mathsf T}p^{(k+1)}\right),
$$

其中 $\bar{\mathbf x}$ 是外推变量，$\tau,\sigma>0$ 满足步长条件。

## 4. 解的性质

数据项和 TV 均为凸函数，在 $\mathbf A$ 足够可辨识且 TV 有界时目标有解；由于 TV 在常数图上为零，它不强制唯一，且零空间中的常值平移可能由数据项约束。$\lambda$ 控制尺度：增大时更多梯度被压成零，导致分段常数。各向同性 TV 比逐坐标 $\ell_1$ 更接近旋转不变，但数值实现可能破坏严格旋转对称。边界差分必须配套 Neumann、镜像或零边界；不同选择会改变边缘能量。

## 5. 离散算法

```text
1. 归一化图像，定义 A、动态范围 C、梯度差分和边界。
2. 选择各向同性或各向异性 TV，设定 lambda、delta 和步长。
3. 初始化 x 为 y 或稳定逆解，初始化对偶变量 p=0。
4. 交替更新 p 的投影梯度和 x 的数据项/散度项。
5. 施加范围投影；可选非负或无观测区域的固定约束。
6. 监控原始残差、对偶残差、能量和梯度直方图。
7. 用固定迭代预算或相对变化停止，保存参数与边界。
```

修补问题可用掩码 $\mathbf M$，只对 $\mathbf M$ 内像素计算数据项；边界分为图像外边界和修补区域边界，二者不能混为同一种条件。

## 6. 参数与尺度

$\lambda$ 的量纲取决于数据项与梯度差分尺度；像素间距变大时 TV 项和差分值会改变，必须重新标定。$\delta$ 过小会使平方根梯度不稳定，过大则接近二次平滑并削弱边缘保持。原始-对偶步长由算子范数决定，图像尺寸变化后不能沿用固定步长。若对多通道联合 TV，应说明是通道分别求模还是联合梯度。

## 7. 复杂度与数值问题

每步进行一次 $\mathbf A$、$\mathbf A^{\mathsf T}$ 和梯度/散度运算；直接实现为 $O(KN)$，FFT 卷积时为 $O(KN\log N)$，存储 $O(N)$。TV 项在梯度为零处不可微，需用 $\delta$ 或近端算子。步长过大导致发散，各向同性平方根在极小梯度处条件数差，固定迭代预算可能未收敛却产生看似合理的结果。

## 8. 历史来源与关系

候选清单将全变差图像复原列为 1992 年核心工作，具体题名、作者、正式出版信息和 DOI 待核验。TV 最初用于去噪和保边恢复，随后扩展到去模糊、修补、光流和分割。它与 Tikhonov 复原的区别是正则项非二次、保留跳变；与小波收缩相比，TV 直接在像素梯度域建模，通常更易产生阶梯效应。

## 9. 工程选型

去噪、去模糊和修补可以共享同一套 TV 求解器，但应分别定义 $\mathbf A$ 和掩码。实时应用可使用固定迭代数的加速原始-对偶或 GPU 卷积；高质量应用应检查原始/对偶残差。若目标包含大量细纹理或自然纹理，应改用混合先验或非局部方法，而不是无限增大迭代次数。

## 10. 失效场景与诊断

- 天空和皮肤出现阶梯：$\lambda$ 太大或分段常数先验过强；降低 $\lambda$ 或改用高阶 TV。
- 细纹消失：TV 把低对比高频当作噪声；检查梯度分布并比较混合先验。
- 振铃或块状：$\mathbf A$ 的边界或核相位错误；用脉冲和边界测试定位。
- 能量不下降/对偶变量爆裂：步长或外推系数违反条件；重新按算子范数标定。
- 修补边界接缝：图像边界与缺失边界混淆；分别定义数据掩码和边界条件。

## 11. 与其他算法的关系

[08-03 约束最小二乘复原](08-03-constrained-least-squares-restoration.md) 是二次正则版本，[08-07 小波收缩去噪](08-07-wavelet-shrinkage-denoising.md) 则通过变换域稀疏性处理同类噪声。盲反卷积中的图像子问题也常使用 TV；若纹理重复性强，应和非局部或块先验结合。
