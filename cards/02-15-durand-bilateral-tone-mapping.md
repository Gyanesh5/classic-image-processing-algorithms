---
id: 02-15
title: Durand 双边滤波色调映射
chapter: "02"
family:
  - 色调映射
  - 保边分解
  - 双边滤波
status: 复核
first_published: 2002（题录待核验）
source: Durand 与 Dorsey, Fast Bilateral Filtering for the Display of High-Dynamic-Range Images（题录待核验）
implementations:
  - 自定义 log 亮度双边滤波
  - Fast bilateral filter 研究实现待核验
  - HDR 软件中的 bilateral tone mapping 模式待核验
---

# Durand 双边滤波色调映射

> Durand 方法在 log 亮度上把画面分成保边基图和细节层，压缩基图而保留细节。它适合 HDR 显示映射，但不等同于重建 HDR；强边缘是否进入基图、光晕是否出现，取决于双边空间尺度、值域尺度和数值近似。

## 1. 问题与假设

输入为已线性化、已配准的 HDR 场景颜色 $\mathbf C_w(\mathbf p)$。目标是压缩从场景辐射到显示相对亮度的动态范围，同时尽量保留物体纹理和边缘细节。

本卡假设：

- 输入 HDR 已经由多曝光重建、渲染或其他物理/合成流程获得；本卡不处理曝光对齐、相机响应曲线、去鬼影和饱和恢复。
- 场景亮度 $L(\mathbf p)>0$。零、负值或无效像素先处理。
- 显示压缩在 $\log L$ 域进行，因为乘性曝光和亮度比在该域表现为加法。
- 双边滤波在 log 亮度上进行，空间权重和值域权重的单位必须分别定义。
- 基图压缩与细节保留是两个独立步骤；颜色恢复和显示传递函数另算。
- 双边滤波权重的快速近似会改变有效核和误差界，必须记录。

若直接对编码 sRGB 取 log 并称为场景亮度，会混淆传感器/显示编码与物理辐射模型。

## 2. 数学定义

### 2.1 场景亮度与 log 域

由线性场景颜色和声明的亮度权重 $\boldsymbol\omega$ 得到：

$$
L(\mathbf p)
=
\sum_c\omega_c C_{w,c}(\mathbf p),
\qquad
\omega_c\geq0,
\quad
\sum_c\omega_c=1.
$$

在 $L(\mathbf p)>0$ 处定义：

$$
\ell(\mathbf p)
=
\log L(\mathbf p).
$$

若原始值可能为零，可使用 $L_\epsilon=L+\epsilon$ 或有效掩码；不同规则会改变暗部。

### 2.2 双边滤波基图

连续形式可写为：

$$
B(x)
=
\frac{
\displaystyle\int
w(x,y)\ell(y)\,dy
}{
\displaystyle\int
w(x,y)\,dy
},
$$

$$
w(x,y)
=
\exp
\left(
-\frac{\|x-y\|_2^2}
{2\sigma_s^2}
\right)
\exp
\left(
-\frac{(\ell(x)-\ell(y))^2}
{2\sigma_r^2}
\right).
$$

离散形式：

$$
B_{\mathbf p}
=
\frac{
\displaystyle\sum_{\mathbf q\in\Omega_{\mathbf p}}
w_{\mathbf p,\mathbf q}\ell_{\mathbf q}
}{
\displaystyle\sum_{\mathbf q\in\Omega_{\mathbf p}}
w_{\mathbf p,\mathbf q}
},
$$

$$
w_{\mathbf p,\mathbf q}
=
\exp
\left(
-\frac{\|\mathbf p-\mathbf q\|_2^2}
{2\sigma_s^2}
\right)
\exp
\left(
-\frac{(\ell_{\mathbf p}-\ell_{\mathbf q})^2}
{2\sigma_r^2}
\right).
$$

$\sigma_s$ 以像素为单位，$\sigma_r$ 以 log 亮度为单位。若输入亮度尺度不同，相同 $\sigma_r$ 对应的亮度比阈值也不同。

### 2.3 基图与细节

定义细节层：

$$
D_{\mathbf p}
=
\ell_{\mathbf p}-B_{\mathbf p}.
$$

