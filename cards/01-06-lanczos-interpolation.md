---
id: 01-06
title: Lanczos 插值
chapter: "01"
family:
  - 重采样
  - 插值
  - 窗化 sinc 重建
status: 复核
first_published: 1970s（具体归属待核验）
source: Lanczos 窗化 sinc 的原始文献与图像重采样应用待核验
implementations:
  - OpenCV INTER_LANCZOS4
  - Pillow Image.Resampling.LANCZOS
  - ImageMagick Lanczos filter
---

# Lanczos 插值

> Lanczos 插值用有限窗截断 sinc 重建核。它改善带限信号的近似，却仍受输入采样、窗参数、边界和缩放尺度约束；“Lanczos-3”不是跨库完全相同的固定核。

## 1. 问题与假设

输入是定义在源规则网格上的离散图像 $\mathbf I$，输出是定义在目标网格上的离散图像 $\mathbf J$。目标像素位置由几何映射确定，Lanczos 核在目标位置周围取有限个源样本进行加权。

本卡的假设是：

- 输入样本可被某个连续带限信号近似，或至少希望在局部用窗化 sinc 做带限重建。
- 重采样是线性的、空间不变的形式；核参数和边界规则在整幅图上固定。
- 升采样只增加表示密度，不恢复采样前已经丢失或因混叠折叠的独立信息。
- 降采样必须先考虑尺度匹配的低通；把固定 Lanczos 插值核直接用于大幅缩小，不构成抗混叠保证。
- 多通道数值可以共享同一空间核，但处理所在颜色域和 alpha 预乘规则必须单独声明。

本卡与[重采样与插值](01-05-resampling-and-interpolation.md)共享坐标、尺度和面积权重约定。这里只替换一维基核，并补充 Lanczos 的窗半径、归一化和频响分析。

## 2. 数学定义

### 2.1 统一坐标与尺度

源像素中心写成：

$$
\mathbf X_{\mathbf m}
=
\mathbf o_s
+
\begin{bmatrix}
m_1\Delta_{s1}\\
m_2\Delta_{s2}
\end{bmatrix},
\qquad
\mathbf m\in\mathbb Z^2,
$$

目标像素中心写成：

$$
\mathbf Y_{\mathbf n}
=
\mathbf o_t
+
\begin{bmatrix}
n_1\Delta_{t1}\\
n_2\Delta_{t2}
\end{bmatrix},
\qquad
\mathbf n\in\mathbb Z^2.
$$

设 $T$ 把源连续坐标映射到目标连续坐标。目标样本对应的源连续位置和源索引坐标分别为：

$$
\mathbf q_{\mathbf n}
=
T^{-1}(\mathbf Y_{\mathbf n}),
\qquad
u_{\mathbf n,i}
=
\frac{q_{\mathbf n,i}-o_{s,i}}{\Delta_{si}},
\quad i=1,2.
$$

源像素在索引坐标中占据单元：

$$
C_{\mathbf m}
=
\left[m_1-\frac12,m_1+\frac12\right)
\times
\left[m_2-\frac12,m_2+\frac12\right).
$$

面积保持的矩形缩放常采用像素中心映射：

$$
u_i
=
(n_i+0.5)\frac{\Delta_{ti}}{\Delta_{si}}
-0.5+b_i,
\qquad
r_i=\frac{\Delta_{ti}}{\Delta_{si}},
$$

其中 $b_i$ 是额外亚像素平移，单位为源像素。若采用角点对齐、裁剪后换尺寸或“源样本落在目标子网格上”的约定，必须改写映射，不能与上式混用。

### 2.2 一维 Lanczos 核

令：

$$
\operatorname{sinc}(t)
=
\begin{cases}
\dfrac{\sin(\pi t)}{\pi t}, & t\neq 0,\\
1, & t=0.
\end{cases}
$$

窗参数 $a\in\mathbb N$、$a\geq2$ 的 Lanczos 核为：

$$
\lambda_a(t)
=
\begin{cases}
\operatorname{sinc}(t)\operatorname{sinc}(t/a),
& |t|<a,\\
0,
& |t|\geq a.
\end{cases}
$$

它满足整数节点插值条件：

$$
\lambda_a(0)=1,
\qquad
\lambda_a(k)=0,
\quad k\in\mathbb Z\setminus\{0\}.
$$

