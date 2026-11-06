---
id: "04-10"
title: 高斯差分 DoG
chapter: "04"
family:
  - 尺度空间
  - 带通表示
  - 冗余多尺度分析
status: 复核
first_published: 1980（Marr–Hildreth 相关工作；具体表示归属待核验）
source: Marr、Hildreth（1980）；Lowe（2004）等相关工作待核验
implementations:
  - OpenCV GaussianBlur
  - scikit-image difference_of_gaussians
  - SIFT difference-of-Gaussian pipeline
---

# 高斯差分 DoG

> 本卡把同一网格上的 DoG 定义为 $D_{\sigma,k\sigma}=B_{k\sigma}-B_{\sigma}$，其中 $B_\sigma=G_\sigma*I$。它近似尺度归一化 LoG 的带通响应；拉普拉斯金字塔残差则是抽样 Gaussian 层减去一个指定的上采样粗层。两者都需要 Gaussian 低通，但不是同一个表示。

相关页面：[第 04 章](../README.md)、[04-09 拉普拉斯金字塔](04-09-laplacian-pyramid.md)、[采样、重建与混叠](../concepts/采样、重建与混叠.md)。

## 1. 问题与假设

DoG 用两个不同尺度的 Gaussian 模糊结果之差获得带通响应。它常用于尺度空间中的斑点、边缘和局部极值分析，也用于把尺度连续的 Gaussian 平滑压缩成有限的差分层。

本卡的假设如下：

- 输入 $I:\Omega\to\mathbb{R}$ 是标量图像；多通道图像默认逐通道处理。
- 两个 Gaussian 核使用同一卷积约定、同一像素间距、同一归一化和同一边界规则。
- 连续图像可以无边界地定义；有限图像必须显式选择零、复制、镜像或周期扩展。
- 尺度参数 $\sigma$ 与像素间距使用同一单位。若实现使用“像素标准差”，物理尺度为 $\sigma h$。
- 若把多个 DoG 层排成尺度栈，帧、层间距和是否重采样必须单独声明。DoG 本身不等于 Gaussian 金字塔，也不自动产生可逆金字塔重构。

连续 Gaussian 记为：

$$
G_\sigma(\mathbf x)
=
\frac{1}{2\pi\sigma^2}
\exp\left(
-\frac{\|\mathbf x\|_2^2}{2\sigma^2}
\right),
\qquad
\mathbf x\in\mathbb{R}^2,
$$

其中 $\sigma>0$。平滑图像记为：

$$
B_\sigma(\mathbf x)
=
(G_\sigma*I)(\mathbf x)
=
\int_{\mathbb{R}^2}
G_\sigma(\mathbf x-\mathbf y)I(\mathbf y)\,d\mathbf y.
$$

固定尺度倍率 $k>1$，本卡的 DoG 为：

$$
D_{\sigma,k\sigma}(\mathbf x)
=
B_{k\sigma}(\mathbf x)-B_\sigma(\mathbf x).
$$

若软件把顺序反过来，整体符号改变而零交叉集合的符号也会改变；比较不同实现前必须先固定顺序。SIFT 文献中常用的尺度栈还要指定每组的图像尺寸、组内层间距和极值比较的相邻层。

## 2. 数学定义

由线性卷积，

$$
D_{\sigma,k\sigma}
=
(G_{k\sigma}-G_\sigma)*I.
$$

因此 DoG 是一个线性平移不变滤波器，其核为两个归一化 Gaussian 之差。二维 Fourier 变换采用本仓库 `04-01` 的约定时，Gaussian 的传递函数为：

$$
\widehat G_\sigma(\boldsymbol\nu)
=
\exp\left(
-2\pi^2\sigma^2
\|\boldsymbol\nu\|_2^2
\right),
$$

其中 $\boldsymbol\nu=(\nu_1,\nu_2)$ 的单位是空间长度的倒数。于是：

$$
\widehat D_{\sigma,k\sigma}(\boldsymbol\nu)
=
\left[
\exp\left(
-2\pi^2k^2\sigma^2\|\boldsymbol\nu\|_2^2
\right)
-
\exp\left(
-2\pi^2\sigma^2\|\boldsymbol\nu\|_2^2
\right)
\right]
\widehat I(\boldsymbol\nu).
$$

