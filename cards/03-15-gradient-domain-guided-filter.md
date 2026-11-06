---
id: 03-15
title: 梯度域引导滤波（Gradient-Domain Guided Filter）
chapter: "03"
family:
  - 引导滤波
  - 梯度加权正则
  - 保边平滑
status: 复核
first_published: 2015
source: Kou、Chen、Wen 与 Li 的 Gradient Domain Guided Image Filtering；题录状态见第 12 节
implementations:
  - Kou 等等价公开 MATLAB 参考实现
  - 自定义梯度权重 Guided Filter
formulation: 离散 / 局部线性回归 / 梯度加权
---

# 梯度域引导滤波（Gradient-Domain Guided Filter）

> 这里的 “gradient domain” 指局部斜率的正则由引导图梯度统计决定，并不表示把输出梯度积分成 Poisson 方程。它仍是 Guided Filter 的局部仿射模型，但把普通 Guided Filter 的“斜率向零收缩”改成“斜率向由多尺度梯度活动量决定的先验收缩”。

## 1. 问题与假设

给定单通道引导图 $I$ 和输入图 $P$，在窗口 $\omega_k$ 内继续使用局部线性模型：

$$
Q_i=a_kI_i+b_k,
\qquad i\in\omega_k.
$$

普通 Guided Filter 以固定强度 $\varepsilon$ 惩罚 $a_k^2$。当输入存在弱梯度、纹理或对比度变化时，这种均匀惩罚不能区分强边缘与局部变化。Gradient-Domain Guided Filter 用多尺度局部方差构造梯度活动量，再让斜率 $a_k$ 向由该活动量决定的先验值收缩。

本卡采用以下假设：

- 引导图是单通道灰度值，或彩色图按明确策略拆成独立通道处理。多通道共享结构张量不是本卡默认公式。
- 引导值范围归一化为 $[0,L]$，例如 8 位灰度可取 $L=255$，归一化浮点图可取 $L=1$。所有阈值参数必须与这个动态范围一致。
- 窗口 $\omega_k$ 为半径 $r$ 的方形窗口，$r\geq1$。小尺度窗口半径固定为 $1$，即 $3\times3$。
- 边界采用复制、镜像或带实际样本数的截断均值。不同边界会改变局部方差和图 1 中的梯度权重。
- 输入 $P$ 与引导 $I$ 在同一网格上；若不同分辨率，应先说明坐标映射。
- 局部统计公式采用有偏样本分母 $1/n$，与标准 Guided Filter 的归一化二次能量保持一致。

输入和引导图不一定相同。若 $P=I$，该算法表现为梯度加权的自引导平滑；若 $P$ 是另一类图，梯度统计仍来自 $I$。

## 2. 数学定义

对每个像素 $k$，令 $\omega_k^{(1)}$ 为半径 $1$ 的小窗口，$\omega_k^{(r)}$ 为半径 $r$ 的工作窗口。定义两个局部方差：

$$
\sigma_{1,k}^2
=
\frac1{|\omega_k^{(1)}|}
\sum_{i\in\omega_k^{(1)}}
(I_i-\mu_{1,k})^2,
$$

$$
\sigma_{r,k}^2
=
\frac1{|\omega_k^{(r)}|}
\sum_{i\in\omega_k^{(r)}}
(I_i-\mu_{r,k})^2.
$$

再定义多尺度梯度活动量：

$$
\chi_k
=
\sqrt{\sigma_{1,k}^2\,\sigma_{r,k}^2}
=
\sigma_{1,k}\sigma_{r,k}.
$$

$\chi_k$ 同时要求小尺度窗口和大尺度窗口都出现明显变化。孤立的单像素噪声可能在小窗口产生大方差，但难以在大窗口保持稳定；跨越大范围的平滑变化则相反。这里必须强调：$\chi_k$ 只是多尺度梯度活动量，不检查相邻梯度的方向是否一致，因而不是结构张量意义下的方向相干性，也不能单独区分强边缘与高对比方向纹理。

