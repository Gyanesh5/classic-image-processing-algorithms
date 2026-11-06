---
id: 01-09
title: 超采样抗锯齿
chapter: "01"
family:
  - 采样理论
  - 抗锯齿
  - 像素面积积分
status: 复核
first_published: 1970s（具体归属待核验）
source: 计算机图形学与数字图像重采样中的 supersampling / antialiasing 来源待核验
implementations:
  - 规则/抖动子像素采样
  - 累积缓冲与多重采样抗锯齿
  - 解析覆盖率与面积平均
---

# 超采样抗锯齿

> 超采样在目标像素覆盖区域内取多于一个空间样本，再按像素滤波核合成。它抑制的是采样和重建中的混叠，不是无条件恢复原场景；若输入已经是离散低分辨率图，必须先明确对哪个连续重建信号进行积分。

## 1. 问题与假设

目标是计算规则目标网格上的像素值 $\mathbf J$。理想模型把像素视为有限区域的滤波积分：

$$
J_{\mathbf n,c}
=
\frac{
\displaystyle\int_{\mathcal P_{\mathbf n}}
h_{\mathbf n}(\mathbf x)
I_c(\mathbf x)
\,d\mathbf x
}{
\displaystyle\int_{\mathcal P_{\mathbf n}}
h_{\mathbf n}(\mathbf x)
\,d\mathbf x
},
$$

其中 $\mathcal P_{\mathbf n}$ 是目标像素区域，$h_{\mathbf n}$ 是像素滤波核，$I_c$ 可以是连续光强场、解析几何覆盖或由离散源图像重建出的连续信号。

本卡的假设是：

- 目标像素有明确边界和滤波核；不能用“多取几个点”替代对采样位置和权重的定义。
- 若 $I_c$ 可从解析几何或更高精度场景求值，超采样增加的是对连续积分的观测。
- 若只有源离散图像，超采样先在一个声明的重建模型上求值；它不增加源图像中不存在的信息。
- 抗锯齿需要前置低通或面积积分；没有任何低通的点采样仍会发生混叠。
- 多通道合成在线性光与正确 alpha 规则下进行；标签和索引数值一般不按面积平均。
- 输出仍是离散像素，积分或平均后还要经过量化、显示编码和颜色管理。

本卡与 [Lanczos](01-06-lanczos-interpolation.md)、[NEDI](01-07-nedi-edge-directed-interpolation.md) 和 [DCCI](01-08-dcci-directional-interpolation.md) 共用源/目标网格与缩放比定义，但把目标值从单点核插值改写为像素区域积分。

## 2. 数学定义

### 2.1 统一坐标与目标像素单元

源像素中心为：

$$
\mathbf X_{\mathbf m}
=
\mathbf o_s
+
\begin{bmatrix}
m_1\Delta_{s1}\\
m_2\Delta_{s2}
\end{bmatrix},
$$

目标像素中心为：

$$
\mathbf Y_{\mathbf n}
=
\mathbf o_t
+
\begin{bmatrix}
n_1\Delta_{t1}\\
n_2\Delta_{t2}
\end{bmatrix}.
$$

设 $T$ 把源连续坐标映射到目标连续坐标。目标索引坐标 $\boldsymbol\eta$ 定义为：

$$
\mathbf x
=
\mathbf o_t
+
\begin{bmatrix}
\eta_1\Delta_{t1}\\
\eta_2\Delta_{t2}
\end{bmatrix},
\qquad
\mathbf q
=
T^{-1}(\mathbf x),
\qquad
u_i
=
\frac{q_i-o_{s,i}}{\Delta_{si}}.
$$

目标像素单元是：

$$
\mathcal P_{\mathbf n}
=
\left[n_1-\frac12,n_1+\frac12\right)
\times
\left[n_2-\frac12,n_2+\frac12\right)
$$

在目标索引坐标中的表示。源像素单元同样为：

$$
C_{\mathbf m}
=
\left[m_1-\frac12,m_1+\frac12\right)
\times
\left[m_2-\frac12,m_2+\frac12\right).
$$

面积保持矩形缩放的像素中心映射仍为：

$$
u_i
=
(n_i+0.5)r_i-0.5+b_i,
\qquad
r_i=\frac{\Delta_{ti}}{\Delta_{si}},
$$

其中 $r_i>1$ 表示降采样，$r_i<1$ 表示升采样。目标像素积分的原始求积域是**目标像素索引域** $\mathcal P_{\mathbf n}$。记目标到源映射为
$\Phi=T^{-1}$，其 Jacobian 为 $J=D\Phi$。若把同一个积分改写到源索引域，则使用：

