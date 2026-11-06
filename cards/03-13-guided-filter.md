---
id: 03-13
title: 引导滤波（Guided Filter）
chapter: "03"
family:
  - 局部线性滤波
  - 保边平滑
  - 引导滤波
status: 复核
first_published: 2010
source: He、Sun 与 Tang 的 Guided Image Filtering；ECCV 2010 与 TPAMI 2013，题录状态见第 12 节
implementations:
  - OpenCV ximgproc.guidedFilter
  - MATLAB imguidedfilter
formulation: 离散 / 局部线性回归
---

# 引导滤波（Guided Filter）

> 引导滤波在每个局部窗口内假设输出可由引导图的仿射函数表示，先求局部线性系数，再对重叠窗口的系数取平均。它不是在像素之间直接乘空间—值域权重，而是把保边性写进局部线性模型和二次正则项。

## 1. 问题与假设

给定引导图 $\mathbf I$ 和待滤波输入 $\mathbf P$，在每个像素 $k$ 附近的窗口 $\omega_k$ 内估计局部模型：

$$
Q_i=a_k I_i+b_k,
\qquad i\in\omega_k,
$$

使 $Q_i$ 同时接近输入 $P_i$，并抑制过大的斜率 $a_k$。最终输出是在所有覆盖同一像素的窗口中得到的模型预测的加权平均。

本卡采用以下假设：

- 引导图与输入图在同一离散网格 $\Omega$ 上，尺寸为 $H\times W$。若两者分辨率不同，应通过明确的采样或坐标映射转换到同一网格，不能直接套用局部逐像素公式。
- 先讨论单通道灰度引导和单通道输入。彩色引导的向量版本在第 2 节末给出；彩色输入通常逐通道使用共享引导系数，或把输入也写成向量。
- 窗口 $\omega_k$ 是以 $k$ 为中心、半径 $r$ 的方形窗口，$r$ 为非负整数。典型大小为 $n=(2r+1)^2$。
- $\varepsilon\geq0$ 是斜率正则强度，数值单位与引导图值的平方相同。它不是空间半径，也不控制窗口大小。
- 有限图像边界采用复制、镜像或截断窗口中的一种。若采用截断窗口，必须在每个边界位置按实际样本数 $n_k=|\omega_k\cap\Omega|$ 重新计算均值、方差和归一化。
- 引导图和输入图若来自编码颜色空间，需保持同一空间约定。物理光强上的仿射关系与 sRGB 编码值上的仿射关系不同。

引导滤波是前向算子，不是从退化观测反解原图的通用逆问题。输入 $P$ 可以是含噪图、联合引导中的低分辨率图、alpha 图或深度图，但输出范围和通道含义必须由具体任务定义。

## 2. 数学定义

### 2.1 单通道引导

对每个窗口中心 $k$，定义局部能量：

$$
E_k(a_k,b_k)
=
\frac1n\sum_{i\in\omega_k}
(a_k I_i+b_k-P_i)^2
+\varepsilon a_k^2,
\qquad
\varepsilon\geq0.
$$

其中 $I_i$ 是引导图值，$P_i$ 是输入值，$b_k$ 与输入同单位。若 $I$ 与 $P$ 同单位，则 $a_k$ 无量纲；若输入是深度、alpha 等不同量纲，$a_k$ 具有“输出单位/引导单位”，$\varepsilon$ 必须按相应单位解释。若 $n=|\omega_k|$，窗口统计量为：

$$
\mu_k
=
\frac1n\sum_{i\in\omega_k}I_i,
\qquad
\bar P_k
=
\frac1n\sum_{i\in\omega_k}P_i,
$$

$$
\sigma_k^2
=
\frac1n\sum_{i\in\omega_k}(I_i-\mu_k)^2,
\qquad
\operatorname{Cov}_k(I,P)
=
\frac1n\sum_{i\in\omega_k}I_iP_i-\mu_k\bar P_k.
$$

最小化 $E_k$ 得到：

$$
a_k
=
\frac{\operatorname{Cov}_k(I,P)}
{\sigma_k^2+\varepsilon},
\qquad
b_k
=
\bar P_k-a_k\mu_k.
$$