令动态范围常数为：

$$
\delta
=
(0.001L)^2,
\qquad
\bar\chi=\frac1{|\Omega|}\sum_{j\in\Omega}\chi_j,
\qquad
\Gamma_k
=
\frac{\chi_k+\delta}{\bar\chi+\delta}.
$$

$\Gamma_k>0$ 且具有全图平均尺度归一化作用。$\delta$ 避免平坦区除零。

定义梯度先验：

$$
\gamma_k
=
1-
\frac1{1+\exp\left(
\eta(\chi_k-\overline\chi)
\right)},
$$

其中：

$$
\overline\chi
=
\frac1{|\Omega|}\sum_j\chi_j,
\qquad
\eta
=
\frac4{\max(\overline\chi-\min_j\chi_j,\delta)}.
$$

$\gamma_k\in(0,1)$。当局部多尺度梯度活动量高于全图平均时，$\gamma_k$ 向 $1$ 靠近；低于平均时，$\gamma_k$ 向 $0$ 靠近。若图像所有 $\chi_k$ 相同，定义 $\eta=0$，从而 $\gamma_k=1/2$；实际实现也可采用其他确定性退化规则，但必须与公式一致。

对窗口 $\omega_k^{(r)}$，定义梯度加权局部能量：

$$
E_k(a_k,b_k)
=
\frac1{|\omega_k^{(r)}|}
\sum_{i\in\omega_k^{(r)}}
(a_kI_i+b_k-P_i)^2
+\frac{\lambda}{\Gamma_k}
(a_k-\gamma_k)^2.
$$

其中 $\lambda>0$ 是整体正则强度。若输入与引导同单位，$(a_k-\gamma_k)^2$ 无量纲，$\lambda/\Gamma_k$ 与 $\lambda$ 具有引导图值平方的单位。若输入是深度或 alpha 等不同量纲，斜率及正则项单位必须按 $P$ 与 $I$ 的单位重新解释。

记窗口均值、输入均值和协方差：

$$
\mu_k
=
\overline I_{r,k},
\qquad
\overline P_k
=
\overline P_{r,k},
\qquad
\operatorname{Cov}_k(I,P)
=
\frac1{|\omega_k^{(r)}|}
\sum_{i\in\omega_k^{(r)}}
I_iP_i-\mu_k\overline P_k.
$$

令 $\rho_k=\lambda/\Gamma_k$，最小化 $E_k$ 得：

$$
a_k
=
\frac{
\operatorname{Cov}_k(I,P)
+\rho_k\gamma_k}
{\sigma_{r,k}^2+\rho_k},
\qquad
b_k
=
\overline P_k-a_k\mu_k.
$$

这与普通 Guided Filter 的差别出现在两个位置：

1. 正则系数由固定 $\varepsilon$ 变为梯度相关的 $\lambda/\Gamma_k$；
2. 斜率不再向 $0$ 收缩，而是向 $\gamma_k$ 收缩。

得到每个窗口的系数后，与 Guided Filter 一样对重叠系数做均值：

$$
\overline a_i
=
\frac1{|\{k:i\in\omega_k^{(r)}\}|}
\sum_{k:i\in\omega_k^{(r)}}a_k,
\qquad
\overline b_i
=
\frac1{|\{k:i\in\omega_k^{(r)}\}|}
\sum_{k:i\in\omega_k^{(r)}}b_k,
$$

最终：

$$
Q_i=\overline a_iI_i+\overline b_i.
$$

## 3. 核心推导

固定窗口 $k$，把能量对 $b_k$ 求偏导：

$$
\frac{\partial E_k}{\partial b_k}
=
\frac2{|\omega_k^{(r)}|}
\sum_{i\in\omega_k^{(r)}}(a_kI_i+b_k-P_i).
$$

令其为零，得到：