由双边滤波的加权归一化可看出，$D$ 在基图近似平稳的区域小，在双边基图没有跟随的结构处大。它不是给定频带的线性滤波结果，因为权值依赖局部亮度。

### 2.4 压缩基图

令基图的有效均值为：

$$
\overline B
=
\frac1{N_v}
\sum_{\mathbf p\in\mathcal V}
B_{\mathbf p}.
$$

选择压缩因子 $\gamma\geq1$：

$$
B'_{\mathbf p}
=
\overline B
+
\frac{B_{\mathbf p}-\overline B}
{\gamma}
+\delta.
$$

其中 $\delta$ 是目标亮度或显示偏移。重建的 log 显示亮度为：

$$
\ell'_{\mathbf p}
=
B'_{\mathbf p}
+D_{\mathbf p}.
$$

显式写成：

$$
\ell'_{\mathbf p}
=
\ell_{\mathbf p}
-
\left(
1-\frac1\gamma
\right)
\left(
B_{\mathbf p}-\overline B
\right)
+\delta.
$$

$\gamma=1$ 时除平移外保持原 log 亮度；$\gamma\to\infty$ 时基图的变化被压到接近常数，仅保留 $D$ 与偏移。实际范围通常介于两者之间。

### 2.5 相对显示亮度与颜色

相对显示亮度可定义为：

$$
L_d(\mathbf p)
=
\exp
\left(
\ell'_{\mathbf p}
\right).
$$

为了把显示亮度调到期望中间调，可选择：

$$
\delta
=
\log L_{\mathrm{target}}
-
\overline B,
$$

严格地说，均值和细节均值可能不为零，所以最终均值应按实际有效像素检查，而不是假定该式精确命中。

线性颜色按亮度比例恢复：

$$
\mathbf C_d(\mathbf p)
=
\frac{L_d(\mathbf p)}
{L(\mathbf p)}
\mathbf C_w(\mathbf p),
\qquad
L(\mathbf p)>0.
$$

然后执行色域映射、裁剪和显示编码。若只修改亮度而未处理色度，也可采用其他饱和度和色域策略，但不再是单纯的亮度比例恢复。

## 3. 核心推导

把 log 亮度分成：

$$
\ell=B+D.
$$

Durand 方法保持 $D$，将 $B$ 围绕均值压缩：

$$
B'=\overline B+\frac{B-\overline B}{\gamma}+\delta.
$$

于是：

$$
\ell'=B'+D.
$$

基图的逐像素变化被缩放为 $1/\gamma$，而细节层没有显式缩放。形式上有：

$$
\nabla B'
=
\frac1\gamma\nabla B,
\qquad
\nabla D=\nabla\ell-\nabla B.
$$

所以输出梯度的理想模型为：

$$
\nabla\ell'
=
\frac1\gamma\nabla B+\nabla D.
$$

强边缘若被双边滤波保留在 $B$ 中，其梯度主要按 $1/\gamma$ 压缩；普通纹理若留在 $D$ 中，其梯度保持不变。这就是保边分解用于 HDR 显示的核心。

双边权重同时考虑空间距离和 log 亮度差。在强边缘两侧，亮度差使跨边权值接近零，所以 $B$ 更可能保持边缘；在平缓区域内，空间核占主导，$B$ 近似局部平滑。值域权重可以改写成亮度比形式：

$$
\exp
\left(
-\frac{(\log L_p-\log L_q)^2}
{2\sigma_r^2}
\right)
=
\exp
\left(
-\frac{\log^2(L_p/L_q)}
{2\sigma_r^2}
\right).
$$

因此 $\sigma_r$ 可解释为对亮度比的尺度容忍度。

如果双边滤波退化为普通 Gaussian，$B$ 会跨过强边缘，边缘容易进入 $D$ 或形成与压缩基图不匹配的亮暗带。如果值域尺度很小，$B$ 几乎不跨任何非平坦变化，许多细节被基图吸收并一起压缩，局部对比保留减少。

## 4. 解的性质

在归一化权重和正亮度条件下，常数 log 亮度图像得到 $B=\ell$、$D=0$；压缩后 $\ell'=\ell+\delta$，因此空间细节仍为零，只发生全局亮度平移。若 $\delta=0$ 且 $\gamma=1$，理论输出回到输入。