$$
\int_{\mathcal P_{\mathbf n}}F(\boldsymbol\eta)\,d\boldsymbol\eta
=
\int_{\Phi(\mathcal P_{\mathbf n})}
F(\Phi^{-1}(\mathbf u))
\left|\det J^{-1}(\mathbf u)\right|
\,d\mathbf u.
$$

这里 $J^{-1}=D\Phi^{-1}$ 是源到目标的微分，$\left|\det J^{-1}\right|$ 是源域单位面积对应的目标面积。均匀目标像素域上的盒式子样本权重保持 $1/M$；该 Jacobian 只在把样本面积定义到源域时进入。

### 2.2 规则超采样

设目标索引坐标中一维次数为 $s$，二维规则子样本位置可写为：

$$
\boldsymbol\eta_{\mathbf n,\mathbf j}
=
\mathbf n
+
\begin{bmatrix}
(j_1+0.5)/s-0.5\\
(j_2+0.5)/s-0.5
\end{bmatrix},
\qquad
j_i=0,\ldots,s-1.
$$

样本数 $M=s_1s_2$。在目标像素域中，每个规则子单元的面积（求积测度）为
$a_{\mathbf j}=1/M$。一般求积公式写为：

$$
\widehat J_{\mathbf n,c}
=
\frac{
\displaystyle\sum_{\mathbf j}
a_{\mathbf j}h_{\mathbf n}(\boldsymbol\eta_{\mathbf n,\mathbf j})
I_c(\mathbf x(\boldsymbol\eta_{\mathbf n,\mathbf j}))
}{
\displaystyle\sum_{\mathbf j}
a_{\mathbf j}h_{\mathbf n}(\boldsymbol\eta_{\mathbf n,\mathbf j})
}.
$$

令归一化求积权重：

$$
\omega_{\mathbf n,\mathbf j}
=
\frac{
a_{\mathbf j}h_{\mathbf n}(\boldsymbol\eta_{\mathbf n,\mathbf j})
}{
\displaystyle\sum_{\mathbf l}
a_{\mathbf l}h_{\mathbf n}(\boldsymbol\eta_{\mathbf n,\mathbf l})
},
\qquad
\sum_{\mathbf j}\omega_{\mathbf n,\mathbf j}=1.
$$

若 $h_{\mathbf n}$ 是目标像素盒式滤波且子样本在 $\mathcal P_{\mathbf n}$ 上均匀，则 $h_{\mathbf n}=1$、$a_{\mathbf j}=1/M$，直接得到：

$$
\widehat J_{\mathbf n,c}
=
\frac1M
\sum_{\mathbf j}
I_c
\left(
\mathbf x_{\mathbf n,\mathbf j}
\right).
$$

这里**不乘** $|\det J^{-1}|$，因为积分变量已经是目标像素面积。若实现改在源索引域划分求积单元，则源域单元面积 $A_{\mathbf q}$ 对应的目标测度权重应为

$$
\widetilde a_{\mathbf q}
=
A_{\mathbf q}
\left|\det J^{-1}(\mathbf u_{\mathbf q})\right|,
$$

再连同 $h_{\mathbf n}(T(\mathbf u_{\mathbf q}))$ 归一化。两种写法只有在采样位置和求积权重正确对应时才近似同一个连续积分。

### 2.3 抖动与分层采样

对每个子像素单元加入抖动：

$$
\boldsymbol\eta_{\mathbf n,\mathbf j}^{(\xi)}
=
\mathbf n
+
\begin{bmatrix}
(j_1+\xi_{1,\mathbf n,\mathbf j})/s-0.5\\
(j_2+\xi_{2,\mathbf n,\mathbf j})/s-0.5
\end{bmatrix},
$$

其中 $\xi_i\sim\mathcal U[0,1)$ 独立或按固定低差异序列生成。抖动把规则重复纹理转为噪声，仍需声明随机种子、采样序列和是否对视频逐帧变化。分层采样保证每个子单元恰有一个样本，通常比纯随机采样降低估计方差。

### 2.4 由离散源图像重建后超采样

若连续场来自源离散图：

$$
\widetilde I_c(\mathbf x)
=
\sum_{\mathbf m}
I_{\mathbf m,c}
k
\left(
\mathbf u(\mathbf x)-\mathbf m
\right),
$$