当 $k>1$ 时，两个 Gaussian 的归一化使零频增益为零：

$$
\widehat D_{\sigma,k\sigma}(\mathbf 0)
=
1-1=0.
$$

所以常数图像经过 DoG 后为零，低频趋势被抑制；高频也不一定被保留，因为更小尺度的 Gaussian 已经把最高频压掉。DoG 的频带位置由 $\sigma$ 和 $k$ 共同决定，而不是只看“两个 Gaussian 相减”。

在离散网格上，令 $I[r,c]$ 为输入，$h_\sigma$ 为归一化、可分离的有限 Gaussian 核，边界索引按声明规则扩展。则：

$$
B_\sigma[r,c]
=
(h_\sigma*I)[r,c],
\qquad
D_{\sigma,k\sigma}[r,c]
=
B_{k\sigma}[r,c]-B_\sigma[r,c].
$$

若像素间距为 $\Delta$，连续核参数和离散核参数应满足或明确记录换算关系。若只给出“核宽为整数个像素”，就不能把该整数直接当作物理标准差。

## 3. 核心推导

二维 Gaussian 满足：

$$
\frac{\partial G_\sigma}{\partial\sigma}
=
\sigma\Delta G_\sigma,
$$

其中 $\Delta$ 是空间拉普拉斯算子。固定 $k>1$，对 $B_\sigma$ 关于尺度做一阶展开：

$$
B_{k\sigma}-B_\sigma
=
\left.
\frac{\partial B_\sigma}{\partial\sigma}
\right|_{\sigma}
(k-1)\sigma
+
O\bigl((k-1)^2\sigma^2\bigr).
$$

代入 Gaussian 的尺度导数：

$$
B_{k\sigma}-B_\sigma
\approx
(k-1)\sigma^2\Delta B_\sigma.
$$

因此 DoG 是尺度归一化 LoG 的有限差分近似。这个近似说明：

- DoG 的主要理想响应接近一个带通、径向对称的 Laplacian-of-Gaussian 响应。
- $k$ 越接近 1，有限差分越接近尺度导数；$k$ 很大时，它仍是一个 DoG，但不能把一阶近似当作精确等式。
- 近似的是连续的尺度导数或 LoG，不是“对原图做一次离散拉普拉斯”。
- LoG 的符号取决于取 $B_{k\sigma}-B_\sigma$ 还是反向；符号不改变频带支撑，但改变亮暗斑点的响应符号。

计算 DoG 的径向峰值也有直接公式。令

$$
s=2\pi^2\sigma^2\|\boldsymbol\nu\|_2^2,
\qquad
\rho=k^2>1.
$$

忽略符号，DoG 频率响应的幅度为：

$$
h(s)=e^{-s}-e^{-\rho s}.
$$

令 $h'(s)=0$，得到：

$$
-e^{-s}+\rho e^{-\rho s}=0
\quad\Longrightarrow\quad
s_*=\frac{\log\rho}{\rho-1}
=
\frac{2\log k}{k^2-1}.
$$

所以峰值径向频率满足：

$$
\|\boldsymbol\nu_*\|_2^2
=
\frac{\log k}{\pi^2\sigma^2(k^2-1)}.
$$

这给出一个可检验的性质：固定 $k$ 时，峰值频率与 $1/\sigma$ 成反比；改变 $k$ 会同时改变频带中心和带宽。实际离散 Gaussian 被截断后，峰值位置还会受到截断核和采样误差影响。

## 4. 解的性质

DoG 是线性算子。对同一 $\sigma,k$ 和同一组归一化 Gaussian 核：

$$
D[a I_1+b I_2]
=
aD[I_1]+bD[I_2].
$$

在无边界、连续平移和连续旋转下，Gaussian 与 DoG 都保持相应的平移、旋转协变。二维核是径向对称的，所以单个 DoG 没有方向选择性；多方向结构分析需要额外的方向滤波器或方向导数，不能把 DoG 的尺度选择解释成方向选择。