二维可分离核为：

$$
k_a(\mathbf x)
=
\lambda_a(x_1)\lambda_a(x_2).
$$

### 2.3 升采样插值

当目标间距不小于源间距、或以升采样为主时，先定义离散查表权重：

$$
w_{\mathbf n,\mathbf m}^{(a)}
=
k_a(\mathbf u_{\mathbf n}-\mathbf m),
$$

$$
S_{\mathbf n}^{(a)}
=
\sum_{\mathbf m}
w_{\mathbf n,\mathbf m}^{(a)},
\qquad
\widetilde w_{\mathbf n,\mathbf m}^{(a)}
=
\frac{w_{\mathbf n,\mathbf m}^{(a)}}{S_{\mathbf n}^{(a)}}.
$$

输出写成：

$$
J_{\mathbf n,c}
=
\sum_{\mathbf m}
I_{\mathbf m,c}\,
\widetilde w_{\mathbf n,\mathbf m}^{(a)}.
$$

除以 $S_{\mathbf n}^{(a)}$ 是在有限窗、图像边界和离散相位下保持常值输入的必要规则。整数目标位置落入源节点时，若支持完整，则 $S=1$，除以总和不会改变节点值。某些实现直接使用未归一化核；只有当其离散权重和被证明为 1 时才与上式相同。

### 2.4 降采样的尺度匹配核

把每个源像素视为代表值 $I_{\mathbf m,c}$。对目标间距比 $r_i=\Delta_{ti}/\Delta_{si}>1$，定义尺度匹配的一维核：

$$
\kappa_{a,r_i}(x)
=
\frac{1}{r_i}
\lambda_a
\left(
\frac{x}{r_i}
\right).
$$

在 $a>0$、$r_i>0$ 时：

$$
\int_{\mathbb R}
\lambda_a(x)\,dx=a,
\qquad
\int_{\mathbb R}
\kappa_{a,r_i}(x)\,dx=a.
$$

二维尺度核为：

$$
k_{a,\mathbf r}(\mathbf x)
=
\kappa_{a,r_1}(x_1)\kappa_{a,r_2}(x_2).
$$

对源像素单元做积分得到权重：

$$
W_{\mathbf r,\mathbf n,\mathbf m}
=
\int_{C_{\mathbf m}}
k_{a,\mathbf r}
\left(
\mathbf u_{\mathbf n}-\mathbf x
\right)
\,d\mathbf x,
$$

再按实际有效权重归一化：

$$
\widetilde W_{\mathbf r,\mathbf n,\mathbf m}
=
\frac{W_{\mathbf r,\mathbf n,\mathbf m}}
{\sum_{\mathbf l}W_{\mathbf r,\mathbf n,\mathbf l}}.
$$

工程中常用中心点求积：

$$
\widehat W_{\mathbf r,\mathbf n,\mathbf m}
=
k_{a,\mathbf r}
\left(
\mathbf u_{\mathbf n}-\mathbf m
\right),
$$

它也应对实际所选样本重新归一化。面积因子已包含在 $k_{a,\mathbf r}$ 中，归一化后不得再乘除 $r_1r_2$。区域积分、中心点采样和归一化顺序必须与[重采样与插值](01-05-resampling-and-interpolation.md)的记录一致。

### 2.5 连续核、整数节点与小数相位的频响

Lanczos 文献和实现里常出现三个不同的“频响”，不能混写。

第一是连续核 Fourier 变换：

$$
\widehat\lambda_a^{\mathrm c}(f)
=
\int_{\mathbb R}
\lambda_a(t)e^{-j2\pi ft}\,dt,
$$

其中 $f$ 是周期/源像素。它描述无限支撑连续核的带限近似，是选择窗参数 $a$ 的连续模型。

第二是整数节点序列的离散时间 Fourier 变换 (DTFT)。由插值条件：

$$
\lambda_a[0]=1,
\qquad
\lambda_a[k]=0,
\quad
k\in\mathbb Z\setminus\{0\},
$$

得到：

$$
H_{\mathrm{node}}(f)
=
\sum_{k\in\mathbb Z}
\lambda_a[k]e^{-j2\pi fk}
=
1.
$$

所以“整数节点核”的实际离散响应是单位脉冲，不是连续核 Fourier 响应。这个恒等只在目标恰好落在源节点时成立，不能解释亚像素插值的频响。

