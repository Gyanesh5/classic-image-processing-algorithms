---
id: "04-18"
title: Ridgelet 变换
chapter: "04"
family:
  - 方向脊状表示
  - Radon 投影分析
  - 连续冗余变换
status: 复核
first_published: 1998（Candès 博士论文；具体期刊/版本待核验）
source: Candès（1998）；Candès、Donoho 等相关工作待核验
implementations:
  - 自定义 Radon + 1D wavelet pipeline
  - Fourier slice ridgelet implementation
---

# Ridgelet 变换

> Ridgelet 在一个方向上做一维小波缩放，在垂直方向上保持常数。它天然适合描述直线型奇异结构，而不是同时在两个方向上局部化；弯曲边缘通常需要 Curvelet 等局部化方向表示。连续 Ridgelet 变换由 Radon 投影与一维小波变换组成，不是普通的二维小波。

相关页面：[第 04 章](../README.md)、[04-13 Curvelet](04-13-curvelet-transform.md)、[04-14 Shearlet](04-14-shearlet-transform.md)、[采样、重建与混叠](../concepts/采样、重建与混叠.md)。

## 1. 问题与假设

二维图像中的理想直线边缘在空间域沿一条线延伸，在 Radon 投影中会集中到某个角度和一个投影位置。Ridgelet 把一维小波放在这些投影线上，用小波尺度描述沿法向的突变，用方向角描述直线的朝向。

本卡采用连续二维全平面模型：

- 输入 $f:\mathbb{R}^2\to\mathbb{R}$ 为单通道标量图像；彩色图像默认逐通道分析或另设向量模型。
- Radon 投影覆盖足够的方向角；若只取离散角度，必须说明角度采样和插值。
- 一维母小波 $\psi$ 满足小波可容许条件，并为投影提供尺度参数 $a>0$ 和平移 $b\in\mathbb{R}$。
- 有限图像通常把区域外视为零，或采用其他明确的边界扩展；边界选择会改变投影值。
- 连续重建和离散重建不是同一件事。有限角度、有限投影长度、像素插值和离散小波都会引入缺失信息和近似误差。

Ridgelet 的空间支撑沿投影方向无限延伸，这是它与 Curvelet、Shearlet 等局部化各向异性原子的重要区别。实际数字实现常用有限窗口、局部块或有限 Radon 网格，这时它已经带有额外局部化，不能无条件等同于连续全局 Ridgelet。

## 2. 数学定义

令方向单位向量：

$$
\mathbf e_\theta
=
\begin{bmatrix}
\cos\theta\\
\sin\theta
\end{bmatrix},
\qquad
\mathbf e_\theta^\perp
=
\begin{bmatrix}
-\sin\theta\\
\cos\theta
\end{bmatrix},
$$

其中 $\theta\in[0,2\pi)$ 是法向角，脊方向为 $\theta+\pi/2$。二维 Radon 变换定义为：

$$
\mathcal R f(\theta,t)
=
\int_{-\infty}^{\infty}
f\left(
t\mathbf e_\theta+s\mathbf e_\theta^\perp
\right)
\,ds,
$$

其中 $t\in\mathbb{R}$ 是投影位置，$s$ 是沿脊方向 $\mathbf e_\theta^\perp$ 的积分变量。$\mathcal R f(\theta,t)$ 是沿脊方向的线积分。

一维母小波的尺度和平移写成：

$$
\psi_{a,b}(t)
=
\frac1{\sqrt a}
\psi\left(\frac{t-b}{a}\right),
$$

其中 $a>0$ 是尺度，$b\in\mathbb{R}$ 是平移。对应的二维 ridgelet 可形式上写成：

$$
\psi_{a,b,\theta}(\mathbf x)
=
\frac1{\sqrt a}
\psi\left(
\frac{\mathbf x\cdot\mathbf e_\theta-b}{a}
\right),
$$

其中 $\mathbf x\cdot\mathbf e_\theta=t$。该函数在垂直于 $\mathbf e_\theta$ 的方向上不衰减，因此在普通 $L^2(\mathbb{R}^2)$ 意义下不是常规有限能量函数；连续 ridgelet 分析应在分布或允许的线积分/可容许框架意义下理解。