则超采样估计为：

$$
\widehat J_{\mathbf n,c}
=
\sum_{\mathbf j}\omega_{\mathbf n,\mathbf j}
\sum_{\mathbf m}
I_{\mathbf m,c}
k
\left(
\mathbf u_{\mathbf n,\mathbf j}-\mathbf m
\right).
$$

交换有限求和得到等效二维权重：

$$
\widehat J_{\mathbf n,c}
=
\sum_{\mathbf m}
I_{\mathbf m,c}
\left[
\sum_{\mathbf j}
\omega_{\mathbf n,\mathbf j}
k
\left(
\mathbf u_{\mathbf n,\mathbf j}-\mathbf m
\right)
\right].
$$

因此“先在重建信号上取子样本，再平均”可合并为一个目标位置相关的有效核。若不做这个合并，也必须保存源重建核 $k$ 和子样本权重，不能把超采样误写成已经具备抗混叠的低通。

### 2.5 解析覆盖与 alpha

对分段常值几何，定义每个子像素样本的覆盖指示：

$$
a_{\mathbf n,\mathbf j}
=
\begin{cases}
1, & \text{子样本落在前景},\\
0, & \text{子样本落在背景}.
\end{cases}
$$

覆盖率估计为 $\widehat\alpha_{\mathbf n}=\sum_{\mathbf j}\omega_{\mathbf n,\mathbf j}a_{\mathbf n,\mathbf j}$。颜色应按预乘形式合成：

$$
\widehat{\mathbf C}_{\mathbf n}
=
\frac{
\displaystyle\sum_{\mathbf j}
\omega_{\mathbf n,\mathbf j}
a_{\mathbf n,\mathbf j}
\mathbf c_{\mathbf j}
}{
\displaystyle\sum_{\mathbf j}
\omega_{\mathbf n,\mathbf j}
a_{\mathbf n,\mathbf j}
},
\qquad
\widehat{\mathbf C}^{\mathrm{premul}}_{\mathbf n}
=
\widehat\alpha_{\mathbf n}
\widehat{\mathbf C}_{\mathbf n}.
$$

当 $\widehat\alpha_{\mathbf n}=0$ 时，颜色无定义，应直接输出透明或使用声明的背景规则。

## 3. 核心推导

连续像素积分是对目标单元内所有位置加权平均。单点采样是它的零阶求积：

$$
J_{\mathbf n}
\approx
I(\mathbf x_{\mathbf n}),
$$

只使用一个位置，无法看见单元内部的高频变化。规则 $s_1\times s_2$ 求积把单元分成更小区域，在每个子区域取代表点，从而近似面积平均。超采样通过更密的离散网格降低积分误差，并用平均或滤波权重实现低通。

对一维 $C^2$ 函数 $g$，中点规则的局部积分误差量级为：

$$
\left|
\frac1s\sum_{j=0}^{s-1}
g\left(\frac{j+0.5}{s}\right)
-
\int_0^1g(t)\,dt
\right|
=
O(s^{-2}),
$$

在二阶导数有界时成立。边界或覆盖函数不连续时，平滑误差阶不再自动成立；覆盖率误差取决于边缘穿过单元的位置，分层抖动通常只能给出统计意义下的改善。

若对平方可积函数使用 $M$ 个独立同分布随机样本，估计量：

$$
\widehat J_M
=
\frac1M\sum_{m=1}^{M}g(\mathbf x_m)
$$

的方差为：

$$
\operatorname{Var}(\widehat J_M)
=
\frac{\operatorname{Var}(g)}
{M}.
$$

分层采样降低有效方差，但不保证每次实现都优于规则网格。低差异序列可改善高维覆盖，也会带入相关结构。

在频域中，像素面积平均的冲激响应具有低通特征。若目标间距为源间距的 $r$ 倍，降采样的新 Nyquist 频率更小；面积积分或尺度匹配低通先削弱超出新 Nyquist 的能量，再抽取样本。省略这一步会让高频折叠到低频，形成摩尔纹和方向伪影。

对离散源图像执行超采样时，等效核为“源重建核与目标像素滤波”的复合：

$$
k_{\mathrm{eff},\mathbf n}(\mathbf x)
=
\int_{\mathcal P_{\mathbf n}}
h_{\mathbf n}(\mathbf y)
k
\left(
\mathbf u(\mathbf y)-\mathbf x
\right)d\mathbf y.
$$

