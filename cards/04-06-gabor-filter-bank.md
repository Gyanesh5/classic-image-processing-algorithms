---
id: "04-06"
title: Gabor 滤波器组
chapter: "04"
family:
  - 方向频率分析
  - 冗余表示
  - 局部频谱
status: 复核
first_published: 1946（Gabor 信号理论）；图像滤波器组应用在 1980s，具体归属待核验
source: Gabor（1946）；Daugman（1985）等相关工作待核验
implementations:
  - scikit-image gabor_kernel
  - OpenCV getGaborKernel
  - Gabor filter bank 脚本
---

# Gabor 滤波器组

> Gabor 基是一族高斯窗调制的复指数。离散图像上通常只截取有限支撑并用一组尺度和方向参数组成冗余滤波器组；这与单个连续 Gabor 函数、短时 Fourier 变换和可学习的卷积核应分别说明。

## 1. 问题与假设

Gabor 滤波器组用局部、带方向的正弦载波响应图像中的纹理、边缘和局部频率结构。每个滤波器同时限制空间位置和空间频率，解释为什么它不能同时在空间域和频率域任意集中。

本卡假设：

- 输入 $I:\mathbb{R}^2\to\mathbb{R}$ 为标量图像；彩色或多通道特征默认逐通道分析。
- 每个滤波器由高斯包络与复指数载波乘积得到。
- 离散实现会截断无限 Gaussian 支撑，截断半径、采样间距和边界扩展必须明确。
- 滤波器组的方向、中心频率和尺度的离散网格可以按八度或任意格点设计；不同设计不是同一个固定正交变换。
- 图像值若来自编码颜色空间，响应是编码域线性滤波，不能直接解释为线性光能量。

## 2. 数学定义

定义旋转矩阵：

$$
\mathbf R_\theta
=
\begin{bmatrix}
\cos\theta & -\sin\theta\\
\sin\theta & \cos\theta
\end{bmatrix},
$$

其中 $\theta\in[0,\pi)$ 是载波与第一坐标轴的有向夹角。令 $\mathbf x=(x_1,x_2)^{\mathsf T}\in\mathbb{R}^2$，并记：

$$
\boldsymbol\xi
=
\mathbf R_\theta^{\mathsf T}\mathbf x
=
\begin{bmatrix}
\xi_1\\ \xi_2
\end{bmatrix}.
$$

各向异性复 Gabor 滤波器定义为：

$$
g_{\theta,f,\sigma_\parallel,\sigma_\perp}(\mathbf x)
=
\exp\left(
-\frac{\xi_1^2}{2\sigma_\parallel^2}
-\frac{\xi_2^2}{2\sigma_\perp^2}
\right)
e^{i2\pi f\xi_1},
$$

其中 $f>0$ 是载波空间频率，单位为周/长度；$\sigma_\parallel>0$ 是沿载波方向的 Gaussian 标准差，$\sigma_\perp>0$ 是垂直载波方向的标准差，$\xi_1,\xi_2$ 与 $\sigma_\parallel,\sigma_\perp$ 使用相同空间单位。所有尺度参数以图像坐标单位计，不从像素数自动推断物理尺度。

连续图像响应为：

$$
z_{\theta,f}(\mathbf p)
=
(I*g_{\theta,f})(\mathbf p)
=
\int_{\mathbb{R}^2}
I(\mathbf p-\mathbf q)
g_{\theta,f}(\mathbf q)
\,d\mathbf q.
$$

若只使用实部 $g^{\mathrm{re}}$ 与虚部 $g^{\mathrm{im}}$，可写：

$$
E_{\theta,f}(\mathbf p)
=
\sqrt{
(I*g^{\mathrm{re}})^2(\mathbf p)
+
(I*g^{\mathrm{im}})^2(\mathbf p)
},
$$

其中 $E$ 是局部包络。若载波写成 $e^{i(2\pi f\xi_1+\phi)}$，$\phi\in[0,2\pi)$ 是相位偏移；只取实部时 $\phi$ 和正负频率方向可能产生相位等价的滤波器。

对可分离网格离散化，令中心位于像素 $p=(m\Delta_1,n\Delta_2)$，则：