Ridgelet 系数定义为投影的一维小波变换：

$$
\mathcal R_f(a,b,\theta)
=
\int_{-\infty}^{\infty}
\mathcal R f(\theta,t)
\frac1{\sqrt a}
\overline{
\psi\left(\frac{t-b}{a}\right)
}
\,dt.
$$

这里 $\overline{\cdot}$ 是复共轭；若 $\psi$ 为实小波，复共轭可以省略。该式与二维 ridgelet 内积在合适的分布定义下对应。

若需要连续逆变换，一维小波必须满足可容许条件：

$$
C_\psi
=
\int_0^\infty
\frac{
|\widehat\psi(\xi)|^2
}{
\xi
}
\,d\xi
< \infty,
$$

并假定负频率部分按相应约定处理，$\widehat\psi$ 是 $\psi$ 的一维 Fourier 变换。对每个固定角度，先用一维小波逆变换恢复投影，记重建投影为 $\widetilde{\mathcal R f}$：

$$
\widetilde{\mathcal R f}(\theta,t)
=
\frac1{C_\psi}
\int_0^\infty
\int_{-\infty}^{\infty}
\mathcal R_f(a,b,\theta)
\frac1{\sqrt a}
\psi\left(\frac{t-b}{a}\right)
\,db
\frac{da}{a^2},
$$

再做全角度 Radon 反投影或等价的滤波反投影，得到 $f$。这个分解说明 Ridgelet 的理论重建依赖小波可容许性和完整的 Radon 数据；离散有限实现不能只做一次任意方向的 DWT 就声称精确还原。

## 3. 核心推导

Radon 投影和一维 Fourier 变换通过 Fourier slice theorem 联系。对投影沿 $t$ 做一维 Fourier 变换：

$$
\widehat{\mathcal R f}(\theta,\xi)
=
\int_{-\infty}^{\infty}
\mathcal R f(\theta,t)
e^{-i2\pi\xi t}
\,dt.
$$

则：

$$
\widehat{\mathcal R f}(\theta,\xi)
=
\widehat f
\left(
\xi\cos\theta,
\xi\sin\theta
\right),
$$

其中右端是二维 Fourier 变换在频率射线 $\xi\mathbf e_\theta$ 上的取值。于是 Ridgelet 变换可以理解为：

1. 对每个方向，从二维 Fourier 频谱取一条过原点的径向切片；
2. 对这条一维投影做小波变换；
3. 小波尺度 $a$ 选择沿径向的频率带宽，方向 $\theta$ 选择切片。

对于沿 $\mathbf e_\theta$ 方向延伸的直线型阶跃，Radon 投影在某个 $(\theta,t)$ 上形成一维阶跃或脉冲状结构，一维小波能用少量尺度系数表示它。对于弯曲边缘，边缘方向随位置变化，固定全局方向的投影不会始终与边缘对齐，稀疏性下降。这就是 Curvelet 通过尺度和局部位置进一步细分方向的原因。

若把二维 Fourier 平面全部径向切片拼回，Radon 反变换需要适当的滤波和角度积分。Ridgelet 连续重建因此不是仅仅对每个角度反小波后把图像相加；角度采样、Radon 权重和反投影滤波器必须一致。

## 4. 解的性质

Ridgelet 连续系统通常具有冗余性。参数 $(a,b,\theta)$ 是三个连续变量，而图像函数定义在二维空间；不同方向、尺度和位置的原子会重叠。它一般不是正交基。离散化后可形成框架或过完备系统，但具体框架界依赖一维小波、角度采样、投影网格和归一化。

若小波可容许、角度覆盖完整且 Radon 投影模型一致，连续 Ridgelet 可以表示并重建合适函数类；有限图像只有有限个投影和采样点，重建会受角度缺失、投影截断、插值和噪声影响。不能把连续可容许条件直接当作有限 Radon 矩阵满秩的证明。

方向角满足 $\theta$ 与 $\theta+\pi$ 的投影关系：

$$
\mathcal R f(\theta+\pi,t)
=
\mathcal R f(\theta,-t).
$$

