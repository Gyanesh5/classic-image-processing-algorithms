---
id: "08-02"
title: Wiener 反卷积
chapter: "08"
family:
  - 频域反卷积
  - 最小均方误差
  - 线性复原
status: 复核
formulation: 平稳随机过程下的线性最小均方误差
first_published: 1949（候选年份，正式题录待核验）
source: Wiener 最小均方误差滤波；图像反卷积版本待核验
implementations:
  - 频域 Wiener 增益
  - 空间域相关核与预条件迭代
---

# Wiener 反卷积

> Wiener 反卷积在频域为每个频率分配一个由模糊传递函数、信号功率谱和噪声功率谱共同决定的最优线性增益。它在噪声小的高信噪比频点接近逆滤波，在低信噪比频点主动收缩。

相关页面：[第 08 章](../README.md)、[08-01 逆滤波](08-01-inverse-filtering.md)、[08-03 约束最小二乘复原](08-03-constrained-least-squares-restoration.md)。

## 1. 问题与假设

采用线性空间不变模型

$$
\mathbf y=\mathbf H\mathbf x+\mathbf n,
$$

其中 $\mathbf x,\mathbf y,\mathbf n$ 是零均值宽平稳随机场，$\mathbf H$ 表示已知模糊卷积，信号与噪声互不相关。连续域可写 $y=h*x+n$。Wiener 估计限制为线性滤波 $\widehat x=g*y$，并要求相关函数或功率谱已知或可估计；它不直接保证非负性，也不自动处理空间变化的模糊核。

## 2. 数学定义

在频域令 $Y(\boldsymbol\omega)=H(\boldsymbol\omega)X(\boldsymbol\omega)+N(\boldsymbol\omega)$。选择增益 $G$ 使均方误差

$$
\mathcal E(G)=\mathbb E\|G(\boldsymbol\omega)Y(\boldsymbol\omega)-X(\boldsymbol\omega)\|^2
$$

最小。非因果无限冲激响应解为

$$
G(\boldsymbol\omega)=
\frac{H^*(\boldsymbol\omega)S_x(\boldsymbol\omega)}
{|H(\boldsymbol\omega)|^2S_x(\boldsymbol\omega)+S_n(\boldsymbol\omega)}
=
\frac{H^*(\boldsymbol\omega)}
{|H(\boldsymbol\omega)|^2+S_n(\boldsymbol\omega)/S_x(\boldsymbol\omega)},
$$

其中 $S_x=\mathbb E|X|^2$，$S_n=\mathbb E|N|^2$，上标 $*$ 是复共轭。估计为 $\widehat X=GY$、$\widehat x=\mathcal F^{-1}(\widehat X)$。

## 3. 核心推导

把 $Y=HX+N$ 代入平方误差：

$$
\mathbb E|GY-X|^2
=\mathbb E|(GH-1)X+GN|^2.
$$

利用 $X$ 与 $N$ 不相关，得到

$$
\mathcal E(G)=|GH-1|^2S_x+|G|^2S_n.
$$

对复增益的 Wirtinger 导数或实虚部变分求驻点，可得

$$
(GH-1)H^*S_x+GS_n=0,
$$

整理即上节 Wiener 增益。若先验谱取常数比 $S_n/S_x=K$，则退化为 $H^*/(|H|^2+K)$。在 $S_n=0$ 且 $H\ne0$ 的频点，增益与逆滤波一致。

## 4. 解的性质

在给定二阶统计量和线性估计类中，Wiener 增益最小化均方误差；它是无约束线性滤波的最优解。由于频点独立，闭式解容易计算，但估计会平滑高频细节。若 $S_x$ 或 $S_n$ 估计错误，所谓最优性不再成立。低信噪比频点被压至接近零，可抑制噪声放大；高信噪比频点保留结构。空间域对应的最优核可能非因果和无限长，实际实现必须截断或近似。

## 5. 离散算法

```text
1. 估计或设定信号谱 Sx、噪声谱 Sn；计算 H 的 FFT。
2. 选择边界：周期卷积直接 FFT；有限支撑卷积先零填充。
3. 对每个频点计算 G=conj(H)*Sx/(abs(H)^2*Sx+Sn)。
4. 对 Y 与 G 逐点相乘，做逆 FFT，取实部。
5. 可选地裁剪到合法范围，但记录裁剪造成的数据项误差。
6. 用留出区域或残差频谱检查噪声是否仍被放大。
7. 报告 Sx、Sn、边界、核尺寸和数值下限。
```

若 $H$ 为空间变化核，应分块近似或在空间域构造线性算子。$\mathcal F$ 采用离散 Fourier 变换，二维补长分别至少为 $H+N_h-1$、$W+N_w-1$，其中核尺寸为 $N_h\times N_w$。

## 6. 参数与尺度

比值 $S_n/S_x$ 是无量纲频点权重，常用噪声方差与信号方差或局部谱估计得到。它随尺度和曝光变化，不能把单一常数视为所有图像的物理参数。模糊核应保持单位能量；若核归一化改变，$H$ 和正则项也需同步换算。图像缩放后，噪声谱和模糊核均需重新估计。

## 7. 复杂度与数值问题

若 $S_x,S_n$ 也由 FFT 估计，主要成本为若干二维 FFT，时间 $O(HW\log(HW))$，空间 $O(HW)$。分母可能接近零，应加入 $\delta>0$ 或使用稳定除法。$\delta$ 过小会放大噪声，过大则过度模糊。核相位错误、周期边界和频谱泄漏会导致振铃；若噪声非平稳，全局谱模型会低估局部噪声。

## 8. 历史来源与关系

候选清单给出 1949 年 Wiener 最小均方误差工作，并把它列为图像去模糊基线；原始图像反卷积文献和正式题录待核验。其核心统计思想继而被用于空间变化 Wiener、约束最小二乘和迭代正则化。与逆滤波相比，Wiener 显式引入噪声功率谱；与 Tikhonov 正则化相比，两者在常数谱假设下可得到相近的稳定化增益。

## 9. 工程选型

当模糊核已知、噪声近似平稳且目标是快速稳定基线时，频域 Wiener 很合适。可先用平坦目标图估计噪声，再从相似图像估计信号谱；对边缘区域可提高局部噪声权重。若存在饱和、非负约束或运动模糊核空间变化，应使用带约束的迭代复原，而不是只调一个全局 Wiener 常数。

## 10. 失效场景与诊断

- 结果过糊：噪声/信号比过大或分母正则过强；检查 $S_n/S_x$ 和残差。
- 高频颗粒明显：谱估计过小导致分母接近零；增大数值下限。
- 条带或振铃：核相位、FFT 尺寸或边界错误；用脉冲和正弦图验证。
- 局部清晰区域被牺牲：噪声非平稳而使用全局谱；尝试分块或空间变化权重。
- 颜色漂移：逐通道误差权重不一致或在非线性颜色空间卷积；统一在线性光中处理。

## 11. 与其他算法的关系

[08-01 逆滤波](08-01-inverse-filtering.md) 是 $S_n/S_x\to0$ 的特例；[08-03 约束最小二乘复原](08-03-constrained-least-squares-restoration.md) 用确定性正则项替代统计谱。运动模糊核估计可链接到盲反卷积卡；去噪阶段则应分别评估 [08-07 小波收缩去噪](08-07-wavelet-shrinkage-denoising.md) 等先验方法。
