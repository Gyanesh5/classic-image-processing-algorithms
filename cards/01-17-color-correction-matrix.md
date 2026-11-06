---
id: 01-17
title: 颜色校正矩阵与多项式颜色校正
chapter: "01"
family:
  - 颜色标定
  - 线性变换
  - 多项式回归
status: 复核
first_published: 相机计算颜色表征的具体年份待核验
source: 相机光谱响应、颜色表征与数字色彩成像文献（题录与版本待核验）
implementations:
  - OpenCV colorCorrectionModel
  - colour-science 颜色校正工具
  - 相机 RAW/ISP 颜色校准流程
---

# 颜色校正矩阵与多项式颜色校正

> 本卡把“用矩阵混合通道”与“先用多项式扩展特征再回归”放在同一个观测方程中。矩阵能否解释颜色，取决于输入是否已线性化、目标颜色如何定义，以及拟合数据覆盖了哪些光源和色域。

## 1. 问题与假设

输入通常是已完成黑电平校正、必要时已完成暗角校正的相机通道向量，记作 $\mathbf{u}\in\mathbb{R}^{C}$。目标是把它映射到经过标定的设备无关或目标设备颜色坐标 $\mathbf{v}\in\mathbb{R}^{D}$。最常见的线性颜色校正是仿射映射：

$$
\widehat{\mathbf{v}}
=
\mathbf{M}\mathbf{u}
+
\mathbf{t},
$$

其中 $\mathbf{M}\in\mathbb{R}^{D\times C}$ 是颜色校正矩阵，$\mathbf{t}\in\mathbb{R}^{D}$ 是偏置项。若上游已经严格去除了暗偏置，可以令 $\mathbf{t}=\mathbf{0}$；只有在上游零点的定义与标定实验一致时才这样做。

本卡采用以下假设：

- $\mathbf{u}$ 位于同一响应尺度，且通常应是线性光或线性传感器响应值。sRGB 编码值必须先声明是否解码。
- 目标 $\mathbf{v}$ 已明确是 XYZ、目标 RGB 或某个感知坐标。不同目标表示不能共用一个未经转换的误差度量。
- 标定样本的光源、曝光、白平衡、传感器增益、镜头和黑电平处理与部署条件相同；改变这些条件可能出现新的失配。
- 观测误差近似零均值，或至少能被加权、截断或鲁棒损失控制。强非线性截断必须单独建模。
- 空间位置不进入基本 CCM；若存在空间混色，应先处理暗角和通道配准。

三条方法路线需要分开记录：

- **标定模型**：用已知光谱或已知目标坐标的色块拟合 $\mathbf{M},\mathbf{t}$ 或多项式系数，参数具有明确的测量来源。
- **经验校正**：使用固定白平衡增益、手工矩阵或按图像内容调节的强度，而不声称得到完整色度学重建。
- **优化重建**：把颜色映射与场景、噪声、光照或光谱隐变量联合估计，例如在非负光谱基或低秩反射率模型下求解。

普通的带约束最小二乘 CCM 首先属于标定模型；若矩阵没有目标色度学校准，只是在图像上优化主观外观，则属于经验校正。不能因为二者都写成矩阵乘法，就把它们视为同一种颜色重建。

## 2. 数学定义

### 2.1 线性 CCM 的标定方程

设有 $N$ 个标定样本，第 $i$ 个输入为 $\mathbf{u}_i$，目标为 $\mathbf{v}_i$。把仿射项并入增广向量：

$$
\widetilde{\mathbf{u}}_i
=
\begin{bmatrix}
\mathbf{u}_i\\
1
\end{bmatrix},
\qquad
\mathbf{W}
=
\begin{bmatrix}
\mathbf{M}&\mathbf{t}
\end{bmatrix}
\in\mathbb{R}^{D\times(C+1)}.
$$

则：

$$
\widehat{\mathbf{v}}_i
=
\mathbf{W}\widetilde{\mathbf{u}}_i.
$$

基础加权最小二乘估计为：

$$
\widehat{\mathbf{W}}
=
\arg\min_{\mathbf{W}}
\sum_{i=1}^{N}
\omega_i
\left\|
\mathbf{W}\widetilde{\mathbf{u}}_i-\mathbf{v}_i
\right\|_2^2
+
\lambda
\left\|
\boldsymbol{\Gamma}\operatorname{vec}(\mathbf{W})
\right\|_2^2.
$$