对实图像，通常可把方向限制在一个半圆或按周期处理。离散角度网格若不做插值，斜向投影不能精确落在像素中心，线积分需要射线求积或插值。插值方式会改变 Radon 数据，并进一步改变小波系数。

理想 Ridgelet 原子沿直线方向延伸，因此不是空间上二维同时局部化的原子。单条局部短边缘可能激发许多沿整条线延伸的原子；如果想避免全局干扰，需要局部窗、分块或使用 Curvelet/Shearlet。这一点比单纯比较方向数更重要。

连续平移和旋转可以按 Radon 参数变换，但有限角度网格、像素网格和边界扩展会破坏严格的旋转等变。周期边界可使投影周期化，但会把图像对边连接；零扩展会把有限区域外视为无内容，两者在边缘产生不同系数。若图像在有限窗口外非零，理想全平面 Radon 与窗口 Radon 的结果不同。

## 5. 离散算法

```text
Algorithm 1: Radon + 1D wavelet Ridgelet 分析
1. 固定图像区域、域外扩展、像素间距、角度数 Ntheta、
   角度范围、Radon 射线采样方式和一维小波/边界。
2. 选择两套互斥的角度约定之一：
      半圆：theta[l]=theta0+l*pi/Ntheta, l=0,...,Ntheta-1；
      全圆：theta[l]=theta0+l*2*pi/Ntheta, l=0,...,Ntheta-1。
   记录采用半圆还是全圆以及角度顺序。
3. 对每个角度，用线积分或 Fourier-slice 方法计算投影 P[l,t]。
   若使用插值，记录核、相位和投影长度。
4. 对每条投影 P[l,·] 做一维离散小波变换，
   得到 c[l,a,b] 或标准的尺度/平移索引。
5. 保存角度、投影长度、小波类型、边界和归一化。
6. 合成时对每条投影做匹配的一维小波逆变换，
   然后用同一角度网格和 Radon 权重进行滤波反投影或迭代重建。
7. 若只使用局部窗口 Ridgelet，必须把窗口、分块和边界作为
   变换定义的一部分，不能声称等同于全局 Ridgelet。
8. 用直线阶跃、曲线、单点、常数图和不同角度扫描检查方向选择性、
   投影一致性、边界和闭环误差。
```

Fourier-slice 实现可以从二维 FFT 中沿不同角度采样径向切片，再对切片做一维小波变换。斜向切片需要频率插值或非均匀 FFT；插值误差会影响系数相位。空间 Radon 实现则需要定义像素是否为射线中心、如何分配线积分权重和如何处理投影端点。

## 6. 参数与尺度

- 角度数 $N_\theta$ 和范围决定方向分辨率。对实图像可只覆盖 $\pi$ 或按 $\theta+\pi$ 投影关系合并；若保留全圆，必须处理重复数据。
- 射线采样间隔 $\Delta t$ 与像素间距决定投影的空间分辨率。采得太稀会漏掉细线，采得太密会增加插值和存储成本。
- 一维小波族决定尺度、消失矩、支撑和 Radon 投影的稀疏性。不同小波的尺度索引不能直接比较。
- 小波尺度 $a$ 和像素间距共同决定物理尺度。$a$ 只控制法向/径向尺度，不控制沿线的位置局域化。
- 域外扩展决定有限图像的投影线积分。零扩展、镜像、复制和周期扩展给出不同 Radon 数据。
- 重建角度权重、ramp 滤波和插值核必须与 Radon 定义一致；只给角度网格而省略这些细节会产生幅度或边缘偏差。
- 局部窗口半径若存在，决定了 Ridgelet 在沿线方向的近似局部化。窗口不是全局 Ridgelet 的附属装饰，而是改变表示的额外结构。

## 7. 复杂度与数值问题

设图像有 $HW$ 像素，投影角度数为 $N_\theta$，每个投影长度约为 $L$，一维 DWT 的代价为 $O(L)$ 或 $O(L\log L)$，Radon 线积分若对每条射线访问 $O(L)$ 个像素，则直接代价约为：