复合核的通带决定抗混叠能力。即使增加子样本数，只要 $k$ 和 $h$ 的宽度没有覆盖尺度变化，混叠仍会存在。

## 4. 解的性质

超采样估计是若干连续场样本的线性加权。权重非负且和为 1 时，在盒式平均中输出保持在样本最小值和最大值之间。若像素滤波核或颜色重建核含负瓣，则不再有单调和范围保持保证。

增加 $M$ 只降低离散积分误差或随机方差，不会超过连续模型 $I_c$ 能表示的信息。对解析场景，理想覆盖率是最优目标；对已经离散化的源图，上限由源采样和重建核决定。

规则子样本可能在细周期纹理上产生新的周期性误差；抖动把这种确定性条纹转为较高频噪声，但会产生颗粒感。固定抖动图案可能在平移或视频中形成可见纹理，因此采样序列和邻域相关性必须检查。

盒式像素平均和缩放低通会平滑边缘。过度超采样结合宽滤波核会使细线和点光源变暗，这是面积平均的预期结果。要保留单像素亮点，需要区分“像素值积分”和“点采样显示”的目标。

颜色平均应在线性光中进行；在编码 RGB 上平均会改变混合亮度。alpha 未预乘会把透明像素背后未定义的颜色混入边缘。离散标签、对象 ID、深度不连续边界和索引不能用普通数值平均。

## 5. 离散算法

```text
Algorithm 1: 目标像素超采样
1. 声明源模型：解析连续场、几何覆盖或离散源图重建信号。
2. 定义源/目标中心、间距、几何映射、目标像素单元和像素滤波核。
3. 选择 s1,s2 与子样本位置；若抖动，固定随机种子或低差异序列。
4. 把每个目标子样本映射到连续坐标或源索引坐标，处理越界和有效区域。
5. 计算样本颜色、覆盖率、alpha 或滤波权重；必要时在线性光中预乘。
6. 按权重累加子样本，验证权重和及透明区域的未定义颜色。
7. 若源是离散图，记录重建核 k；也可预计算等效复合核。
8. 对目标像素做颜色编码、裁剪和量化，记录采样数、滤波和边界。
```

高分辨率累积缓冲可以看作一次生成所有目标子样本，再做下采样；直接逐目标像素求积则避免保存完整高分辨率图。两种实现只有在子样本位置、滤波核、边界和舍入顺序一致时才应得到相同结果。

## 6. 参数与尺度

- 子采样次数 $s_1,s_2$ 或总样本数 $M$：相对目标像素定义，不是相对源像素。
- 子样本图案：规则网格、旋转网格、分层抖动、低差异序列或解析面积。
- 像素滤波核 $h_{\mathbf n}$：盒式、帐篷、Gaussian 或重建核；决定抗混叠与模糊。
- 源重建核 $k$：仅当源为离散图像时出现，决定可访问的源带限范围。
- 缩放比 $r_i=\Delta_{ti}/\Delta_{si}$：决定目标 Nyquist 和低通宽度。
- 积分域：目标像素域均匀盒式求积固定用 $1/M$；只有改写为源域面积积分时才乘
  $|\det J^{-1}|$。
- 颜色与 alpha：处理域、预乘、背景和色域裁剪。
- 抖动序列与随机种子：决定噪声纹理和可复现性。

最大子样本数受目标基带和像素滤波控制。若 $s_i$ 增大但滤波核不变，估计更接近同一个积分，视觉结果不会无限改善；若滤波器仍包含超出目标 Nyquist 的能量，混叠也无法仅靠更密求积消除。

## 7. 复杂度与数值问题

设目标像素数为 $N_t$，每像素 $M$ 个样本，通道数为 $C$，每个样本平均访问 $L$ 个重建抽头。解析场路径约为：

$$
O(N_tMC),
$$

离散源重建路径约为：

$$
O(N_tMCL).
$$

可先由等效核合并部分计算，但核会随目标位置、尺度和边界改变，不能假定一个全局小核总是适用。

数值风险包括：

- 子样本相对像素边界偏移半个子单元，造成整体平移。
- 采样区域与目标像素定义不一致，覆盖率总和不为 1。
- 抖动序列在视频或图像拼接边界不连续，形成闪烁或接缝。
- 在源域求积时等权平均，遗漏 $|\det J^{-1}|$；或在目标像素域错误地重复乘 Jacobian。
- 在编码 RGB 上平均，或在未预乘 alpha 上混合透明边缘。
- 只用超采样解决降采样，却没有尺度匹配低通。
- 离散源重建核含负瓣，平均后仍有振铃和过冲。
- 中间量化过晚或过早，改变随机样本和权重结果。