若边界窗口被截断，以上所有 $n$ 替换为 $n_k=|\omega_k\cap\Omega|$；若采用扩展图，则 $\omega_k$ 始终包含 $n$ 个样本，但边界像素会被重复或镜像计权。

为处理重叠窗口，定义对系数做均值滤波：

$$
\bar a_i
=
\frac1{|\{k:i\in\omega_k\}|}
\sum_{k:i\in\omega_k}a_k,
\qquad
\bar b_i
=
\frac1{|\{k:i\in\omega_k\}|}
\sum_{k:i\in\omega_k}b_k.
$$

最终输出为：

$$
Q_i
=
\bar a_i I_i+\bar b_i.
$$

方窗、固定尺寸和复制边界下，分母为常数 $n$，可用两个箱式均值滤波实现。若边界采用截断窗口且不同位置样本数不同，则每个系数的平均也必须按实际覆盖数归一化。

### 2.2 彩色引导

若引导图是 $d$ 维向量 $\mathbf I_i\in\mathbb R^d$，把斜率写成向量 $\mathbf a_k\in\mathbb R^d$，标量输入写成：

$$
Q_i=\mathbf a_k^\mathsf T\mathbf I_i+b_k.
$$

局部能量为：

$$
E_k(\mathbf a_k,b_k)
=
\frac1n\sum_{i\in\omega_k}
(\mathbf a_k^\mathsf T\mathbf I_i+b_k-P_i)^2
+\varepsilon\|\mathbf a_k\|_2^2,
$$

其解为：

$$
\mathbf a_k
=
\left(
\Sigma_k+\varepsilon I_d
\right)^{-1}
\left(
\frac1n\sum_{i\in\omega_k}\mathbf I_iP_i
-\boldsymbol\mu_k\bar P_k
\right),
$$

$$
b_k=\bar P_k-\mathbf a_k^\mathsf T\boldsymbol\mu_k,
$$

其中 $\Sigma_k$ 是 $\mathbf I$ 在窗口内的协方差矩阵，$I_d$ 是 $d\times d$ 单位矩阵。若输入也是多通道，可对每个输出通道分别求标量 $b_k$ 和向量 $\mathbf a_k$，或定义输出向量 $\mathbf Q_i=A_k\mathbf I_i+\mathbf b_k$；两者参数维度和正则解释不同。

## 3. 核心推导

固定窗口 $k$，对单通道能量分别对 $a_k,b_k$ 求偏导：

$$
\frac{\partial E_k}{\partial b_k}
=
\frac2n\sum_{i\in\omega_k}(a_kI_i+b_k-P_i),
$$

$$
\frac{\partial E_k}{\partial a_k}
=
\frac2n\sum_{i\in\omega_k}I_i(a_kI_i+b_k-P_i)
+2\varepsilon a_k.
$$

令第一个方程为零，得到：

$$
b_k=\bar P_k-a_k\mu_k.
$$

代入第二个方程：

$$
\frac1n\sum_i I_i\left(
a_kI_i+\bar P_k-a_k\mu_k-P_i
\right)
+\varepsilon a_k=0.
$$

利用 $\sum_i I_i=n\mu_k$ 和 $\sum_i(I_i-\mu_k)^2=n\sigma_k^2$，得到：

$$
a_k\sigma_k^2-\operatorname{Cov}_k(I,P)+\varepsilon a_k=0.
$$

整理后即为：

$$
a_k
=
\frac{\operatorname{Cov}_k(I,P)}
{\sigma_k^2+\varepsilon}.
$$

从模型看，输出在窗口内满足：

$$
\nabla Q_i=a_k\nabla I_i.
$$

因此引导图有明显梯度而输入需要跟随该结构时，$a_k$ 应接近 $1$；在平坦区域，$\sigma_k^2$ 很小，正则项使 $a_k$ 接近 $0$，输出退化为局部均值。若 $\varepsilon\to0$，模型尽量拟合输入；若 $\varepsilon$ 很大，斜率被压向零，保边性减弱。

对自引导平滑 $I=P$，有：