第三是小数相位的实际离散核。若一维目标坐标为
$u_n=n+\theta$，$\theta\in[0,1)$，取

$$
h_\theta[\ell]
=
\lambda_a(\ell+\theta),
\qquad
\ell\in\mathbb Z,
$$

则：

$$
J[n]
=
\sum_{\ell}
h_\theta[\ell]I[n-\ell].
$$

其 DTFT 为：

$$
H_\theta(f)
=
\sum_{\ell\in\mathbb Z}
\lambda_a(\ell+\theta)e^{-j2\pi f\ell}.
$$

$\theta=0$ 时 $H_0(f)=1$；$\theta\neq0$ 时才出现实际插值低通、相位和旁瓣。二维可分离插值应分别使用两个方向的相位核，而不是把连续核 Fourier 响应直接当作像素离散滤波器的响应。

降采样的实际频响也必须基于真实离散权重。对选定的目标相位 $\theta$，把前节积分或点采样权重归一化为

$$
h_{r,\theta}^{\mathrm{ds}}[\ell]
=
\frac{
W_{r,\theta}[\ell]
}{
\displaystyle\sum_mW_{r,\theta}[m]
},
$$

$$
H_{r,\theta}^{\mathrm{ds}}(f)
=
\sum_{\ell\in\mathbb Z}
h_{r,\theta}^{\mathrm{ds}}[\ell]
e^{-j2\pi f\ell}.
$$

当 $r$ 为有理数时，目标相位 $\theta_n$ 随 $n$ 周期变化，可用多相滤波器描述；当 $r$ 为无理数时，相位集合一般不具有短周期。连续尺度核的 Fourier 响应只能作为设计近似，不能替代这些实际离散权重的频响、通带和混叠分析。

## 3. 核心推导

理想带限重建为：

$$
I(x)
=
\sum_{m\in\mathbb Z}
I[m]\operatorname{sinc}(x-m).
$$

它在整数节点上插值，但无限支撑且频域具有理想截止。直接截断 sinc 会在截断点产生不连续，也会降低频响质量。Lanczos 用同中心 sinc 构造平滑窗：

$$
\lambda_a(t)
=
\operatorname{sinc}(t)
\underbrace{\operatorname{sinc}(t/a)}_{w(t)},
\qquad
|t|<a.
$$

窗在 $t=\pm a$ 处为零，核在支撑边界平滑落到零；窗的中心值为 1，所以节点插值条件保留。窗的 Fourier 变换与 ideal sinc 的矩形频谱卷积，使理想锐截止变成有限过渡带，同时产生旁瓣和负瓣。

二维可分离核的**连续** Fourier 响应是：

$$
\widehat k_a(\boldsymbol f)
=
\widehat\lambda_a(f_1)
\widehat\lambda_a(f_2).
$$

因此行列方向的截止、旁瓣和相位误差可分别分析，但最终二维振铃是两者的组合，不应只看一维图。

降采样时，目标 Nyquist 频率是源采样频率的 $1/(2r_i)$。连续模型可把核写成：

$$
\kappa_{a,r}(x)
=
\frac1r\,
\frac{\lambda_a(x/r)}{a}
$$

其连续 Fourier 响应被压缩为：

$$
\widehat\kappa_{a,r}(f)
=
\frac1a
\widehat\lambda_a(rf).
$$

当 $r>1$ 时，原始基带被压窄，更多高频被低通衰减。这是连续尺度匹配的设计含义；实际实现的抗混叠还要用 $\widetilde W_{\mathbf r,\mathbf n,\mathbf m}$ 等真实离散权重计算 $H_{r,\theta}^{\mathrm{ds}}$。仅把 $a$ 从 3 调到 4 不会自动获得正确的降采样带宽。

将目标样本视为源像素单元的加权积分，而不是源中心的简单点值，可得到与像素孔径一致的离散模型。若 $I_{\mathbf m}$ 已是由孔径积分得到的代表值，直接在其上施加中心点核会再次平滑；是否需要额外孔径项取决于输入值的定义。无论采用哪条路径，实际频响都由最终归一化权重的 DTFT 决定。

## 4. 解的性质

