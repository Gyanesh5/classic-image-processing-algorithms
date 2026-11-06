---
id: "11-18"
title: Guided Filter 抠图
chapter: "11"
family:
  - Alpha 传播
  - 引导滤波
  - 局部线性模型
status: 复核
first_published: 2010
source: Guided Image Filtering 的 alpha 传播应用；题录状态见第 12 节
implementations:
  - OpenCV ximgproc guidedFilter
  - 自定义箱式均值 Guided Filter
formulation: 离散 / 局部线性回归
---

# Guided Filter 抠图

> Guided Filter 抠图把已知或初步估计的 alpha 作为输入，把 RGB 图像作为引导图，在每个局部窗口拟合 alpha 关于颜色的线性模型，再平均局部系数。它适合快速传播和细化 alpha，但不是仅凭 RGB 就能可靠解决任意抠图的万能方法。

## 1. 问题与假设
输入图像满足 alpha 合成方程：

$$ \mathbf I_i = \alpha_i\mathbf F_i +(1-\alpha_i)\mathbf B_i, \qquad \alpha_i\in[0,1], $$

其中 $\mathbf I_i$ 是观测颜色，$\mathbf F_i,\mathbf B_i$ 是未知前景和背景颜色。Guided Filter 通常还需要一个初始 alpha 场 $p_i$，它可来自 trimap 已知区域、用户笔画、采样算法或其他 matte 估计。

本卡假设：

- 引导图 $\mathbf I_i$ 与待传播的 alpha 网格严格对齐。
- 局部窗口内，alpha 与颜色近似满足线性关系；窗口跨越多种颜色线时该假设会失效。
- 输入 $p$ 在可靠前景和背景区域已给出正确值，未知区域不能全凭局部颜色自然确定。
- 颜色空间与 normals/scale 固定；若图像是编码值，应说明是否转线性光。
- 窗口边界采用镜像、复制或裁剪加归一化，分析时窗口越界处理必须与实现一致。

## 2. 数学定义
设窗口 $\omega_k$ 半径为 $r$，像素数为 $|\omega_k|$。在窗口内近似：

$$ q_i \approx \mathbf a_k^\mathsf T\mathbf I_i+b_k, \qquad i\in\omega_k, $$

其中 $\mathbf a_k\in\mathbb R^C$，$b_k\in\mathbb R$。通过带 Tikhonov 正则的局部回归求系数：

$$ E(\mathbf a_k,b_k) = \sum_{i\in\omega_k} \left( \mathbf a_k^\mathsf T\mathbf I_i+b_k-p_i \right)^2 +\varepsilon\|\mathbf a_k\|_2^2. $$

令窗口均值为 $\boldsymbol\mu_k$、颜色协方差为 $\Sigma_k$、alpha 均值为 $\bar p_k$，则：

$$ \mathbf a_k = \left(\Sigma_k+\varepsilon U\right)^{-1} \left( \frac{1}{|\omega_k|} \sum_{i\in\omega_k}\mathbf I_ip_i -\boldsymbol\mu_k\bar p_k \right), \qquad b_k=\bar p_k-\mathbf a_k^\mathsf T\boldsymbol\mu_k. $$

最后对覆盖每个像素的局部系数求平均：

$$ q_i = \bar{\mathbf a}_i^\mathsf T\mathbf I_i+\bar b_i. $$

在 trimap 已知区域可把 $q_i$ 拉回 $p_i$，或在传播后重新投影到 $[0,1]$。边界外的均值窗口必须按统一规则扩展或重新归一化。

## 3. 核心推导
对 $E$ 关于 $b_k$ 求偏导：

$$ \frac{\partial E}{\partial b_k} = 2\sum_{i\in\omega_k} (\mathbf a_k^\mathsf T\mathbf I_i+b_k-p_i) =0, $$

得到 $b_k=\bar p_k-\mathbf a_k^\mathsf T\boldsymbol\mu_k$。把它代回并对 $\mathbf a_k$ 求导，可得上述正规方程。$\varepsilon>0$ 使协方差矩阵在退化颜色窗口中仍可求逆，也限制局部斜率。

若窗口内颜色几乎相同，$\Sigma_k$ 接近零，alpha 只能由均值给出，无法区分同色但不同透明度的前景。若窗口跨过前景和背景两条颜色线，单一直线模型无法同时解释，系数平均后会产生渗色或半透明光晕。