$$
b_k=\overline P_k-a_k\mu_k.
$$

再对 $a_k$ 求偏导：

$$
\frac{\partial E_k}{\partial a_k}
=
\frac2{|\omega_k^{(r)}|}
\sum_{i\in\omega_k^{(r)}}I_i(a_kI_i+b_k-P_i)
+\frac{2\lambda}{\Gamma_k}(a_k-\gamma_k).
$$

代入 $b_k$，利用局部均值和协方差定义，有：

$$
a_k\sigma_{r,k}^2-\operatorname{Cov}_k(I,P)
+\frac{\lambda}{\Gamma_k}(a_k-\gamma_k)=0.
$$

整理得到：

$$
\left(
\sigma_{r,k}^2+\frac{\lambda}{\Gamma_k}
\right)a_k
=
\operatorname{Cov}_k(I,P)
+\frac{\lambda}{\Gamma_k}\gamma_k,
$$

即为第 2 节的闭式解。

从极限看：

- 若 $\lambda\to0$，$a_k\to\operatorname{Cov}_k(I,P)/\sigma_{r,k}^2$，正则项不再控制斜率。
- 若 $\lambda\to\infty$，$a_k\to\gamma_k$，局部输出接近 $Q_i\approx\gamma_kI_i+(\overline P_k-\gamma_k\mu_k)$。
- 若局部多尺度梯度活动量高，$\chi_k$ 大，$\gamma_k$ 接近 $1$；斜率先验倾向于保留引导图梯度。
- 若局部平坦或梯度活动量低，$\gamma_k$ 接近 $0$；斜率先验更接近普通 Guided Filter 的平滑行为。高活动量本身不代表方向相干，高对比纹理也可能得到较大的 $\gamma_k$。

### 3.1 与普通 Guided Filter 的明确区别

普通 Guided Filter 的局部能量可以写成：

$$
E_k^{\mathrm{GF}}
=
\frac1n\sum_i(a_kI_i+b_k-P_i)^2
+\varepsilon a_k^2.
$$

其斜率解为：

$$
a_k^{\mathrm{GF}}
=
\frac{\operatorname{Cov}_k(I,P)}
{\sigma_{r,k}^2+\varepsilon}.
$$

Gradient-Domain Guided Filter 则使用：

$$
E_k^{\mathrm{GDGF}}
=
\frac1n\sum_i(a_kI_i+b_k-P_i)^2
+\frac{\lambda}{\Gamma_k}(a_k-\gamma_k)^2.
$$

具体区别如下：

- **正则目标不同**：GF 把 $a$ 拉向 $0$；GDGF 把 $a$ 拉向梯度先验 $\gamma_k$。
- **正则强度不同**：GF 的 $\varepsilon$ 固定；GDGF 用 $\lambda/\Gamma_k$ 根据多尺度梯度活动量调整。
- **边缘语义不同**：GF 通过小斜率实现平坦区平滑、大斜率保留边缘；GDGF 显式让高活动量像素的斜率接近 $1$。该先验不检查方向一致性，因此也会响应高对比纹理。
- **统计尺度不同**：GDGF 需要半径 $1$ 和半径 $r$ 两个方差的乘积，普通 GF 只使用工作窗口统计。
- **模型类别相同**：两者都在局部窗口中拟合仿射模型并平均重叠系数。GDGF 不是 Poisson 重建，也不直接约束 $\nabla Q=\nabla I$。

因此，把 GDGF 解释成“在 Guided Filter 后额外做一次梯度域泊松积分”是错误的。它改变的是局部回归中的斜率先验，输出仍由高分辨率引导图逐点回代。

## 4. 解的性质