归一化 Gaussian 满足：

$$
\int_{\mathbb{R}^2}G_\sigma(\mathbf x)\,d\mathbf x=1,
\qquad
\int_{\mathbb{R}^2}D_{\sigma,k\sigma}(\mathbf x)\,d\mathbf x=0.
$$

因此在全平面无边界模型中，常数分量被消除；但边界附近若没有一致的扩展，实际离散和可能不为零。DoG 不是能量保持变换；它的传递函数在零频和高频处都可能很小，不能把响应平方和当作原图能量。

单个 DoG 输出不是原图的可逆表示。其频域传递函数在 $\|\boldsymbol\nu\|=0$ 时为零，并且只在某个尺度带内有较强响应。若保存同一网格上的有限差分链 $D_s=B_{s+1}-B_s$ 和顶部层 $B_K$，则可以通过差分累加恢复所存储的 $B_0$；当 $B_0=I$ 与采样网格完全一致时，这个代数闭环确实能恢复输入。但常见的尺度空间往往从 $\sigma_0>0$ 的预模糊层开始，或者不保存顶部参考层；此时只能恢复有限个模糊层中的参考层，不能无条件恢复未模糊的原图。抽取、边界、量化和下游修改又会引入另外的不可逆因素。

DoG 的“尺度”由核标准差和层间距决定。若 $\sigma_s=\sigma_0 2^{s/S}$，通常定义：

$$
D_s
=
B_{\sigma_{s+1}}-B_{\sigma_s},
\qquad
\sigma_{s+1}/\sigma_s
=
2^{1/S}.
$$

层号 $s$ 本身不是物理尺度；层间距和每组是否重采样决定跨层频率覆盖。若在一个 octave 内没有正确衔接，尺度栈可能在中频留下覆盖空洞，也可能在边界附近因反复截断产生伪极值。

### DoG 与 Laplacian pyramid 的区别

这是本卡最重要的结构区分。设同一细网格上的 Gaussian 层为 $B_\ell$ 和 $B_{\ell+1}$，则同网格 DoG 是：

$$
D_\ell^{\mathrm{DoG}}
=
B_{\ell+1}-B_\ell.
$$

拉普拉斯金字塔则先构造抽样 Gaussian 层 $G_\ell$，再用一个明确的上采样算子 $\mathcal U$ 定义：

$$
L_\ell
=
G_\ell-\mathcal U(G_{\ell+1}),
\qquad
L_K=G_K.
$$

两者的差别是结构性的：

| 项目 | 同网格 DoG | Laplacian pyramid |
|---|---|---|
| 层间运算 | 两个 Gaussian 模糊图相减 | 细层减去粗层上采样结果 |
| 空间网格 | 通常同一网格 | 各层尺寸按金字塔规则变化 |
| 是否必须有上采样 | 不必须 | 必须有，且分析与合成相位要匹配 |
| 典型用途 | 尺度空间、带通响应、极值检测 | 多尺度残差、闭环重构、融合 |
| 典型重构 | 单个 DoG 不可逆；完整栈需另设条件 | 保存顶部低频并逐层加法可精确闭环 |

若抽样金字塔中的 DoG 用重采样算子 $\mathcal R$ 写成：

$$
\widehat D_\ell^{\mathrm{DoG,s}}
=
\mathcal R(G_{\ell+1})-G_\ell,
$$

这里 $\mathcal R$ 把粗层 $G_{\ell+1}$ 重采样回父网格，且差分顺序与主定义 $D=B_{k\sigma}-B_\sigma$ 一致。04-09 的拉普拉斯残差是 $L_\ell=G_\ell-\mathcal U(G_{\ell+1})$，因此当 $\mathcal R=\mathcal U$ 时，

$$
\widehat D_\ell^{\mathrm{DoG,s}}
=
-L_\ell.
$$

也就是说，抽样 DoG 与 Laplacian residual 在数值上可以只差一个符号；但“某个数值相等或反号”不改变定义的层族、抽样规则和重构语义。把两者混为一谈，会导致错误地声称一个 DoG 极值栈天然能完成 Laplacian pyramid 的无损闭环。