$$
z[m,n]
=
\Delta_1\Delta_2
\sum_{a,b\in\mathcal S}
I[m-a,n-b]
\,g_{\theta,f,\sigma}(a\Delta_1,b\Delta_2),
$$

其中 $\Delta_1,\Delta_2$ 是像素间距，$\mathcal S$ 是截断后有限整数支撑，$a,b$ 以像素为单位。$L^2$ 积分在均匀离散网格上被矩形求积近似；因子 $\Delta_1\Delta_2$ 是求积权重，不属于连续核定义。

为把卷积响应与框架分析统一起来，令有限周期图像网格为 $\Omega$，$p,q\in\Omega$ 表示整数像素坐标，$\Delta A=\Delta_1\Delta_2$。对滤波器参数 $\kappa=(\theta,f,\sigma_\parallel,\sigma_\perp)$ 和响应位置 $q$，定义离散原子：

$$
g_{\kappa,q}[p]
=
\overline{g_\kappa(q-p)},
\qquad
g_\kappa(p)
=
g_{\theta,f,\sigma_\parallel,\sigma_\perp}(p_1\Delta_1,p_2\Delta_2),
$$

其中 $q-p$ 在周期边界下逐坐标取模，非周期实现则在支撑外取零；上划线表示复共轭。定义加权内积与范数：

$$
\langle I,g_{\kappa,q}\rangle_w
=
\sum_{p\in\Omega}
I[p]\overline{g_{\kappa,q}[p]}\,\Delta A,
\qquad
\|I\|_w^2
=
\sum_{p\in\Omega}|I[p]|^2\Delta A.
$$

因此卷积响应与该内积满足：

$$
z_\kappa(q)
=
\Delta A
\sum_{p\in\Omega}
I[p]g_\kappa(q-p)
=
\langle I,g_{\kappa,q}\rangle_w.
$$

内积中的共轭已经把原子的反射共轭还原为卷积核。若实现改用相关而不做反射，或把核的虚部丢弃，就不能把其响应直接代入下面的框架重构公式。网格求积权重 $\Delta A$ 若被吸收进核，框架界 $A,B$ 也必须随之重新归一化。

离散核采用物理截断半径 $T>0$ 时，两个方向的整数半径为：

$$
R_i
=
\left\lceil\frac{T}{\Delta_i}\right\rceil,
\qquad
i=1,2,
$$

支撑取 $\mathcal S=\{(a,b):|a|\leq R_1,\ |b|\leq R_2\}$。中心频率必须满足逐轴不产生混叠的条件：

$$
|f\cos\theta|<\frac{1}{2\Delta_1},
\qquad
|f\sin\theta|<\frac{1}{2\Delta_2}.
$$

等号对应 Nyquist 边界，采样后正负载波不可区分，因此有限精度和数据频率设计通常采用严格不等式。若任一轴不等式不满足，直接采样核会产生频域别名，框架分析和卷积响应都不再对应同一个连续 Gabor 滤波器。

## 3. 核心推导

采用二维 Fourier 约定：

$$
\widehat g(\boldsymbol\nu)
=
\int_{\mathbb{R}^2}
g(\mathbf x)e^{-i2\pi\boldsymbol\nu^{\mathsf T}\mathbf x}
\,d\mathbf x.
$$

对旋转坐标 $\boldsymbol\eta=\mathbf R_\theta^{\mathsf T}\boldsymbol\nu$，连续 Gabor 的 Fourier 变换从 Gaussian 调制定理得到：

$$
\widehat g_{\theta,f,\sigma_\parallel,\sigma_\perp}
(\boldsymbol\nu)
=
2\pi\sigma_\parallel\sigma_\perp
\exp\left(
-2\pi^2\sigma_\parallel^2(\eta_1-f)^2
-2\pi^2\sigma_\perp^2\eta_2^2
\right),
$$

其中 $\eta_1,\eta_2$ 是 $\boldsymbol\nu$ 在载波和垂直方向的坐标。频域包络也是 Gaussian，中心位于空间频率向量 $f(\cos\theta,\sin\theta)$。这解释了 Gabor 滤波器的方向选择和中心频率。