$$
a_k
=
\frac{\sigma_k^2}{\sigma_k^2+\varepsilon}.
$$

平坦区域 $a_k\approx0$，强边缘区域 $a_k\approx1$。这正是 Guided Filter 在不显式计算像素对权重的情况下实现保边的核心。

注意：每个窗口独立求局部最小二乘，再把重叠窗口的 $(a_k,b_k)$ 平均，并不等价于先对整幅图像做一个全局线性模型。输出的局部线性结构来自窗口系数，而系数平均会引入窗口间的平滑耦合。

## 4. 解的性质

- 对固定引导图 $\mathbf I$，局部能量是关于 $(a_k,b_k)$ 的凸二次函数；当 $\varepsilon>0$ 时，单窗口解唯一。$\varepsilon=0$ 且窗口内引导图方差为零时，斜率不可辨识，需额外约定。
- 对固定引导图，系数是输入 $P$ 的线性函数，最终输出对 $P$ 也是线性的；但系数随空间位置变化，因此一般不能化成一个全局平移不变卷积。
- 当 $a_k=0$ 时，输出是局部输入的均值；当 $a_k=1,b_k=0$ 时，输出等于引导图。实际输出在两者之间连续变化。
- 引导图梯度方向和幅度会影响输出模型，但不会像双边滤波那样直接对每个邻域像素构造高维权值。
- 常值窗口内 $\sigma_k^2=0$，$a_k=0$，$b_k=\bar P_k$，所以输出等于局部均值；常值整体图像保持常值。
- 对共同正仿射变化的引导图，若同步调整 $\varepsilon$ 和输入尺度，局部系数可按相同规律变换；若不调整正则，模型本身会改变。
- 彩色引导的 $d\times d$ 协方差系统可能近奇异。$\varepsilon I_d$ 提供条件数保护，但 $\varepsilon$ 过小会在某些颜色方向放大数值误差。
- 由于最终输出使用原引导图 $I_i$，当输入与引导图结构不一致时，局部线性模型可能把引导图的边缘强加到输出中；这是联合引导语义的一部分，不是自动对齐保证。

## 5. 离散算法

```text
Algorithm 1: 单通道 Guided Filter
1. 读取引导图 I、输入图 P、半径 r、正则 epsilon 和边界规则。
2. 用箱式均值滤波计算 mean_I、mean_P、mean_II、mean_IP。
3. 计算 var_I = mean_II - mean_I.^2。
4. 计算 cov_IP = mean_IP - mean_I.*mean_P。
5. 计算 a = cov_IP ./ (var_I + epsilon)，b = mean_P - a.*mean_I。
6. 对 a 和 b 分别做同半径箱式均值，得到 mean_a、mean_b。
7. 输出 Q = mean_a.*I + mean_b。
8. 对边界、方差负值、零方差和量化规则做记录和测试。
```

彩色引导版本把 Step 2 到 Step 5 替换为局部协方差矩阵和线性系统求解，再对向量 $\mathbf a_k$ 与标量或向量 $b_k$ 分别取均值。

## 6. 参数与尺度

- 半径 $r$ 是空间尺度，单位为像素。它决定窗口大小；增大 $r$ 会让局部统计更稳定，但也会跨越更多结构。
- $\varepsilon$ 是正则项，单位与引导值平方相同。对归一化到 $[0,1]$ 的灰度图，$\varepsilon$ 常以小数平方给出；对 8 位码值，相同物理强度差异需要用 $(255)^2$ 倍量级重标。
- 若图像分辨率放大 $s$ 倍而要保持相同结构尺度，$r$ 通常应同比调整；$\varepsilon$ 是否缩放取决于输入数值是否也按同一比例变化。不能只缩放半径后就声称参数完全相同。
- $\varepsilon$ 过大时，平坦区域和弱边缘都趋近局部平均，结果接近箱式或 Gaussian 平滑；$\varepsilon$ 过小时，强边缘更锐利，但噪声和细小结构也可能被保留。
- 边界重复复制可以避免零延拓造成的方窗均值下降，但会把边缘值重复计权；截断窗口则需要逐点改变 $n_k$。