对完整无限网格，Lanczos 核满足节点插值条件。有限图和任意边界下，原始权重和不一定等于 1，因此归一化后的算子通常才保持常值输入。归一化会在边界附近改变有效核，并使平移等变性只在内部或无边界理想情形成立。

升采样时，Lanczos 输出是源样本的线性组合。负瓣允许结果超出局部输入极值，阶跃边缘附近会产生明暗过冲。该过冲是重建核的确定性响应，不是新观测到的高频细节。

降采样时，若使用尺度匹配核并正确积分、归一化，常数图像可保持不变；核的通带变窄会减少混叠，但同时损失接近新 Nyquist 的细节。扩大窗参数 $a$ 通常使频响更接近理想低通，也增加负瓣、过冲和计算成本。

颜色通道分别插值时，每个通道都经过同一空间核；若通道值不是线性光，结果不能解释为物理光强的带限重建。若 alpha 未预乘，透明边缘会出现黑边、白边或颜色渗漏。离散标签、索引和深度跳变一般不适合用具有负瓣的核。

## 5. 离散算法

```text
Algorithm 1: 可分离 Lanczos 重采样
1. 声明源/目标中心、间距、几何映射、颜色空间和边界规则。
2. 选择 a、升采样插值路径或降采样尺度核 k_{a,r}。
3. 对每个目标坐标计算 u_n，确定每轴候选源索引范围。
4. 升采样时计算 lambda_a(u_n-m)，对实际权重求和并归一化。
5. 降采样时按源像素单元积分 k_{a,r}，或用中心点求积，
   再按实际有效权重另行归一化。
6. 先沿第一轴做一维加权和，再沿第二轴处理；保留浮点中间值。
7. 对常值图、脉冲和阶跃检查权重和、峰值位置与过冲。
8. 在目标颜色空间允许处裁剪、舍入和编码，输出 J。
```

每轴候选数取决于 $a$：升采样通常最多 $2a$ 个源节点。降采样时，连续尺度核在**源索引坐标**中的支撑宽度约为 $2ar_i$；换算到目标索引坐标才约为 $2a$。再考虑源像素单元与核支撑的重叠，实际源单元数还依赖积分方式和边界。实现常用固定上界加有效掩码，不能把支持宽度错误写成固定 4 个样本。

## 6. 参数与尺度

- 窗参数 $a$：常取 2、3、4，决定截断 sinc 的支撑和频响。它没有跨库统一的默认值。
- 权重路径：升采样查表核、降采样尺度核、区域积分或点采样归一化。
- 缩放比 $r_i$：目标与源像素间距之比；$r_i>1$ 表示降采样，$r_i<1$ 表示升采样。
- 降采样核支持：源索引宽度约 $2ar_i$，目标索引宽度约 $2a$。
- 坐标原点与映射：像素中心、角点、裁剪尺寸、亚像素平移及库的坐标约定。
- 边界模式：复制、镜像、周期、常量或裁剪有效区域。
- 颜色与 alpha 规则：线性光/编码域、逐通道/联合处理、是否预乘。
- 输出规则：浮点保留、裁剪、位深和舍入。

$a$ 是核的窗半径，不是图像空间模糊半径。在放大图中 $a$ 个源像素对应的物理距离不变，但在输出像素中覆盖更多像素；在降采样中，尺度核支持按 $r_i$ 扩展。若希望不同分辨率下保持同一相对结构尺度，必须区分固定源像素半径与固定物理尺度两种目标。

## 7. 复杂度与数值问题

设输出像素数为 $N_t=H_tW_t$、通道数为 $C$，每轴平均非零权重数为 $L_i$。直接二维计算为：

$$
O(N_tC L_1L_2),
$$

可分离计算通常为：

$$
O(N_tC(L_1+L_2)).
$$

二维可分离实现需要一维中间缓存；不规则映射会增加随机访存，分块处理可改善缓存。

数值风险包括：

- 未归一化离散窗在常值图上产生亮暗条带。
- 降采样误用升采样核，尺度因子重复乘除或完全遗漏。
- 把连续核 Fourier 响应误当成实际像素权重 DTFT，忽略小数相位、积分权重和边界归一化。
- 负瓣导致中间值超出输入范围，过早裁剪破坏线性组合。
- 三角函数参数使用角度而非弧度，或把归一化坐标误作像素距离。
- 半像素约定错误，使输出整体偏移。
- 固定点精度不足，在窗值接近零时产生截断偏置。
- 透明边缘未预乘 alpha，颜色和覆盖度被错误混合。