一维 Gaussian 与其 Fourier 变换的标准差满足：

$$
\sigma_\nu
=
\frac{1}{2\pi\sigma_x},
\qquad
\sigma_x\sigma_\nu=\frac1{2\pi}.
$$

其中 $\sigma_x$ 是空间标准差，$\sigma_\nu$ 是频率标准差，$\sigma_\nu$ 的单位为周/长度。乘积达到 Gaussian 情形的最低不确定性；它不表示可以同时把空间和频率支撑都缩到零。各向异性二维包络同时受 $\sigma_\parallel$、$\sigma_\perp$ 与方向角控制。

若令每个尺度保持固定周期数 $c=f_s\sigma_s$，则尺度越宽，中心频率越低。也可固定频率而改变包络；两种参数的尺度行为不同，必须在滤波器组定义中明确。

## 4. 解的性质

Gabor 滤波器组通常不是正交变换。连续 Gaussian 在无限平移与频率格点上的 Gabor 系统可能临界采样，也可能因过采样而构成冗余框架；离散有限图像上的有限滤波器组一般产生比像素数更多的复系数。是否形成稳定分析系统，需要用上述加权范数和离散原子族 $\{g_{\kappa,q}\}$ 的框架界描述。

若：

$$
A\|I\|_w^2
\leq
\sum_{\kappa,q}
|\langle I,g_{\kappa,q}\rangle_w|^2
\leq
B\|I\|_w^2
$$

其中 $0<A\leq B<\infty$ 是框架界，$\kappa$ 遍历滤波器参数，$q$ 遍历参与框架的位置，则分析稳定。定义框架算子：

$$
\mathcal S I
=
\sum_{\kappa,q}
\langle I,g_{\kappa,q}\rangle_w g_{\kappa,q}.
$$

由于 $A\,\mathrm{Id}\preceq\mathcal S\preceq B\,\mathrm{Id}$，$\mathcal S$ 可逆，$g_{\kappa,q}$ 的典型对偶原子为 $\tilde g_{\kappa,q}=\mathcal S^{-1}g_{\kappa,q}$。一般 $A\neq B$ 时的精确重构为：

$$
\widehat I
=
\sum_{\kappa,q}
\langle I,g_{\kappa,q}\rangle_w
\tilde g_{\kappa,q}.
$$

只有 $A=B$ 的紧框架情形，框架算子是 $A\,\mathrm{Id}$，才可简化为：

$$
\widehat I
=
\frac1A
\sum_{\kappa,q}
\langle I,g_{\kappa,q}\rangle_w
g_{\kappa,q}.
$$

当 $A\neq B$ 时，中点缩放重构：

$$
I_{\mathrm{mid}}
=
\frac{2}{A+B}
\sum_{\kappa,q}
\langle I,g_{\kappa,q}\rangle_w
g_{\kappa,q}
$$

只是一般框架重构的近似。因为 $I-I_{\mathrm{mid}}=\left(\mathrm{Id}-\frac{2}{A+B}\mathcal S\right)I$，且有：

$$
\|I-I_{\mathrm{mid}}\|_w
\leq
\frac{B-A}{A+B}\|I\|_w.
$$

该界在 $B/A$ 接近 1 时才有实际小误差；不能把中点缩放当作一般框架的精确逆。框架界依赖有限边界、滤波器截断、位置采样和归一化，不能只由连续 Gaussian 参数宣称。

原始 Gabor 系数的平方和一般不等于图像能量：

$$
\sum_{\kappa,q}
|\langle I,g_{\kappa,q}\rangle_w|^2
\neq
\|I\|_w^2
$$

除非滤波器族是特定正交或单位框架并采用匹配归一化。相反，卷积定理和 Parseval 可把每个滤波响应写成频域加权积分，从而分析每个频带吸收了多少能量。

周期边界可在频域实现周期卷积。若整幅图像平移 $\mathbf x_0$，固定滤波器组的复响应严格满足：