## 7. 复杂度与数值问题

设图像有 $N=HW$ 个像素，通道数为 $C$，窗口半径为 $r$。

- 使用积分图或可分离箱式滤波时，每个标量引导通道的均值、方差、协方差和最终系数平均均为 $O(N)$，与窗口半径无直接线性关系。
- 彩色引导的每个窗口需要求解 $d\times d$ 线性系统；对固定 $d$（如 RGB 的 $d=3$），总时间仍为 $O(N)$，但常数和内存明显增加。
- 空间复杂度通常为 $O(NC)$ 或 $O(Nd)$ 的多个中间缓冲；若使用前缀和，还需额外的积分图存储。

数值问题包括：

- 用 `mean(I.^2)-mean(I).^2` 计算方差时，大偏置、小方差图像会出现相消甚至负方差，应使用稳定的中心矩或双精度累加。
- $\varepsilon$ 太小或彩色协方差矩阵退化时，斜率放大噪声。
- 边界使用零延拓会让窗口均值偏离常值，产生暗边。
- 不同库对颜色引导、输入通道和输出范围的定义不同，不能只比较函数名。
- 半径过大时，虽然计算复杂度可保持线性，但局部模型覆盖的结构范围变大，视觉结果仍可能过度平滑。

## 8. 历史来源与关系

Guided Image Filtering 由 He、Sun 与 Tang 在 2010 年提出，2013 年扩展为期刊版本。它把局部线性模型、岭回归和箱式均值滤波结合起来，给出了可在近线性时间内计算的重叠窗口解。

与双边滤波相比，Guided Filter 不对每个像素独立构造空间—值域核，而是先求局部仿射系数再平均。它在平坦区域趋向局部均值，在边缘区域保持引导梯度，因此在计算复杂度和梯度反转伪影方面具有不同权衡。与 Mean Shift 相比，它不进行密度模式迭代；与 WLS、L0、RTV 相比，它是局部窗口解，不是全局能量优化。

## 9. 工程选型

| 约束 | 数学选择 | 主要代价 |
|---|---|---|
| 需要近线性时间、可重复结果 | 箱式 Guided Filter | 依赖方窗和边界均值 |
| 边缘锐利度优先 | 较小 $\varepsilon$、适中 $r$ | 噪声和弱纹理保留较多 |
| 强平滑优先 | 较大 $\varepsilon$ 或 $r$ | 细节丢失、跨弱边缘混合 |
| 彩色引导 | 向量协方差与线性系统 | 数值稳定性和参数标定 |
| 外部引导图的联合滤波 | Joint Guided Filter | 引导与输入错位会传递错误结构 |
| 只需要快速平滑 | 箱式或 Gaussian | 无数据依赖保边 |

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 平坦区域仍有噪声 | $\varepsilon$ 太小或窗口太小 | 输入常值加噪声，扫描 $\varepsilon$ 和 $r$ |
| 强边缘被抹平 | $\varepsilon$ 或 $r$ 太大 | 用阶跃图观察斜率 $a_k$ 和输出剖面 |
| 边界暗带 | 零延拓、边界均值或系数归一化错误 | 输入常值图，比较中心和边界 |
| 输出出现色偏 | 彩色协方差、通道输入或颜色空间不一致 | 用单色块和交叉色块测试 |
| 方差出现负值 | 均值平方相减的数值相消 | 比较双精度中心矩和快速公式 |
| 引导图的边缘被错误复制 | 引导与输入结构不一致或坐标未对齐 | 把输入设为常数，检查输出结构来自哪里 |

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 对照 | 双边滤波 | 高维权重平均与局部线性模型 |
| 同族 | Joint Guided Filter | 用外部引导图代替自引导 |
| 后续加速 | Fast Guided Filter | 在低分辨率上估计系数后上采样 |
| 延伸 | Gradient-Domain Guided Filter | 用梯度统计改变斜率正则 |
| 全局优化对照 | WLS、L0、RTV | 局部回归与显式全局能量 |
| 前序结构 | 箱式均值、局部方差与协方差 | 所有系数由局部统计计算 |