随着 $a$ 增大，核更宽，边界截断与有限精度的影响也更明显。输出应在算法的定义域中分析；显示编码范围为 $[0,1]$ 不代表物理场景辐射也只能取这一区间。

## 8. 历史来源与关系

Lanczos 窗化 sinc 与 Lanczos 在数值逼近和信号处理中的工作相关，具体原始文献、首次图像重采样采用以及“Lanczos-2/3/4”的命名历史待核验。候选清单把数字图像应用放入 1970 年代语境，不应当据此推断某一种系数表是唯一标准。

[重采样与插值](01-05-resampling-and-interpolation.md)中的最近邻、双线性与 Keys 三次核提供局部核基线。Lanczos 保留 sinc 的零点与插值条件，用有限窗换取更集中的频响；代价是更宽支持和更明显的负瓣。B-spline 重建采用另一类非插值基函数和预滤波，不能仅按“高阶插值”名称视为同一核。

在几何变换、纹理映射和图像缩放的工程历史中，Lanczos 常作为高质量但较慢的选择。抗锯齿缩放还需要尺度低通或区域积分；[超采样抗锯齿](01-09-supersampling-antialiasing.md)从目标像素面积采样角度处理同一问题。

## 9. 工程选型

| 约束 | 数学选择 | 主要代价 |
|---|---|---|
| 升采样要较强频带保留 | Lanczos-2/3 升采样核 + 权重归一化 | 过冲、振铃和更多访存 |
| 大幅降采样要减轻混叠 | 尺度匹配 Lanczos + 面积权重 | 通带变窄、支持变宽 |
| 需要可预测且无负瓣 | 双线性或面积平均 | 高频衰减和模糊 |
| 需要标签保持 | 最近邻或保标签规则 | 块状边界 |
| 大图 GPU 处理 | 预计算相位权重、可分离 pass | 边界与定点精度 |
| 透明图像 | 线性光、预乘 alpha 后重采样 | 解码编码和额外缓冲 |

选择 Lanczos 时必须同时记录 $a$、坐标映射、降采样预滤波和边界。只比较名为 `LANCZOS` 的库参数，无法判断它们是否使用同一核、同一支持或同一归一化。

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 阶跃边缘出现多圈亮暗环 | 负瓣与有限窗造成振铃 | 一维阶跃扫描 $a$，打印核权重 |
| 常数图边界变亮或变暗 | 有效权重未归一化或边界重复计权 | 输入常值图，检查边缘输出 |
| 缩小后细纹仍出现摩尔纹 | 使用固定插值核而非尺度低通 | 棋盘和正弦条纹比较多种 $r$ |
| 图像整体偏移半像素 | 像素中心映射错误 | 单像素脉冲，比较质心与峰值 |
| 同样的 Lanczos 结果不同 | 库的 $a$、相位、边界或预滤波不同 | 导出冲动响应和归一化权重 |
| 彩色边缘出现暗晕 | 未预乘 alpha 或在编码域混合 | 黑/白透明边缘与预乘基线比较 |
| 中间值过早纯黑或纯白 | 在一次 pass 后裁剪 | 关闭中间裁剪后比较最终结果 |

最小实验应覆盖常数图、脉冲、阶跃、正弦条纹、棋盘和随机相位映射。自然图像上的锐度偏好不能替代频响和边界诊断。

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 概念母页 | [采样、重建与混叠](../concepts/采样、重建与混叠.md) | 带限重建、Nyquist 与前置低通 |
| 前序 | [重采样与插值](01-05-resampling-and-interpolation.md) | 坐标、面积权重和局部核框架 |
| 同族 | Keys 三次卷积 | 有限支撑、负瓣与可分离实现 |
| 同族 | B-spline 重采样 | 非插值基函数与预滤波 |
| 后序 | [NEDI 边缘导向插值](01-07-nedi-edge-directed-interpolation.md) | 用局部数据模型替代固定核 |
| 后序 | [DCCI 型方向立方插值](01-08-dcci-directional-interpolation.md) | 方向核选择与融合 |
| 相关 | [超采样抗锯齿](01-09-supersampling-antialiasing.md) | 目标像素面积积分与尺度低通 |