其中 $\omega_i>0$ 是样本可靠性权重，不是噪声协方差的逆；$\lambda\geq0$ 是正则化强度，$\boldsymbol{\Gamma}$ 是作用于矩阵元素的正则算子。若 $\boldsymbol{\Gamma}=\mathbf{I}$，它惩罚过大的通道混合；若 $\boldsymbol{\Gamma}$ 是差分矩阵，它可惩罚相邻通道系数的不平滑。该二次问题在 $\lambda>0$ 时通常比无正则问题更稳定，但稳定不等于物理正确。

上式的各向同性 ridge 只在输入、目标和偏置都使用固定归一化坐标时有直接可比的尺度。若 $\mathbf{M}$ 与 $\mathbf{t}$ 的单位不同，应分块写成：

$$
\lambda_M
\left\|
\boldsymbol{\Gamma}_M\operatorname{vec}(\mathbf{M})
\right\|_2^2
+
\lambda_t
\left\|
\boldsymbol{\Gamma}_t\mathbf{t}
\right\|_2^2,
$$

其中 $\lambda_M,\lambda_t\geq0$ 分别控制矩阵和偏置，$\boldsymbol{\Gamma}_M,\boldsymbol{\Gamma}_t$ 分别是相应正则算子。另一种做法是先对输入和目标通道标准化，使统一 $\lambda$ 只在这个标准化坐标中解释。

实际标定还会加入约束。例如目标 RGB 的每个通道应保持确定的白点归一化：

$$
\mathbf{W}
\begin{bmatrix}
\mathbf{u}_{\mathrm{white}}\\
1
\end{bmatrix}
=
\mathbf{v}_{\mathrm{white}},
$$

其中 $\mathbf{u}_{\mathrm{white}}$ 和 $\mathbf{v}_{\mathrm{white}}$ 必须在相同曝光和白平衡状态下获得。约束求解可使用拉格朗日乘子、零空间参数化或投影迭代。拟合完成后应输出未裁剪预测、残差和条件数，而不只输出一个矩阵。

### 2.2 多项式颜色校正

令特征映射为 $\boldsymbol{\phi}:\mathbb{R}^{C}\to\mathbb{R}^{P}$，输出是 $P\times1$ 列向量。常见形式包括一阶项与二次项：

$$
\boldsymbol{\phi}(\mathbf{u})
=
\begin{bmatrix}
1\\
u_1\\
u_2\\
u_3\\
u_1^2\\
u_2^2\\
u_3^2\\
u_1u_2\\
u_1u_3\\
u_2u_3
\end{bmatrix}
\in\mathbb{R}^{10\times1},
$$

因此这里的 $P=10$，对应：

$$
\widehat{\mathbf{v}}
=
\mathbf{A}\boldsymbol{\phi}(\mathbf{u}),
\qquad
\mathbf{A}\in\mathbb{R}^{D\times P}.
$$

这里 $P$ 由保留的单项式集合决定。上式假设三通道都参与；若相机有更多通道，应显式写出实际基函数。是否包含三次项、交叉项、比值项或对数项，必须作为函数族的一部分报告。

拟合目标仍可用：

$$
\widehat{\mathbf{A}}
=
\arg\min_{\mathbf{A}}
\sum_{i=1}^{N}
\omega_i
\left\|
\mathbf{A}\boldsymbol{\phi}(\mathbf{u}_i)-\mathbf{v}_i
\right\|_2^2
+
\lambda R(\mathbf{A}),
$$

其中 $R$ 可以是系数幅值、系数平滑性或对超范围外推的惩罚。若使用感知色差，应把 $\mathbf{v}$ 显式转换到对应颜色空间，并把距离写成该空间的函数，不能继续把它称作欧氏 RGB 误差。

### 2.3 观测噪声与离散形式

更完整的线性测量模型可写为：

$$
\mathbf{u}_i
=
\mathbf{b}
+
\mathbf{G}\mathbf{r}_i
+
\boldsymbol{\epsilon}_i,
$$

其中 $\mathbf{r}_i$ 是未受暗偏置和通道串扰影响的理想传感器响应，$\mathbf{G}$ 表示各通道增益和光谱串扰，$\mathbf{b}$ 是残余暗偏置，$\boldsymbol{\epsilon}_i$ 是随机噪声。此处是一个抽象标定模型，不是对任何具体相机 ISP 固定顺序的断言。