$$
I'(\mathbf x)=I(\mathbf x-\mathbf x_0)
\quad
\Longrightarrow
\quad
z'(\mathbf p)
=
(I'*g)(\mathbf p)
=
z(\mathbf p-\mathbf x_0).
$$

其中 $I'$ 是平移后的图像，$z'$ 是其响应，$\mathbf x_0$ 是连续平移向量。卷积本身不额外乘以平移相位；相位斜坡属于图像频谱与单个频域切片之间的关系。离散位置若逐像素平移且滤波器网格同步平移，则响应随图像平移；若只重采样图像或对响应位置做下采样，精确等变性会丢失。当前许多图像实现不做空间下采样，冗余度较高。

方向参数 $\theta$ 与 $\theta+\pi$ 的滤波器互为共轭，因而实部可能相差符号、幅值通常相同；包络的主轴按模 $\pi$ 识别。空间尺度由 Gaussian 包络和载波频率共同控制，单纯改变 $\sigma$ 不改 $f$ 时会同时改变带宽比例和支撑。Gabor 族不是全局旋转不变系统，旋转图像后滤波器组通常需要相应旋转方向网格。

## 5. 离散算法

```text
Algorithm 1: 离散 Gabor 滤波器组
1. 固定像素间距、图像定义域、颜色空间和边界模式。
2. 选择尺度 s、方向 theta、中心频率 f_s、包络 sigma_parallel/sigma_perp 和相位。
3. 选择物理截断半径 T，按 R_i=ceil(T/Delta_i) 得到整数支撑；
   检查 |f cos(theta)|<1/(2 Delta_1) 和 |f sin(theta)|<1/(2 Delta_2)。
4. 在有限像素网格上采样核，按需要对核作 L1、L2 或单位峰值归一化，
   并记录复共轭、核反射和求积权重 Delta_1 Delta_2 的位置。
5. 对每个滤波器和通道执行卷积或等价的加权内积；周期边界用循环卷积。
6. 由复响应的实部和虚部计算幅值、相位或能量特征。
7. 估计离散框架界 A,B；若 A=B，用 1/A 的紧框架公式；
   若 A!=B，用 S^-1 g 作精确对偶。2/(A+B) 仅作近似并报告误差界。
8. 保存方向角、频率单位、R_1,R_2、边界、归一化和框架常数。
```

卷积既可直接完成，也可在周期边界下用 FFT 完成。使用 FFT 时，核必须放在与图像相同的周期长度上，并正确处理核中心；否则滤波器响应会平移。

## 6. 参数与尺度

- 中心频率 $f$ 以周/像素或周/物理长度定义，必须与坐标单位一致。归一化到 Nyquist 的值便于跨分辨率比较，但离散核仍须分别满足两个轴向 Nyquist 不等式。
- 标准差 $\sigma_\parallel,\sigma_\perp$ 决定空间支撑和方向带宽。过小需要更长频域尾部，过大则空间局部性变差。
- 物理截断半径 $T$ 通常取 $\kappa\max(\sigma_\parallel,\sigma_\perp)$，再换算为整数半径 $R_i=\lceil T/\Delta_i\rceil$。截断越短，计算越快，但会破坏 Gaussian 的频域集中并引入旁瓣。
- 方向数 $N_\theta$ 和方向步长决定角分辨率。只取 $[0,\pi)$ 是幅值方向；若保留有符号复相位，需要重新定义正负载波。
- 尺度数 $N_s$、尺度倍率与 $f_s$ 的关系决定频带覆盖。固定倍率形成近似八度带，任意格点则需检查频带重叠或空洞。
- 空间位置采样步长决定响应密度。逐像素卷积是非下采样冗余分析；降采样会降低冗余并削弱平移稳定性。
- 核归一化和是否去均值影响直流响应、框架界和常数区域的特征。去均值后滤波器在常数图上响应为零，但它仍是不同滤波器。

## 7. 复杂度与数值问题

设图像有 $HW$ 像素，滤波器组有 $K=|\Theta|\times|S|$ 个滤波器，非零二维支撑面积为 $L_1L_2$。直接卷积为 $O(HWKL_1L_2)$；利用 FFT 和周期边界可把每个滤波器的卷积降为 $O(HW\log(HW))$，但需要 $K$ 个频域乘法或共享中间结果的优化。可分离 Gaussian 包络与复指数可降低部分核构造成本。

常见数值问题包括：

- 把像素索引直接当物理坐标，导致 $f$ 的单位与 Nyquist 定义不一致。
- 采样核前未逐轴检查 $|f\cos\theta|<1/(2\Delta_1)$ 与 $|f\sin\theta|<1/(2\Delta_2)$，产生频域别名。
- 核中心放在偶数长度数组的错误索引，造成半像素响应偏移。
- 截断 Gaussian 后未记录核是否按 L1 或 L2 正规化，跨尺度能量不可比较。
- 周期卷积与零边界卷积混用，导致图像边缘响应由边界模型而非纹理决定。
- 只使用实部却按复响应计算相位，或把 $\theta$ 与 $\theta+\pi$ 当成独立方向重复计数。
- 使用单精度 FFT 和大幅值图像，低能量方向响应被舍入误差污染。
- 声称滤波器组可逆，却没有给出双正交滤波器或框架常数。
- 在 $A\neq B$ 时使用 $2/(A+B)$ 却声称精确重构，或未报告 $(B-A)/(A+B)$ 的误差界。

## 8. 历史来源与关系

Gabor 在 1946 年从通信信号的时间频率局部化出发讨论 Gaussian 调制函数，后来以其名命名。Daugman 在 1980 年代把 Gabor 函数与视觉感受野、局部空间频率和二维方向选择联系起来；具体文献、年份和不同作者贡献待核验。

在多尺度图像分析中，Gabor 滤波器组与短时 Fourier 变换、方向滤波器组、小波和可学习卷积核共享局部调制结构。Gabor 的 Gaussian 包络在空间-频率不确定性处具有特殊地位，但“最不确定”或“最优”的结论必须说明是连续 Gaussian 和特定不确定性度量，不能外推为所有离散图像特征的最优性。

## 9. 工程选型

| 约束 | 数学选择 | 工程含义 |
|---|---|---|
| 需要明确方向与中心频率 | 复 Gabor 与幅值包络 | 方向角、频率单位和相位必须记录 |
| 需要稳定分析但不要求正交 | 过采样滤波器组与框架界 | 系数冗余，可提供更平滑的平移响应 |
| 需要严格可逆表示 | 显式紧框架/双正交 Gabor 系统 | 需验证离散格点、边界和对偶滤波器 |
| 只需要纹理描述 | 响应的局部统计 | 统计模型不是 Gabor 变换定义的一部分 |
| 大图和多数滤波器 | FFT 周期卷积或可分离近似 | 边界、核中心和频域缓存占主要成本 |

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 同一方向出现两组重复响应 | 使用的方向角范围没有按模 $\pi$ 去重 | 比较 $\theta$ 与 $\theta+\pi$ 的幅值和实部 |
| 边缘一侧亮一侧暗 | 使用了有符号实部而非包络 | 分别绘制实部、虚部与幅值 |
| 响应整体偏移半个像素 | 核中心、FFT 对齐或卷积翻转错误 | 输入单位脉冲，定位每个滤波器峰值 |
| 图像边缘出现强方向条带 | 周期边界或零边界与内容不连续 | 对常数图检查边界响应是否恒定 |
| 跨分辨率频带不对应 | $f$ 使用像素单位但未随采样率换算 | 记录像素间距并换算为物理频率 |
| 低能量滤波器充满噪声 | 截断过短、归一化错误或 FFT 精度不足 | 比较解析核、有限截断和双精度结果 |
| 声称可逆但重构失败 | 把冗余滤波器当正交基 | 测量框架条件数并检查对偶或紧框架条件 |

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 同族 | 短时 Fourier 变换 | 都做局部频率分析；Gabor 使用 Gaussian 窗 |
| 同章 | 离散小波变换 DWT | 小波使用二进尺度与完全重构滤波器组 |
| 同章 | 结构张量 | Gabor 显式分辨频率/方向，结构张量汇总局部梯度协方差 |
| 后续 | 纹理分类与描述 | 响应统计、池化和分类器属于下游模型 |
| 后续 | 方向滤波与可学习卷积 | 固定 Gabor 核可看作带结构先验的局部算子 |