- 固定引导图时，每个窗口的能量是严格凸二次函数。当 $\lambda/\Gamma_k>0$ 时，$(a_k,b_k)$ 唯一。
- 对固定引导图 $I$，系数是输入 $P$ 的线性函数，最终输出对 $P$ 也是线性的；但系数随空间位置变化，因此一般不等于一个全局平移不变卷积。
- 若引导图完全平坦，$\chi_k=0$，退化规则决定 $\gamma_k$；系数 $a_k$ 由先验和协方差共同决定。若输入也平坦，输出保持平坦。
- 对多尺度梯度活动量高的边缘，较高的 $\gamma_k$ 会抵消向零收缩，保持或恢复边缘斜率；但高对比纹理也可能获得相近的 $\gamma_k$，因此该算法并不等价于结构张量相干性判断。
- $\Gamma_k$ 提供全图尺度归一化，使 $\lambda/\Gamma_k$ 的比较不只依赖绝对图像对比度；但换动态范围 $L$ 后仍必须重新解释 $\delta$ 和 $\lambda$。
- 由于需要全图 $\overline\chi$、$\min\chi$ 和 $\sum1/(\chi+\delta)$，该算法的参数不再是纯局部常量；实现中全局统计变化会改变所有像素的斜率先验。
- 彩色图像若逐通道独立处理，不同通道可能得到不同边缘先验，产生色边；共享引导结构或向量模型属于另行定义。

## 5. 离散算法

```text
Algorithm 1: 梯度域引导滤波
1. 读取单通道 I、输入 P、半径 r、全局正则 lam 和动态范围 L。
2. 用半径 1 的箱式均值计算 sigma1_sq，用半径 r 的箱式均值计算 sigmar_sq。
3. 计算 chi = sqrt(sigma1_sq .* sigmar_sq)。
4. 根据 delta=(0.001L)^2 计算 Gamma 与全图归一化常数。
5. 计算 mean_chi、min_chi、eta 和逐像素 gamma。
6. 计算局部 mean_I、mean_P、mean_IP，得到 cov_IP 与 var_r。
7. 计算 rho = lam ./ Gamma。
8. 计算 a = (cov_IP + rho.*gamma) ./ (var_r + rho)。
9. 计算 b = mean_P - a.*mean_I。
10. 对 a、b 做半径 r 的均值滤波，输出 Q = mean_a.*I + mean_b。
11. 记录边界、退化 eta、动态范围和逐通道处理策略。
```

实际实现可用预先计算的箱式均值或积分图；彩色通道应按共享统计还是逐通道统计明确分支。

## 6. 参数与尺度

- $r$ 是工作空间尺度，单位为像素。$r=1$ 时小窗口和工作窗口重合，$\sigma_{1,k}=\sigma_{r,k}$，多尺度梯度活动量退化为单尺度方差。
- $\lambda$ 控制斜率正则强度，单位与 $I^2$ 相同；$\lambda/\Gamma_k$ 参与分母，因此可直接与 $\sigma_{r,k}^2$ 比较。
- $\delta$ 是平坦区稳定项，单位与 $\chi_k$ 相同。它应与 $L^2$ 相关；在 8 位图像和 $[0,1]$ 图像之间不能直接复用。
- $\gamma_k$ 的陡峭程度由 $\eta$ 决定，$\eta$ 的单位是 $\chi_k^{-1}$。全图梯度活动量分布范围很小时，必须定义稳定的退化规则。
- $L$ 是引导值的最大尺度而非输入 $P$ 的范围。若输入是深度、alpha 或 HDR 数据，仍需由引导图决定 $\delta$。
- 窗口边界若用复制延拓，常值区域 $\chi=0$；若用零延拓，边缘处会产生伪梯度并改变 $\Gamma$ 和 $\gamma$。

## 7. 复杂度与数值问题

设图像有 $N$ 个像素、通道数为 $C$，窗口半径为 $r$。

- 小窗口方差、工作窗口方差、均值、协方差和系数平均都可用箱式均值或积分图在 $O(NC)$ 时间内完成，计算复杂度与 $r$ 基本无关。
- 额外存储包括 $I$、$P$、两个方差、$\chi$、$\Gamma$、$\gamma$、$a$、$b$ 和最终均值，通常为 $O(NC)$ 的多个缓冲。
- 彩色逐通道处理的常数约随 $C$ 增长；若共享结构统计，需要另外定义通道聚合。