双边基图是数据依赖、平移相关的非线性滤波。它不满足普通卷积的频响叠加，也不能用一个固定冲动响应完整描述。分解的“基图”和“细节”不是唯一物理层，只是由选定双边核定义的两层表示。

当 $\gamma$ 增大，基图变化压缩更强，输出动态范围更小，边缘对比和较大尺度亮度梯度也被压缩。$D$ 保持可能使细纹理相对变强，同时噪声也被保留；如无噪声控制，暗部噪声会随显示提亮变得明显。

若快速双边实现产生梯度反转、量化阶梯或空间变化误差，$D$ 和重建结果也会受影响。不同近似方法没有相同的理论边界，不能只比较名义 $\sigma_s,\sigma_r,\gamma$。

颜色比例恢复保持通道比，但压缩后的通道可能超出色域。裁剪会改变色度；逐通道双边分解会选择不同基图并破坏通道关系。

## 5. 离散算法

```text
Algorithm 1: 双边滤波 log 亮度色调映射
1. 声明线性 HDR 颜色、亮度权重、有效掩码和输出白点。
2. 计算 L，处理零/负值，取 ell=log(L) 或稳定化 log。
3. 选择 sigma_s、sigma_r、双边支持、快速近似和边界规则。
4. 计算 B=BF(ell)，并验证常值输入得到常值。
5. 计算 D=ell-B。
6. 选择 gamma>=1 和目标中间调，计算 B'=mean(B)+(B-mean(B))/gamma+delta。
7. 计算 ell'=B'+D，重建 L_d=exp(ell')。
8. 按 C_d=(L_d/L)*C_w 恢复颜色，执行色域、裁剪和显示编码。
9. 保存双边参数、近似误差、均值、gamma、delta 和颜色策略。
```

朴素双边实现为每个像素遍历 $|\Omega_{\mathbf p}|$ 个邻居。空间域截断常用 $|p-q|\leq K_s\sigma_s$；值域不能仅靠空间截断保证，因为极亮边缘可能需要更小权值。分块、双边网格、Gaussian KD-tree 等快速算法各有自身近似和边界。

## 6. 参数与尺度

- 亮度权重 $\boldsymbol\omega$：定义 log 亮度和颜色比例恢复的基准。
- $\sigma_s$：空间尺度，单位像素；决定基图能平滑多大结构。
- $\sigma_r$：log 亮度值域尺度；决定怎样的亮度差被视为边缘。
- 空间截断半径：影响计算、缓存和有效核。
- $\gamma$：基图压缩因子，$\gamma\geq1$；越大压缩越强。
- $\delta$ 或目标中间调：设置显示 log 亮度的平移。
- 双边近似方法：朴素、双边网格、KD-tree、导向近似等。
- 颜色恢复与输出编码：色度保持、色域和传递函数。

$\sigma_s$ 和 $\sigma_r$ 不可互相替代。增大 $\sigma_s$ 让基图跨更大空间，增大 $\sigma_r$ 允许跨更大的亮度差；前者是空间尺度，后者是亮度比尺度。分辨率变化时，保持相同场景结构通常需要同时调整 $\sigma_s$，但 $\sigma_r$ 依据亮度比不因像素数直接改变。

## 7. 复杂度与数值问题

设像素数为 $N$，通道数为 $C$，每像素平均访问 $K$ 个邻居。朴素双边滤波为：

$$
O(NCK),
$$

空间支持半径增大时 $K$ 按面积增长。快速近似可接近 $O(N)$ 或 $O(N\log N)$，但需要额外网格、采样或树结构。基图、细节、颜色和输出至少各需要 $O(NC)$ 级存储，分块实现可降低峰值内存。

数值风险包括：

- 对线性 HDR 值直接取 log 前未处理零和负值。
- $\sigma_r$ 在编码域和线性光 log 域使用同一数值。
- 双边权重总和为零或过小，归一化不稳定。
- 空间截断过短，基图出现块状或棋盘误差。
- 快速双边近似发生梯度反转、颜色/亮度混叠。
- $\gamma$ 与目标偏移重复缩放，导致均值漂移。
- 细节层保留噪声，显示提亮后噪声显著。
- 颜色比例恢复后在编码前色域裁剪。