若输入噪声协方差为 $\boldsymbol{\Sigma}_{u,i}\in\mathbb{R}^{C\times C}$，目标噪声协方差为 $\boldsymbol{\Sigma}_{v,i}\in\mathbb{R}^{D\times D}$，不能把一个 $C\times C$ 矩阵直接改写为该行的标量 $\omega_i$。令：

$$
\mathbf{M}_{\mathbf{W}}
=
\mathbf{W}
\begin{bmatrix}
\mathbf{I}_{C\times C}\\
\mathbf{0}_{1\times C}
\end{bmatrix},
\qquad
\mathbf{S}_i(\mathbf{W})
=
\boldsymbol{\Sigma}_{v,i}
+
\mathbf{M}_{\mathbf{W}}
\boldsymbol{\Sigma}_{u,i}
\mathbf{M}_{\mathbf{W}}^{\mathsf T},
$$

其中 $\mathbf{M}_{\mathbf{W}}\in\mathbb{R}^{D\times C}$ 是从增广矩阵 $\mathbf{W}$ 中取出的线性部分，$\mathbf{S}_i$ 是预测残差的 $D\times D$ 协方差。一个 GLS 目标为：

$$
\min_{\mathbf{W}}
\sum_{i=1}^{N}
\mathbf{r}_i(\mathbf{W})^{\mathsf T}
\mathbf{S}_i(\mathbf{W})^{-1}
\mathbf{r}_i(\mathbf{W})
+
R_{\mathrm{reg}}(\mathbf{W}),
\qquad
\mathbf{r}_i(\mathbf{W})
=
\mathbf{W}\widetilde{\mathbf{u}}_i-\mathbf{v}_i.
$$

当 $\mathbf{S}_i$ 依赖 $\mathbf{M}_{\mathbf{W}}$ 时，目标是非线性加权问题，可用固定当前 $\mathbf{M}$ 后再加权求解的迭代方式。若只希望使用标量权重，必须明确规则，例如：

$$
\omega_i^{(\mathrm{tr})}
=
\frac{1}{\operatorname{tr}\left(\mathbf{S}_i(\mathbf{W})\right)},
$$

但这只是协方差迹的标量化，不等同于完整 GLS。曝光可靠性权重可以与噪声协方差权重相乘，并应分开报告。

离散实施有两层：参数在 $N$ 个标定样本上拟合，推断时对每个像素、每个颜色块或每个空间网格单元应用同一映射。网格化实现会在格点之间插值，因此映射不再处处精确等于原始多项式。若对输入量化为 $Q$ 位，零、满量程和阈值附近的裁剪会破坏线性模型；至少应记录输入码值范围、归一化方式和是否在拟合前剔除截断样本。

空间边界不参与逐像素 CCM，但如果把 CCM 写成局部自适应矩阵，矩阵场在图像边界必须定义复制、镜像或常值外推。若把颜色校正放在卷积之前，空间边界和颜色映射的交换顺序会改变边缘附近的输出。

## 3. 核心推导

把 $N$ 个样本堆叠成矩阵：

$$
\mathbf{U}
=
\begin{bmatrix}
\widetilde{\mathbf{u}}_1^{\mathsf T}\\
\vdots\\
\widetilde{\mathbf{u}}_N^{\mathsf T}
\end{bmatrix}
\in\mathbb{R}^{N\times(C+1)},
\qquad
\mathbf{V}
=
\begin{bmatrix}
\mathbf{v}_1^{\mathsf T}\\
\vdots\\
\mathbf{v}_N^{\mathsf T}
\end{bmatrix}
\in\mathbb{R}^{N\times D}.
$$

无约束普通最小二乘问题为：

$$
\min_{\mathbf{W}}
\left\|
\mathbf{U}\mathbf{W}^{\mathsf T}
-
\mathbf{V}
\right\|_F^2.
$$

对 $\mathbf{W}$ 求导并令梯度为零：

$$
\mathbf{W}^{\mathsf T}
=
(\mathbf{U}^{\mathsf T}\mathbf{U})^{-1}
\mathbf{U}^{\mathsf T}\mathbf{V}.
$$

对每一行目标系数分别求解时，设计矩阵相同，因此可批量计算。若加入 $\lambda\|\mathbf{W}\|_F^2$，则：