另外，DoG 近似的是尺度导数或 LoG 的带通响应；Laplacian pyramid 残差是特定低通/上采样链的代数残差。Gaussian 平滑核、上采样核和抽取规则都会改变 Laplacian 层的频率响应，不能只由“两个 Gaussian 相减”推出金字塔的基或逆。

## 5. 离散算法

```text
Algorithm 1: 离散 DoG 响应
1. 固定输入 I、像素间距 Delta、sigma、k、核截断半径、归一化和边界模式。
2. 选择两个有效标准差 sigma 与 k*sigma；在连续核采样后归一化，
   或直接使用库函数的 Gaussian 核并记录其半径与边界规则。
3. 计算 B_sigma = h_sigma * I。
4. 计算 B_ksigma = h_ksigma * I。
5. 令 D = B_ksigma - B_sigma；若目标是尺度栈，继续计算下一层的 sigma。
6. 若做多尺度极值检测，只比较预先定义的相邻空间和尺度层，
   不能把不同尺寸、不同网格相位的层直接相减。
7. 若构造有限 Gaussian 层栈，保存顶部近似和层间参数；
   需要闭环时明确使用差分累加，而不是把单个 DoG 当作逆算子。
8. 检查常数图、脉冲、边界和已知正弦的响应。
```

二维 Gaussian 可分离实现：

$$
B_\sigma
=
h_{\sigma,x}*h_{\sigma,y}*I,
$$

其中两个一维核都归一化。核的坐标索引、卷积翻转和边界中心必须与库约定一致。若使用递归 Gaussian 近似，传递函数不是严格 Gaussian；应在尺度、峰值和边界实验上单独核验。

对尺度栈，一个常用网格为：

$$
\sigma_s
=
\sigma_0 2^{s/S},
\qquad
k_s
=
2^{1/S},
\qquad
D_s
=
B_{\sigma_{s+1}}-B_{\sigma_s},
$$

其中 $s=0,\ldots,S-1$，$S$ 是一个 octave 的层数。实现可在某个尺度跨过 octave 后进行空间重采样，但重采样后的 DoG 已经改变网格和边界模型，必须记录“重采样层”与“同网格 DoG”的差别。

## 6. 参数与尺度

- $\sigma$ 是 Gaussian 标准差，决定 DoG 的中心频率和最小可分析尺度。若只给整数核半径，应换算并记录等效 $\sigma$。
- $k$ 是相邻尺度倍率。$k$ 越接近 1，DoG 越接近尺度导数，但相邻层的差异更小，数值动态范围和量化误差更重要。
- 层数 $S$ 与 $\sigma_0$ 决定一个 octave 内的尺度采样密度。尺度层数增加并不自动增加空间分辨率，空间重采样会丢失或混叠高频。
- 核截断半径控制计算量与 Gaussian 近似误差。过短截断改变零频和峰值响应，也改变边界影响范围。
- 边界模式控制图像边缘的 Gaussian 延拓。周期边界适合频域和闭环分析，复制/镜像常用于减少边缘偏暗，零边界会制造人工梯度。
- 输入若在编码颜色空间，DoG 响应是该空间的线性滤波结果；不能直接把数值解释为线性光亮度差异，除非先明确颜色空间。
- 若 DoG 用于特征检测，还应记录空间差分、尺度层邻域、响应符号和是否需要尺度归一化。这些属于检测器模型，不是 DoG 变换的核心定义。

## 7. 复杂度与数值问题

设图像有 $HW$ 个像素，Gaussian 核的一维支撑为 $L$。两个可分离 Gaussian 的直接代价为 $O(HW L)$；若两个尺度共享部分预滤波结果，可减少常数，但不同有效 $\sigma$ 的核不能无条件复用。空间存储通常只需两个模糊层和一个差分结果。若保存 $S$ 个尺度的完整图像，空间为 $O(SHW)$。

常见数值问题包括：