$$
O(N_\theta L^2)
$$

外加每个投影的小波变换。Fourier-slice 方法可利用二维 FFT 和径向插值，成本通常是 $O(HW\log(HW)+N_\theta L\log L)$ 量级，但插值、非均匀 FFT 和反投影仍需单独计入。存储需要所有角度投影或频谱切片。

常见数值问题包括：

- 角度网格不均匀，导致某些方向重复或缺失；
- `theta` 与 `theta+pi` 同时处理却没有合并共轭/反向投影；
- 斜向线积分插值引入位置偏差，直线阶跃被模糊；
- 投影端点处理不一致，产生沿每个角度的边界条带；
- 低频 Radon 数据归一化错误，重建整体亮度偏移；
- 只做逆小波不做正确反投影，误以为已经恢复图像；
- 在有限图像上用无窗 Ridgelet 解释局部边缘，把全局线响应误认为局部结构；
- 一维小波可容许但离散滤波器长度、尺度数或边界不匹配，导致闭环失败。

## 8. 历史来源与关系

Candès 在 1998 年的博士论文中系统发展了 ridgelet 理论，随后 Candès 与 Donoho 讨论了其在多维间断表示和几何分析中的应用。候选清单列作 1998；期刊版本、首次公开题录和具体公式约定待核验。

Ridgelet 把 Radon 变换和一维小波连接起来，直接针对直线型奇异性。Curvelet 通过尺度上的局部化与方向细分，把曲线分解成许多近似直线片段；Shearlet 用各向异性缩放与剪切生成局部方向原子。普通二维小波则在两个方向同时缩放和平移，和 Ridgelet 的“沿线常数”结构不同。

## 9. 工程选型

| 约束 | 数学选择 | 工程含义 |
|---|---|---|
| 需要检测或压缩直线型边缘 | Radon + 1D wavelet Ridgelet | 角度和投影采样决定方向响应 |
| 需要曲线局部表示 | Curvelet、Shearlet 或局部 Ridgelet | 全局 Ridgelet 的沿线常数会降低局部性 |
| 需要完整连续重建 | 可容许小波 + 完整 Radon/反投影 | 有限角度和插值会带来近似误差 |
| 只需要方向线特征 | 少量角度投影与阈值 | 不必声称存在完整逆变换 |
| 需要周期实现 | 周期 Radon 与匹配边界 | 对边内容会参与线积分 |
| 需要严格低冗余 | 检查投影/小波采样是否覆盖完整信息 | Ridgelet 通常过完备，临界采样需额外设计 |

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 斜直线阶跃响应被多个角度分散 | 角度数不足或方向网格未覆盖 | 扫描单条直线的角度并统计峰值 |
| 曲线边缘比直线更模糊 | 全局 Ridgelet 的沿线支撑不匹配 | 比较直线与弯曲阶跃的系数集中度 |
| 重构整体偏暗 | Radon 逆变换权重、ramp 滤波或归一化错误 | 对常数图检查每个角度投影和重建 |
| 方向峰重复 | 同时使用 $\theta$ 与 $\theta+\pi$ 未合并 | 输入已知方向正弦，检查角度周期 |
| 边缘出现斜向条纹 | 射线插值、投影端点或小波边界 | 改变投影长度、插值核和边界 |
| 逆变换出现振铃 | 硬截断的小波系数或频域插值 | 比较平滑窗、完整系数和重建误差 |
| 只转置图像就改变响应 | 角度索引、坐标轴或投影符号错误 | 水平/垂直/斜向直线对照，交换行列后比较 |
| 误以为已重建却没有反投影 | 只做一维小波逆变换 | 检查输出是否仍是投影域量 |

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 前序 | Radon 变换 | 提供方向线积分 |
| 前序 | 一维离散小波变换 | 对每个投影做尺度和位置分解 |
| 同章 | Curvelet | 将脊状原子局部化并做尺度/方向细分 |
| 同章 | Shearlet | 都表示方向结构；Shearlet 使用剪切各向异性原子 |
| 后续 | 曲线、线检测与稀疏重建 | 在 Ridgelet 系数上增加检测或逆问题模型 |