$$
\mathbf{W}^{\mathsf T}
=
(\mathbf{U}^{\mathsf T}\mathbf{U}
+\lambda\mathbf{I})^{-1}
\mathbf{U}^{\mathsf T}\mathbf{V}.
$$

加权形式只需把 $\mathbf{U}$ 和 $\mathbf{V}$ 的行乘以 $\sqrt{\omega_i}$。当 $\mathbf{U}^{\mathsf T}\mathbf{U}$ 接近奇异时，应使用 QR 分解、SVD 或受约束求解，而不是先显式形成逆矩阵。

多项式拟合是同一线性最小二乘的不同特征空间。令：

$$
\boldsymbol{\Phi}
=
\begin{bmatrix}
\boldsymbol{\phi}(\mathbf{u}_1)^{\mathsf T}\\
\vdots\\
\boldsymbol{\phi}(\mathbf{u}_N)^{\mathsf T}
\end{bmatrix},
$$

其中 $\boldsymbol{\Phi}\in\mathbb{R}^{N\times P}$，第 $i$ 行为 $\boldsymbol{\phi}(\mathbf{u}_i)^{\mathsf T}$。对 $\widehat{\mathbf{A}}\in\mathbb{R}^{D\times P}$，标准化坐标下的 ridge 解可写成：

$$
\widehat{\mathbf{A}}
=
\mathbf{V}^{\mathsf T}
\boldsymbol{\Phi}
(\boldsymbol{\Phi}^{\mathsf T}\boldsymbol{\Phi}
+\lambda\mathbf{I})^{-1}.
$$

这里 $\mathbf{V}^{\mathsf T}\boldsymbol{\Phi}\in\mathbb{R}^{D\times P}$，$(\boldsymbol{\Phi}^{\mathsf T}\boldsymbol{\Phi}+\lambda\mathbf{I})^{-1}\in\mathbb{R}^{P\times P}$，乘积仍为 $D\times P$。不把 $P\times1$ 的 $\boldsymbol{\phi}$ 与 $N\times P$ 的设计矩阵 $\boldsymbol{\Phi}$ 混写。

高次多项式在本卡中不是“更精确颜色”的保证。它只是扩大函数族，可能降低训练集残差，却增加外推误差、噪声放大和乘性交互的不稳定性。

拟合残差应至少分解为：

$$
\mathbf{e}_i
=
\widehat{\mathbf{v}}_i-\mathbf{v}_i
=
\mathbf{e}_{i,\mathrm{model}}
+
\mathbf{e}_{i,\mathrm{noise}}
+
\mathbf{e}_{i,\mathrm{reference}},
$$

其中 $\mathbf{e}_{i,\mathrm{model}}$ 是函数族的系统性误差，$\mathbf{e}_{i,\mathrm{noise}}$ 是训练和观测随机误差，$\mathbf{e}_{i,\mathrm{reference}}$ 是目标颜色、参考仪器或转换误差。残差小并不自动说明三项都很小。

## 4. 解的性质

线性映射保持向量加法和标量乘法。若 $\boldsymbol{\epsilon}$ 为独立同方差零均值噪声，且设计矩阵满列秩，无约束最小二乘解唯一。若 $N<C+1$、若干样本线性相关，或输入通道在黑场附近被截断，设计矩阵可能秩亏；此时正则化只给出一个稳定解，不恢复未被激励的方向。

CCM 的通道混合可以校正满足线性混合模型的光谱串扰，但一般不能把所有光谱反射率造成的同色异谱误差消除。两个不同光谱分布只要在三通道读数上相同，固定 CCM 就会给出相同输出；若目标色度下二者应当不同，则仅靠三通道映射不可辨识。

仿射映射在输入为常数上加缩放时便于白平衡分析。设 $g>0$：

$$
\mathbf{M}(g\mathbf{u})+\mathbf{t}
=
g\mathbf{M}\mathbf{u}+\mathbf{t},
$$

因此偏置不随增益一起缩放。若增益变化而暗偏置也按增益缩放，必须先使用正确的物理模型，不能把 $\mathbf{t}$ 当成一个对任何曝光都固定的万能补丁。