- 两个 Gaussian 核归一化不一致，使常数区域出现非零响应；
- 把卷积核翻转与相关滤波混用，导致核中心或尺度顺序错位；
- 截断核的有效 $\sigma$ 与名义 $\sigma$ 不一致；
- 8 位图像相减发生截断，或负响应被过早裁剪；
- 在奇数/偶数尺寸和高斯核中心不一致时，差分图出现半像素偏移；
- 对非周期边界直接使用频域卷积，产生环绕伪影；
- 把 DoG 的差分层当作无约束的 Laplacian 层，或在重采样后仍沿用同一上采样相位；
- 尺度栈中一层使用复制边界、另一层使用周期边界，导致跨层比较不再具有统一模型。

## 8. 历史来源与关系

Marr 与 Hildreth 在 1980 年的边缘检测工作中讨论了 Gaussian 平滑与 Laplacian 型响应之间的联系，DoG 后来成为近似 LoG 和构造尺度空间带通响应的常用方法。Lowe 在 SIFT 相关工作里使用 DoG 近似尺度归一化 LoG，并用尺度层上的局部极值形成特征候选；具体原始题录、版本和公式归一化仍待核验。

历史上“DoG”和“LoG”常被互相替代使用，但严格关系依赖于二维 Gaussian 的尺度导数、有限差分步长、符号和离散近似。DoG 也常被用于图像融合、纹理分析和带通增强，但这些应用会在 DoG 上继续增加掩码、统计模型或融合规则，不能把这些下游步骤写入 DoG 的定义。

## 9. 工程选型

| 约束 | 数学选择 | 工程含义 |
|---|---|---|
| 需要近似 LoG 或构造尺度带通 | 两个归一化 Gaussian 相减 | 参数简单，但 $k$ 和核截断决定近似质量 |
| 需要尺度空间极值 | 同一空间网格上的 DoG 层栈 | 要记录层间距、octave 边界和重采样 |
| 需要精确闭环的多尺度表示 | 显式的 Laplacian pyramid 或滤波器组 | DoG 不能替代上采样残差和顶部低频层 |
| 需要严格频域解释 | FFT 实现 Gaussian 与 DoG | 只能按周期边界得到循环卷积 |
| 大图像和多个尺度 | 可分离卷积、共享预滤波或快速近似 | 内存、边界和尺度参数一致性优先 |

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 常数图像出现非零响应 | 核未归一化、边界扩展不一致或整数截断 | 对全 1 图检查 DoG 内点与边界 |
| 频带峰位置与公式不符 | 把像素标准差与物理标准差混用，或核被截断 | 输入已知空间频率的正弦，测量频域峰值 |
| 斑点响应上下不对称 | DoG 顺序取反或用了非对称阈值 | 对亮斑和暗斑比较完整 signed response |
| 图像平移一像素后层极值跳变 | 空间抽取、核相位或尺度层重采样 | 构造周期脉冲并逐像素平移 |
| 边缘附近出现强伪结构 | 零边界或插值端点处理 | 比较复制、镜像、周期与零边界 |
| 金字塔闭环失败 | 把 DoG 层直接当作 $L_\ell$ 且缺少上采样粗层 | 检查是否计算 $G_\ell-\mathcal U(G_{\ell+1})$ |
| 多尺度分布出现空洞 | 层间距过大、octave 重组错误或核支撑不足 | 扫描 $S$ 并检查相邻 DoG 的频率响应覆盖 |

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 前序 | Gaussian 滤波与尺度空间 | DoG 由两个 Gaussian 平滑层相减得到 |
| 同章 | Gaussian pyramid | 提供有限尺度的低通层和抽取网格 |
| 同章 | Laplacian pyramid | 都使用 Gaussian 差式直觉，但残差、上采样和闭环定义不同 |
| 同章 | DWT | 都可形成多尺度细节；DWT 依赖明确的分析/合成滤波器组 |
| 后续 | SIFT 与尺度空间特征检测 | 在 DoG 响应上增加极值、定位和描述子 |
| 后续 | 带通增强与图像融合 | 在 DoG 响应上增加阈值、掩码或融合规则 |