指数在 log 亮度较大时可能溢出。可先减去有效最大值、用相对 log 亮度输出，或在最终显示映射中保持标度；不能让浮点溢出替代算法定义。

## 8. 历史来源与关系

Durand 与 Dorsey 在 2002 年提出以快速双边滤波分解 HDR 图像亮度、压缩基图并保留细节的显示方法。作者、题名、正式出版、双边近似和原始参数待核验。本卡保留其“log 亮度 + 保边基图 + 细节保留”的数学核心，不声称每个快速实现使用同一双边核。

与 [双边滤波](03-11-bilateral-filtering.md)的值域依赖核不同，线性 Gaussian 核不读取像素差。与 [非锐化掩蔽](02-12-unsharp-masking.md)相比，Durand 不是简单加回固定高频，而是先压缩基图，再保留细节层。与 [局部对比度增强](02-13-local-contrast-enhancement.md)相比，本卡的输出目标明确是 HDR 场景亮度到显示相对亮度。与 [Reinhard 全局色调映射](02-14-reinhard-tone-mapping.md)相比，本卡引入空间保边分解；与 [梯度域色调映射](02-16-gradient-domain-tone-mapping.md)相比，它不要求目标梯度可积重建。

## 9. 工程选型

| 约束 | 数学选择 | 主要代价 |
|---|---|---|
| 需要 HDR 基图压缩且减少光晕 | 双边基图 + 细节保留 | 非线性成本与参数敏感 |
| 实时视频 | 快速双边近似 + 时域平滑 | 近似误差和闪烁 |
| 强边缘要求清晰 | 较小 $\sigma_r$、保守 $\gamma$ | 细节被基图吸收 |
| 细纹理优先 | 较大 $\sigma_r$、较大空间支持 | 强边可能跨入基图，光晕风险 |
| 颜色稳定 | 亮度双边 + 比例恢复 | 色域裁剪 |
| 可证明频响 | Gaussian/线性分解 | 光晕更明显但算子简单 |

实现选型应报告双边近似类型和误差，而不是只列 `bilateral` 参数。对同一 HDR 场景，空间截断、采样网格和归一化不同会产生不同的局部细节层。

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 强边附近出现宽亮暗光晕 | 双边值域尺度太大或近似跨边 | 阶跃与亮窗图扫描 $\sigma_r$ |
| 细节被压平 | $\sigma_r$ 太小，细节进入基图 | 保存 $B,D$，改变 $\sigma_r$ |
| 暗部噪声显著 | 细节保持且目标亮度提高 | 低照度噪声图扫描 $\gamma,\delta$ |
| 块状或棋盘基图 | 快速双边网格、空间截断或量化 | 冲激/光滑渐变检查 $B$ |
| 颜色过饱和或偏色 | 比例恢复后色域裁剪 | 中性灰、彩色高光和色域边界 |
| 视频局部闪烁 | 双边近似和时域参数不稳定 | 固定场景序列，记录 $B,D$ |
| $\gamma=1$ 仍不恢复原图 | 偏移、均值或近似误差 | 保存均值、$\delta$ 和双边误差 |
| 高光失去细节 | 输入已裁切，不是 tone mapping 能恢复 | 检查原始曝光饱和掩码 |

诊断应同时显示 $\ell,B,D,\ell',L_d,C_d$、双边权重和裁剪掩码。最小实验包括常数、阶跃、亮暗窗口、平滑渐变、噪声平场、彩色高光和多帧固定场景。

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 前序 | HDR 辐射度重建 | 提供线性高动态范围输入 |
| 前序 | [双边滤波](03-11-bilateral-filtering.md) | 保边局部加权核 |
| 同族 | [Reinhard 全局色调映射](02-14-reinhard-tone-mapping.md) | 全局曲线与空间分解对比 |
| 同族 | [局部对比度增强](02-13-local-contrast-enhancement.md) | 基图/细节与局部增益 |
| 后序 | [梯度域色调映射](02-16-gradient-domain-tone-mapping.md) | 以梯度调制替代显式双边基图 |
| 相关 | 显示传递函数与色域映射 | 从显示亮度到输出码值 |