颜色校正的可辨识性依赖参考条件。目标白点、光源、光谱样本和线性化方式任一改变，都可能使同一矩阵不再代表同一颜色映射。矩阵可逆也不代表色域可逆：即使 $\mathbf{M}$ 是方阵，许多预测值仍可能超出目标 RGB 立方体，需要单独的裁剪或色域映射。

多项式映射通常非线性，可能不保持灰度轴、白点或单调性。系数数值大时，输入轻微变化可造成较大色相变化。对自然图像的 LOOCV、按光源留出或按色域边界留出，比在同一训练色块上报告零残差更能说明推广能力。

## 5. 离散算法

```text
Algorithm 1: 带目标色块约束的线性颜色标定
1. 确认输入为线性传感器值或线性 RGB，并记录黑电平、增益和白平衡状态。
2. 采集覆盖目标光源、曝光和目标色域的样本；剔除饱和、截断和明显异常样本。
3. 对每个样本构造增广向量 u_tilde。
4. 选择线性 CCM、带正则 CCM 或多项式特征 phi(u)。
5. 以目标坐标 v 建立加权最小二乘；有输入/目标协方差时使用 GLS（或明确迹标量化），并加入白点、非负性或平滑约束。
6. 用 QR/SVD 求解；报告条件数、约束可行性和每个样本的残差。
7. 在留出样本和图像阶梯上检查未裁剪预测，再决定是否裁剪到目标色域。
8. 部署时逐像素应用映射，或对归一化颜色空间/颜色网格建立查找表并声明插值方式。
9. 输出参数来源、适用光源、输入域、目标域、裁剪规则和核验状态。
```

若使用三维查找表，必须定义输入网格的归一化坐标、格点之间的插值、色域外扩展和输出裁剪。查找表在这些操作下等价于分片插值函数，不能与未经裁剪的解析多项式混称。

## 6. 参数与尺度

主要参数包括：

- 输入通道数 $C$、目标维数 $D$、样本数 $N$ 和保留的多项式项数 $P$。
- 正则化强度 $\lambda$、样本权重 $\omega_i$ 和正则算子 $\boldsymbol{\Gamma}$。
- 白点约束、非负性约束、行和约束以及色域裁剪规则。
- 输入归一化尺度、黑电平、白电平、曝光时间、增益和光源光谱。
- 训练后的真实通道残差、留出集误差和目标色域边界覆盖率。

$\mathbf{M}$ 的系数单位取决于输入和目标的单位。若输入是归一化码值而目标是 XYZ，则系数同时吸收曝光和缩放；改变归一化尺度会改变矩阵数值。无正则时可以通过坐标变换保持同一个连续映射；加入 ridge 后，若正则没有随坐标变换同步调整，解和映射通常会改变。只有把系数、偏置和正则一起换算到新坐标，才能声称映射保持等价。不能把不同厂商在归一化、白点或颜色空间上定义的矩阵直接平均。

多项式项数随 $C$ 和阶数增长。例如完整二次特征会从线性项扩展到交叉项。项数增加后需要更多独立样本、更强正则和更严格的留出验证；这些是复杂度约束，不是重要性排序。

## 7. 复杂度与数值问题

若用 $N$ 个样本拟合 $D\times(C+1)$ 的线性映射，构造法方程的成本近似为 $O(NC^2)$，求解成本与 $C^3$ 相关；使用特征数为 $P$ 的多项式时升至 $O(NP^2+DP^3)$ 量级。逐像素应用线性矩阵为 $O(HWCD)$；多项式应用还乘以稀疏特征的计算与项数。

常见数值问题包括：

- 输入通道高度相关，导致 $\mathbf{U}^{\mathsf T}\mathbf{U}$ 条件数极差。
- 训练集只覆盖低饱和颜色，却在高饱和区域使用同一个矩阵。
- 目标色块的光谱与拍摄光源组合不匹配，产生不可辨识的色差。
- 在 sRGB 编码值上拟合应在线性光上定义的矩阵。
- 训练样本饱和或黑场截断，但拟合器把它们当作普通零均值噪声。
- 正则过强压缩通道混合，留出误差表面平滑却没有改善色相。
- 对多项式输出直接裁剪，掩盖白点、负值和目标色域问题。

应用顺序也很关键。黑电平校正、暗角校正、去马赛克、白平衡、CCM 和传递函数并非在所有 ISP 中按固定顺序排列；每改变一个位置，都应重新检查线性性、噪声分布和裁剪发生的位置。