GPU 累积缓冲可并行生成子样本，再用归约树平均；固定点归约应检查每级舍入偏置。解析覆盖率通常比高倍噪声估计更稳定，适合矩形、三角形或其他可求交几何。

## 8. 历史来源与关系

超采样、区域平均和抗锯齿在计算机图形学、电视信号处理和数字图像重采样中并行发展。候选清单把该条目放入 1970 年代语境，但具体首次提出、早期硬件实现和“supersampling”术语来源待核验。本卡不把某一图形 API 的多重采样模式当作算法唯一定义。

[重采样与插值](01-05-resampling-and-interpolation.md)讨论在目标位置用核取源样本；本卡讨论目标像素区域上的积分。当把面积积分离散成有限样本求和时，它与带尺度核卷积在数学上接近，但采样位置、滤波器宽度和求积误差不同。[Lanczos 插值](01-06-lanczos-interpolation.md)可用于重建源信号，却不自动提供目标面积低通。

[像素合并](01-24-pixel-binning.md)通常把传感器相邻像素做硬件或固定区域求和，改变读出样本数和噪声统计；超采样则可以在任意几何/颜色模型上取子样本。二者都可能表现为面积平均，但观测模型和数据来源不同。

## 9. 工程选型

| 约束 | 数学选择 | 主要代价 |
|---|---|---|
| 解析几何边缘需要高质量抗锯齿 | 分层抖动 + 覆盖率/面积估计 | 样本数和噪声纹理 |
| 固定硬件实时渲染 | MSAA/固定子样本图案 | 空间模式与着色频率限制 |
| 大幅图像缩小 | 尺度匹配低通/面积积分 | 模糊与支持变宽 |
| 只需通用高质量缩放 | 预滤波 Lanczos 或面积权重 | 振铃、访存与边界 |
| 透明边缘 | 线性光预乘 alpha 后平均 | 解预乘与色域裁剪 |
| 可解析形状 | 精确覆盖率 | 几何求交复杂 |
| 低差异或视频 | 固定序列、时域一致性约束 | 可能出现结构性纹理 |

选择实现时先问“连续信号从哪里来”。解析场景、传感器子像素、重建后的离散图像是三种不同输入，不能因为都叫 supersampling 就共享误差界。

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 缩小棋盘或细纹仍有摩尔纹 | 缺少尺度匹配低通或重建核过窄 | 扫描缩放比和滤波宽度，检查频谱 |
| 图像整体偏移 | 子样本网格相对像素边界错位 | 单像素脉冲与已知边缘位置 |
| 边缘有细颗粒噪声 | 抖动未充分分层或样本数过少 | 固定种子扫描 $M$ |
| 同一场景视频边缘闪烁 | 抖动图案逐帧不连续或几何亚像素变化 | 比较固定、周期与时域抖动 |
| 透明边缘发黑或发白 | 未预乘 alpha 或在编码域平均 | 黑/白背景透明边缘测试 |
| 细线变暗 | 盒式面积平均或滤波核过宽 | 一像素线扫描滤波核 |
| 提高子样本数后混叠仍在 | 源重建核未限带，问题不在求积密度 | 比较有无前置低通的等效核 |
| 结果随图像位置周期变化 | 规则子样本与纹理发生差拍 | 旋转周期纹理与低差异采样 |

诊断应保存子样本位置、权重、覆盖率、alpha 和中间线性光值。最小实验包括单像素、细线、阶跃、不同角度边缘、旋转棋盘、常值图和透明色块。

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 概念母页 | [采样、重建与混叠](../concepts/采样、重建与混叠.md) | 像素积分、Nyquist 和前置低通 |
| 前序 | [重采样与插值](01-05-resampling-and-interpolation.md) | 坐标、尺度比和重建核 |
| 同族 | [Lanczos 插值](01-06-lanczos-interpolation.md) | 带限源重建核 |
| 同族 | [NEDI](01-07-nedi-edge-directed-interpolation.md) | 单点边缘导向估计 |
| 同族 | [DCCI](01-08-dcci-directional-interpolation.md) | 方向立方重建 |
| 相关 | [像素合并](01-24-pixel-binning.md) | 固定区域面积求和 |
| 后续 | 几何变换与视频重采样 | 亚像素运动、时域抗锯齿 |