## 4. 解的性质
- 每个局部回归是凸二次问题；$\varepsilon>0$ 时系数唯一。
- 全局输出是输入 alpha 的线性算子，边缘由引导图颜色差调制。
- 输入 $p$ 是常数时，输出近似保持该常数，除非窗口边界和重投影改变它。
- 对平滑 alpha 和充分一致的局部颜色线，传播较稳定；强纹理、细发丝和同色前景背景会破坏局部线性假设。
- 只对未知区域优化而固定 trimap 时，结果依赖 trimap 宽度、初始 alpha 和重投影方式。
- 输出必须裁剪到 $[0,1]$；未约束的线性回归可能产生负 alpha 或大于 1 的值。

## 5. 离散算法
```text
Algorithm 1: Guided filter alpha propagation
1. 读取引导 RGB、初始 alpha p、trimap、半径 r 和正则 epsilon。
2. 用积分图或可分离箱式滤波计算 I 的局部均值、协方差和 I*p 均值。
3. 对每个窗口求 a_k 和 b_k。
4. 对 a_k、b_k 做局部均值，得到每个像素的 abar_i、bbar_i。
5. 计算 q_i = abar_i^T I_i + bbar_i。
6. 恢复 trimap 已知值，裁剪到 [0,1]，再按声明规则量化。
```

彩色引导通常把像素展成 $C$ 维向量，并按全部通道构造协方差，而不是逐通道独立滤波。

## 6. 参数与尺度
半径 $r$ 控制局部模型的空间支持，$\varepsilon$ 控制斜率惩罚和边缘感知强度。$\varepsilon$ 的量纲与颜色差的平方相同，在 $[0,1]$ 与 $[0,255]$ 数据范围内不可共用同一数值。多尺度使用时，$r$ 应随尺度换算，$\varepsilon$ 和初始 alpha 的可靠性也要重新评估。

trimap 的腐蚀宽度决定未知带和可提供的可靠样本。腐蚀过窄会采样不足，过宽则增加计算区域并让初始 alpha 主导结果。

## 7. 复杂度与数值问题
设像素数为 $N$，颜色通道数为 $C$，窗口半径为 $r$。直接逐窗口求和为 $O(Nr^2)$；使用积分图或箱式滤波可在每通道接近 $O(N)$，但小矩阵求逆通常按局部像素计算，常数随 $C$ 增加。内存主要是若干均值、协方差和系数场，约为 $O(NC^2)$。

协方差矩阵可能病态，$\varepsilon$ 过小时颜色量化会放大噪声。应检查协方差行列式、权重范围、alpha 裁剪比例、trimap 边界渗色和不同颜色范围下的参数稳定性。

## 8. 历史来源与关系
候选清单把 Guided Filter 抠图列为 2010 年方法。本卡依托 He、Sun 与 Tang 的 Guided Image Filtering 局部线性回归框架；具体会议版、期刊版和 alpha 传播实现的题录待核验，本卡不填写未核验 DOI。

它与 [Guided Filter](./03-13-guided-filter.md) 使用同一系数均值结构，但本卡把输出解释为 alpha，并增加 trimap/重投影约束。与 Closed-form Matting 相比，它采用局部窗口而不是全局颜色线矩阵；与采样抠图相比，它更强依赖初始 alpha 和引导颜色。

## 9. 工程选型
| 需求 | 设置 | 风险 |
|---|---|---|
| 快速 alpha 细化 | 中等 $r$、较大 $\varepsilon$ | 细节可能被平滑 |
| 保留细发丝 | 小 $r$、较小 $\varepsilon$ | 噪声和渗色增加 |
| 已知 trimap 传播 | 固定已知区域并重投影 | 依赖 trimap 质量 |
| 同色前景背景 | 改用采样/颜色线模型 | 单一线段不可辨识 |
| 多通道一致边缘 | 联合协方差 | 计算与条件数增加 |

## 10. 失效场景与诊断
| 现象 | 可能原因 | 最小诊断 |
|---|---|---|
| alpha 出现负值或大于 1 | 线性模型未约束 | 统计裁剪前后范围 |
| 前景颜色渗入背景 | 窗口跨两条颜色线 | 缩小窗口并可视化系数 |
| 细节被抹平 | $r$ 过大或 $\varepsilon$ 过大 | 用小窗口和低正则对照 |
| 同色区域 alpha 不确定 | 颜色协方差退化 | 检查协方差条件数 |
| trimap 边界出现硬边 | 重新投影过强 | 软化已知区域或扩大未知带 |

## 11. 与其他算法的关系
- [Guided Filter](./03-13-guided-filter.md) 是本卡的通用滤波母卡。
- [Global Sampling Matting](11-20-global-sampling-matting.md) 用前景/背景样本对估计 alpha，可补充局部线性模型的不足。
- [Poisson Image Editing](11-13-poisson-image-editing.md) 在梯度域处理合成，不直接估计 alpha。
- 任务背景见[第 11 章](../README.md)。