## 8. 历史来源与关系

颜色校正与摄影滤色、三色再现、彩色电视和比色学并行发展。三通道矩阵是相机光谱响应到目标颜色坐标的局部线性近似；当传感器、滤光片和光源的理想线性响应足够接近时，它能提供可解释的一阶模型。

数字相机普及后，目标色块拟合、光谱灵敏度表征和多项式颜色校正成为计算色彩研究的常见对象。多项式模型的吸引力在于可以用简单线性最小二乘容纳部分通道串扰和非线性响应；代价是外推、过拟合和样本设计问题。具体方法的首创年份、作者和正式题录须按原始论文核验。

在现代 RAW 流水线中，白平衡增益、线性 CCM、色调曲线和局部颜色调整常被混合使用。历史术语中的“颜色校正”可能只指白平衡或简单通道缩放，也可能指经过光谱标定的完整矩阵，不能只看名称判断数学含义。

## 9. 工程选型

| 目标与约束 | 数学路线 | 必须保留的信息 |
|---|---|---|
| 可测目标色块上的线性颜色标定 | 约束最小二乘 CCM | 光源、目标坐标、黑电平、白点、残差 |
| 通道串扰的轻量近似 | 仿射矩阵或对角增益 | 是否已线性化、增益顺序、裁剪位置 |
| 相机响应存在可控非线性 | 多项式或分片线性模型 | 特征集合、正则、留出误差、定义域 |
| 固定参数下的低延迟部署 | 矩阵或 LUT | 输入域、格点、插值、外域处理 |
| 无正式标定但追求外观一致 | 经验颜色映射 | 主观目标、手工参数、适用边界 |
| 光照和反射光谱均未知 | 联合优化或光谱先验重建 | 先验、可辨识性、解的唯一性 |

矩阵、多项式、LUT 和光谱重建可以表示同一条连续映射的不同近似，但所需数据、可辨识条件和误差含义不同。工程记录应明确指出使用的是标定模型、经验校正还是优化估计。

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 灰阶出现彩色 | 白点约束、黑偏置或染色光源未处理 | 拍摄中性灰阶梯，输出各通道残差和色度坐标 |
| 高饱和色相偏差大 | 训练集未覆盖边界或多项式外推 | 按颜色区域留出，比较训练与留出误差 |
| 阴影噪声明显放大 | 矩阵条件数差或暗部逆变换放大 | 注入近黑阶梯与噪声，报告矩阵 SVD 和输出方差 |
| 不同曝光颜色不一致 | 模型缺少增益依赖或截断样本未剔除 | 保持光源不变扫描曝光，检查预测随曝光的偏移 |
| 同色块在不同光源下失配 | 固定 CCM 无法吸收光源变化 | 按光源留出样本，比较单独矩阵与联合矩阵 |
| 图像边缘出现彩色污染 | 在去马赛克前后错误应用映射 | 用细线、棋盘和单像素脉冲比较处理顺序 |
| 输出一片饱和 | 目标色域裁剪过早或逆矩阵不稳定 | 记录裁剪前预测、负值和超上限比例 |
| LUT 与矩阵结果不同 | 格点插值、外域规则或量化不同 | 在格点和格点中间输入比较解析映射与插值 |

诊断应包含中性和高饱和色块、黑到白阶梯、单通道脉冲、跨曝光序列和跨光源序列。自然图像的视觉观感不能替代这些可分解实验。

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 前序 | [Gamma、传递函数与线性光](01-10-gamma-and-transfer-functions.md) | 决定 CCM 作用于线性值还是编码值 |
| 前序 | [RGB、HSV、YCbCr 与 Lab 转换](01-16-color-space-conversions.md) | 目标坐标、白点与色差度量 |
| 前序 | [黑电平校正](01-20-black-level-correction.md) | 去除影响矩阵拟合和色相的偏置 |
| 前序 | [镜头阴影 / 暗角校正](01-22-vignetting-correction.md) | 消除位置相关通道增益 |
| 后续 | [色域映射](01-18-gamut-mapping.md) | 处理目标设备无法表示的预测颜色 |
| 同族 | 光谱灵敏度校正、白平衡矩阵 | 用一阶线性模型吸收通道串扰或光源色偏 |
| 诊断相关 | 色差校正 | 通道空间错位不能被普通 CCM 修复 |