常见数值问题：

- 用 `E[I^2]-E[I]^2` 计算平方差可能产生负方差，需截断为零或使用稳定中心矩。
- $\eta$ 的分母接近零时，sigmoid 饱和或除零。
- $\chi+\delta$ 在极端动态范围下过小或过大，造成 $\Gamma$ 与正则强度失真。
- 边界复制使 $\chi=0$，边界先验与内部不一致。
- 彩色通道独立计算会产生不一致的 $\Gamma$ 和 $\gamma$，导致颜色边缘错位。

## 8. 历史来源与关系

Kou、Chen、Wen 与 Li 在 2015 年提出 Gradient Domain Guided Image Filtering，发表在 IEEE Transactions on Image Processing，卷 24、期 11、页码 4528--4539。该工作的核心是将引导图的多尺度局部方差组合成梯度活动权重，并用其修改 Guided Filter 的斜率正则。

它与 03-13 Guided Filter 共享局部线性模型和系数均值步骤；与 03-14 Fast Guided Filter 的加速目标不同；与 03-16 WLS、03-17 L0、03-18 RTV 的全局能量优化也不同。它的“梯度域”是统计正则空间，而非先重建梯度场再积分。

## 9. 工程选型

| 约束 | 数学选择 | 主要代价 |
|---|---|---|
| 普通 Guided Filter 在弱纹理上过度平滑 | 梯度加权先验 | 多个方差/权重缓冲 |
| 需要高活动量边缘保持 | 较大 $\lambda$ 与梯度 $\gamma$ | 也可能放大高对比纹理或伪边缘 |
| 平坦区域优先 | 较小 $\lambda$ 或更大 $\delta$ | 细节保留增强 |
| 彩色图需颜色一致 | 共享梯度统计或向量扩展 | 需重新定义模型 |
| 大图实时处理 | 箱式均值/积分图 | 内存和全局统计 |
| 需要全局梯度重建 | Poisson 或 WLS | 离开本卡的局部模型 |

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 输出与普通 Guided Filter 几乎相同 | $\lambda$ 太小或 $\gamma$ 接近 $0$ | 记录 $\Gamma,\gamma$ 和 $a$ 的分布 |
| 高频条纹或方向纹理被增强成“边缘” | $\chi$ 只表示多尺度梯度活动量，不检查方向一致性 | 同时绘制 $\chi$ 图与结构张量相干性图，分别输入边缘和高对比纹理 |
| 平坦区域出现斑块 | 方差相消、$\eta$ 不稳定或边界噪声 | 输入常值加微噪声，检查 $\chi$ 和 $\gamma$ |
| 彩色边缘出现色边 | 通道独立梯度先验 | 共享统计与逐通道统计对照 |
| 动态范围改变后结果跳动 | $L$、$\delta$、$\lambda$ 未重标定 | 对同一图像缩放到 $[0,1]$ 和 $[0,255]$ 比较 |
| 边缘附近出现光晕 | 窗口跨越边缘，系数仍被平滑 | 观察 $a_k,b_k$ 和边缘剖面 |

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 父算法 | Guided Filter | 局部仿射模型与重叠系数平均 |
| 加速版 | Fast Guided Filter | 下采样系数，不改变基本斜率先验 |
| 特例 | 普通 Guided Filter | 令 $\gamma_k=0$、$\Gamma_k=1$ 并令正则常量 |
| 全局优化对照 | WLS | 加权梯度二次项与全局线性系统 |
| 全局优化对照 | L0、RTV | 非二次或非凸结构—纹理先验 |
| 相关概念 | 梯度域 | 共享梯度结构语言，但不等同于 Poisson 积分 |
