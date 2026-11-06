---
id: 01-11
title: sRGB 传递函数与色彩管理
chapter: "01"
family:
  - 颜色编码
  - 色彩管理
  - 设备颜色空间
status: 复核
first_published: 1996（sRGB 提案；正式标准年份与版本待核验）
source: IEC 61966-2-1 / sRGB（版本待核验）；ICC profile 规范（版本待核验）
implementations:
  - LittleCMS
  - OpenColorIO
  - colour-science
---

# sRGB 传递函数与色彩管理

> 一个 sRGB 像素不是一个脱离上下文的 $(R,G,B)$ 三元组。它还需要编码方向、基色、白点、色域、观察条件以及是否存在嵌入 profile。本卡把 sRGB 当作一个完整的设备颜色空间来处理，而不是只复述一条 gamma 曲线。

## 1. 问题与假设

输入可能是：

- 带有 sRGB 标记的 8 位或更高位深编码 RGB。
- 已知为 sRGB 编码但元数据已经丢失的像素值。
- 源设备 profile 与目标设备 profile 已知的未编码或已编码 RGB。
- 从一个设备颜色空间到另一个设备颜色空间的转换请求。

输出是目标设备编码 RGB、线性 RGB、CIE XYZ 或 PCS 中的颜色值，具体取决于任务停在哪一步。

本卡的基本假设是：

- 输入码值、位深、通道顺序和归一化范围已知。
- 输入传递函数与颜色空间的基色、白点、色域相互独立声明。
- 需要跨白点转换时，存在明确指定的色适应方法；没有声明时不能假定唯一矩阵。
- 目标设备是否可表示源颜色需要单独判断，色域裁剪或映射策略不能被隐藏在矩阵求逆中。
- 量化、压缩和 alpha 预乘发生在明确阶段，不由 profile 名称自动解决。

sRGB 通常是显示或交换颜色编码，不应被无条件下作“场景线性辐射亮度”。对模糊、混合、去马赛克和物理光照计算，通常要先按声明的传递函数解码到线性光，再执行相应线性算子。

## 2. 数学定义

### 2.1 编码与线性光

令单通道 sRGB 编码值为 $s$，线性光值为 $l$。本卡采用编码方向：

$$
s=\mathcal E_{\mathrm{sRGB}}(l),
\qquad
l=\mathcal D_{\mathrm{sRGB}}(s).
$$

常见分段实现为：

$$
\mathcal E_{\mathrm{sRGB}}(l)=
\begin{cases}
12.92l, & 0\leq l\leq 0.0031308,\\
1.055l^{1/2.4}-0.055, & 0.0031308<l\leq 1,
\end{cases}
$$

$$
\mathcal D_{\mathrm{sRGB}}(s)=
\begin{cases}
\dfrac{s}{12.92}, & 0\leq s\leq 0.04045,\\[6pt]
\left(\dfrac{s+0.055}{1.055}\right)^{2.4},
& 0.04045<s\leq 1.
\end{cases}
$$

这些十进制常数是常见实现值；标准版本、精确分段点、分支方向和参考观察条件待正式标准核验。十进制取整使两段在接缝处和回环中只能按容差视为互逆。定义域之外的扩展、负值和 $l>1$ 的处理属于实现策略，不能自动套用上式的普通 SDR 范围。

多维编码逐通道进行：

$$
\mathbf s=
\begin{bmatrix}
s_R\\s_G\\s_B
\end{bmatrix}
=
\begin{bmatrix}
\mathcal E_{\mathrm{sRGB}}(l_R)\\
\mathcal E_{\mathrm{sRGB}}(l_G)\\
\mathcal E_{\mathrm{sRGB}}(l_B)
\end{bmatrix}.
$$

编码逐通道不等于颜色空间转换。即使三个通道都使用同一传递函数，不同基色和白点仍定义不同颜色空间。

### 2.2 从基色与白点构造 RGB 到 XYZ

设线性 RGB 的三个基色色度坐标为：

$$
(x_i,y_i),\qquad i\in\{R,G,B\},
$$

白点色度为：

$$
(x_w,y_w).
$$

在 $y_i>0$、$y_w>0$ 且三基色不共线的条件下，把每个基色写成未缩放 XYZ 方向：

$$
\mathbf p_i=
\begin{bmatrix}
x_i/y_i\\
1\\
(1-x_i-y_i)/y_i
\end{bmatrix}.
$$

把参考白归一化为 $Y_w=1$：

$$
\mathbf w=
\begin{bmatrix}
x_w/y_w\\
1\\
(1-x_w-y_w)/y_w
\end{bmatrix}.
$$

令：

$$
\mathbf P=
\begin{bmatrix}
\mathbf p_R & \mathbf p_G & \mathbf p_B
\end{bmatrix}.
$$

求缩放向量 $\mathbf k=(k_R,k_G,k_B)^{\mathsf T}$，使：

$$
\mathbf P\mathbf k=\mathbf w.
$$

若 $\mathbf P$ 可逆：

$$
\mathbf k=\mathbf P^{-1}\mathbf w.
$$

则线性 RGB 到 XYZ 的矩阵为：

$$
\mathbf M_{\mathrm{RGB}\to XYZ}
=
\mathbf P
\operatorname{diag}
\left(k_R,k_G,k_B\right).
$$

于是：

$$
\begin{bmatrix}
X\\Y\\Z
\end{bmatrix}
=
\mathbf M_{\mathrm{RGB}\to XYZ}
\begin{bmatrix}
l_R\\l_G\\l_B
\end{bmatrix}.
$$

反向映射为：

$$
\mathbf l=
\mathbf M_{\mathrm{RGB}\to XYZ}^{-1}
\begin{bmatrix}
X\\Y\\Z
\end{bmatrix},
$$

前提是矩阵非奇异且 XYZ 处于该 RGB 坐标的有意义范围。得到负的 $l_i$ 可能表示该颜色超出目标基色可表示的范围，不应在求逆前就逐通道裁剪。

常见 sRGB 实现采用约：

$$
\begin{aligned}
(x_R,y_R)&=(0.64,0.33),\\
(x_G,y_G)&=(0.30,0.60),\\
(x_B,y_B)&=(0.15,0.06),\\
(x_w,y_w)&=(0.3127,0.3290).
\end{aligned}
$$

这些值是常见实现入口，具体标准版本、取整和参考白点换算待核验。矩阵应由上述色度坐标按声明流程计算，而不是从无关空间复制一组数值。

### 2.3 色彩管理复合算子

把源设备编码值记为 $\mathbf s_{\mathrm{src}}$，目标设备编码值记为 $\mathbf s_{\mathrm{dst}}$。抽象管理链为：

$$
\mathbf s_{\mathrm{dst}}
=
\mathcal E_{\mathrm{dst}}
\circ
\mathbf M_{\mathrm{dst}\leftarrow XYZ}
\circ
\mathcal G
\circ
\mathbf A
\circ
\mathbf M_{XYZ\leftarrow \mathrm{src}}
\circ
\mathcal D_{\mathrm{src}}
\left(\mathbf s_{\mathrm{src}}\right),
$$

其中：

- $\mathcal D_{\mathrm{src}}$ 解码源传递函数。
- $\mathbf M_{XYZ\leftarrow \mathrm{src}}$ 把源线性 RGB 映射到 XYZ。
- $\mathbf A$ 是源白点到目标白点的色适应或由 profile 定义的颜色变换。
- $\mathcal G$ 是色域映射、裁剪或渲染意图对应的非线性策略。
- $\mathbf M_{\mathrm{dst}\leftarrow XYZ}$ 把目标 XYZ 映射到目标线性 RGB。
- $\mathcal E_{\mathrm{dst}}$ 编码到目标传递函数。

并非每条链都显式经过 XYZ；profile 可以用矩阵加曲线，也可以用多维查找表。上式的价值在于说明各步骤不能互相替代。一个只含传递函数的 LUT 不能定义基色，一个矩阵也不能替代白点适配和色域映射。

若使用 PCS，则设备到 PCS 的映射记作：

$$
\mathcal T_{\mathrm{src}\to PCS},
\qquad
\mathcal T_{PCS\to\mathrm{dst}},
$$

完整转换为：

$$
\mathcal T_{\mathrm{dst}\leftarrow \mathrm{src}}
=
\mathcal T_{PCS\to\mathrm{dst}}
\circ
\mathcal G
\circ
\mathcal T_{\mathrm{src}\to PCS}.
$$

这里的 PCS 选择、白点、参考观察条件和 profile 版本由色彩管理规范决定；本卡不列未核验的标准条款。

### 2.4 离散码值

给定位深 $b$，把线性光编码值 $s\in[0,1]$ 映射为整数码字：

$$
q=
\operatorname{clip}
\left(
\operatorname{round}
\left((2^b-1)s\right),
0,2^b-1
\right).
$$

反向读取：

$$
s=
\frac{q}{2^b-1}.
$$

这一定义使用完整码字区间和端点包含的均匀码值轴。视频 limited range、其他量化范围或容器整数约定需单独声明。量化发生在传递函数之后并不表示量化误差与传递函数无关；编码曲线的局部斜率决定相同码字间隔对应的线性光步长。

## 3. 核心推导

### 3.1 为什么需要分段传递函数

纯幂律编码：

$$
s=l^{1/\gamma},
\qquad
\gamma>0
$$

在 $l=0$ 附近的导数趋于无穷，有限码值难以稳定表示很暗的光强。sRGB 在零附近采用近似线性分支，在较高亮度采用幂次分支，以兼顾暗部码字分配、数值稳定和显示编码。

若编码函数可微，线性光对码值的局部灵敏度为：

$$
\frac{dl}{ds}
=
\left[
\frac{d\mathcal E}{dl}(l)
\right]^{-1}.
$$

在均匀码值步长 $\Delta s$ 下：

$$
\Delta l
\approx
\frac{dl}{ds}\Delta s.
$$

这说明相同码值差在暗部和亮部可能对应不同光强差。不能仅用 8 位码值差的统计量替代线性光误差，也不能把“码字步长更小”直接解释为视觉上等距。

### 3.2 为什么基色矩阵不能由白点单独确定

线性 RGB 的三列表示三种基色的 XYZ 方向与相对强度。仅知道白点只能约束三列缩放后的和：

$$
k_R\mathbf p_R+k_G\mathbf p_G+k_B\mathbf p_B=\mathbf w.
$$

这是一个三个方程的线性系统。若基色方向 $\mathbf p_i$ 已给出，就可以解出 $k_i$；若只有白点，则存在无穷多组基色选择。用不同基色构造出的 RGB 三元组即使白点相同，也不是同一个颜色空间。

### 3.3 为什么编码域混合会改变颜色

对两个线性光 $l_1,l_2$ 和非负权重 $\alpha$：

$$
\mathcal D
\left(
\alpha\mathcal E(l_1)+(1-\alpha)\mathcal E(l_2)
\right)
\neq
\alpha l_1+(1-\alpha)l_2
$$

除非 $\mathcal E$ 在相关区间是仿射函数或输入取特殊值。sRGB 的分段非线性使编码域平均与线性光平均不同，因此模糊、缩放、alpha 合成和物理光照混合必须声明处理域。

### 3.4 色域边界与回环

设源颜色映射到目标线性 RGB 后得到：

$$
\mathbf l_{\mathrm{dst}}
=
\begin{bmatrix}
l_R\\l_G\\l_B
\end{bmatrix}.
$$

普通 sRGB 显示范围可抽象为：

$$
\mathcal C_{\mathrm{sRGB}}
=
\left\{
\mathbf l:
0\leq l_R,l_G,l_B\leq 1
\right\}.
$$

若 $\mathbf l_{\mathrm{dst}}\notin\mathcal C_{\mathrm{sRGB}}$，不同策略会产生不同结果：

$$
\mathbf l_{\mathrm{clip}}
=
\operatorname{clip}
\left(\mathbf l_{\mathrm{dst}},0,1\right),
$$

或经过保持色相、压缩亮度或感知映射的 $\mathcal G$。逐通道裁剪简单且通常不可逆；色域映射可以保留更多可表示关系，但会改变颜色。没有一条通用规则能从 sRGB 标签推出目标渲染意图。

## 4. 解的性质

在普通 sRGB 有效区间内，传递函数的理想连续形式单调递增，因而有逆映射；十进制取整实现只在声明容差内互逆。$l=s^\gamma$ 的纯幂律与分段 sRGB 函数不是同一个映射，不能把一个的逆当作另一个的精确逆。

由基色构造的 $\mathbf M_{\mathrm{RGB}\to XYZ}$ 只有在三组基色线性独立且白点系统可解时存在。实际实现中还可能使用固定矩阵、色彩管理 profile 或优化拟合矩阵，它们与按色度坐标推导的矩阵差异要结合版本和取整核验。

跨白点转换不是一个可见颜色改变。色适应旨在保持观察条件对应关系，而不是任意缩放三个 RGB 通道；具体方法不唯一，所以未经声明不能给出唯一矩阵。

色域裁剪破坏线性性和可逆性。裁剪后回环到源空间，原先超出色域的颜色只能落到目标边界，无法恢复原来的 XYZ。即使所有矩阵都满秩，工作空间的选择仍会导致不可逆的信息损失。

profile 可以描述“设备码值如何到 PCS”和“PCS如何到设备码值”，但 profile 不是万能的图像重采样器。profile 未声明时，软件可能按默认 sRGB 解释；这一假设在源空间不同时就是错误来源。

## 5. 离散算法

```text
Algorithm 1: 带 profile 的 sRGB 输入到目标设备编码
1. 读取源码值、位深、通道顺序、源 profile 与嵌入元数据。
2. 将源码值规范到 profile 声明的范围；处理黑电平、白电平与越界值。
3. 按源传递函数 D_src 解码，得到源线性设备 RGB。
4. 用源基色/白点矩阵或源 profile 的设备到 PCS 映射得到 XYZ/PCS。
5. 按目标 profile 和渲染意图执行白点处理与色域策略 G。
6. 用目标 profile 的 PCS 到设备映射得到线性目标 RGB。
7. 检查目标色域，记录裁剪、压缩或保留超范围的策略。
8. 用目标传递函数 E_dst 编码，并按目标位深量化。
9. 如需抖动，在明确码值和感知/显示模型下执行；不得把它当作 profile 变换。
10. 写回目标码值、profile、位深、alpha 约定和图像元数据。
```

固定源/目标 profile 且输入为离散码值时，可预计算查找表。查找表应覆盖分支接缝、端点、黑色、白色、灰轴和超范围颜色。若用三维插值，插值位置可能跨过色域边界，必须在插值前后都声明裁剪策略。

## 6. 参数与尺度

主要参数和约定包括：

- sRGB 传递函数的分段点、斜率、指数、偏移和有效范围。
- 基色色度坐标、白点坐标、XYZ 归一化尺度和矩阵取整。
- 设备码值范围、黑电平、白电平、位深和整数舍入。
- 源/目标 profile 版本、设备模型、PCS、白点和观察条件。
- 色适应方法、渲染意图和色域映射函数。
- 是否保留浮点超范围值，以及 alpha 是否预乘。
- LUT 采样密度、三维插值方式、裁剪位置和缓存策略。

这些参数不是可互换的“色彩饱和度”旋钮。改变基色会改变整个颜色空间；改变白点会影响灰轴和颜色匹配；改变传递函数只改变一维数值轴；改变 profile 渲染意图会改变不可表示颜色的处理。

像素尺度通常不进入设备 profile，但图像重采样和显示尺寸会改变空间频率。与显示观察条件相关的问题必须结合像素尺寸、观看距离和显示亮度理解，不能只由色度坐标决定。

## 7. 复杂度与数值问题

解析传递函数逐像素、逐通道的时间复杂度为：

$$
O(HWC),
$$

其中 $C=3$。矩阵链每次颜色转换约为常数次乘加；LUT 方法的空间复杂度为：

$$
O(N^3)
$$

（若每轴有 $N$ 个格点），并需要三维插值。固定 sRGB 码值还可用一维 LUT 加速传递函数，但必须单独保留颜色矩阵和 profile 信息。

常见数值问题包括：

- 把纯 $\gamma=2.2$ 幂律替换分段 sRGB，而不说明差异。
- 解码两次或编码两次，造成亮度与饱和度的系统偏移。
- 对负值或 $l>1$ 直接裁剪后再做色域判断，丢失超范围信息。
- 用 sRGB 的普通范围解释 HDR、广色域或场景线性数据。
- 把 8 位码值平均后当作线性光平均。
- 在不同 RGB 空间之间直接复制矩阵，忽略基色、白点和归一化。
- 色适应矩阵不可逆或接近奇异时没有报告条件数。
- LUT 低采样与粗糙插值在阶跃处产生色带或轮廓。
- 通过透明像素的未预乘 RGB 参与插值，污染边缘颜色。
- 嵌入 profile 缺失时强行假定 sRGB，造成源空间错误。

色彩管理链的中间量可能允许负值和大于 1 的值。若每一步都裁剪，结果看似稳定却不可逆，后续无法区分超色域和真实饱和。

## 8. 历史来源与关系

sRGB 在 1990 年代被提出，目标是在网络和显示设备之间建立较一致的默认颜色交换空间。常见历史叙述把它与 Hewlett-Packard、Microsoft 及 1996 年前后的提案联系起来，具体作者、文档版本和最终标准题录待核验。IEC 61966-2-1 是该空间常被引用的标准入口，但版本、修订、观察条件与正式条款尚未在本卡完成外部核验。

更早的显示 gamma 与视频传递函数针对不同器件、传输和观察条件。sRGB 把这些经验整理为一个同时声明基色、白点、传递函数和观察条件的空间，因此“sRGB 曲线”只是该空间的一部分。

ICC 色彩管理把设备 profile、PCS、渲染意图和设备变换组织成交换机制。具体规范版本、profile 类型、标签和引用观察条件必须绑定到目标实现。本卡只使用抽象映射，不把未核验的标签名或条款编号写成稳定结论。

## 9. 工程选型

| 约束 | 数学选择 | 主要代价 |
|---|---|---|
| 默认网络图像交换 | 声明 sRGB profile 并使用分段函数 | 色域有限、超出色域需要映射 |
| 物理光照、模糊或去马赛克 | 先解码到线性光，算子后再编码 | 需要高精度与超范围处理 |
| 屏幕显示 | 用显示 profile 和观察条件做设备变换 | 色彩管理计算与元数据依赖 |
| 固定设备与固定码值 | 一维或三维 LUT | 采样误差、边界和版本锁定 |
| 高饱和宽色域内容 | 广色域工作空间加感知映射 | 目标设备不可表示颜色仍会损失 |
| 只做码值风格编辑 | 可在编码域定义操作 | 不应声称等价于线性光处理 |

工程选型必须回答两个问题：算子在哪个数值域有定义，profile 变换在 ISP/显示链的哪一步发生。若这两个问题没有答案，任何“颜色正确”比较都缺少共同参考。

## 10. 失效场景与诊断

| 现象 | 可能原因 | 最小诊断实验 |
|---|---|---|
| 黑白渐变混合后发灰或暗 | 编码域直接平均 | 比较线性光混合后在 sRGB 编码的结果 |
| 暗部出现台阶、亮部对比异常 | 位深不足、LUT 粗糙或分支常数不一致 | 输入灰阶，逐码字检查解码线性值和斜率 |
| 回环后颜色偏移 | 传递函数、裁剪或矩阵不一致 | 在浮点、同 profile、无色域裁剪下做恒等回环 |
| 灰色出现彩色 | 基色/白点矩阵、色适应或黑电平错误 | 输入中性灰阶梯，检查 $a^*,b^*$ 或色差 |
| 高饱和色变成硬色块 | 色域外值被逐通道裁剪 | 保留超范围线性 RGB，比较裁剪与色域映射 |
| 同一 PNG 在不同软件显示不同 | profile 丢失、忽略或假定不同 | 读取嵌入 profile 并比较解码后的 XYZ |
| 纹理看起来过暗/过亮 | 纹理被自动解码后又手动解码 | 用显式 LUT 与自动 sRGB 纹理各跑一次 |
| 透明边缘有黑边 | alpha 未预乘或在线性域外处理 | 透明背景合成测试 |
| 广色域图像进入窄色域后细节丢失 | 目标色域映射与裁剪策略 | 比较原始 XYZ、目标线性 RGB 和最终码值 |

诊断应包含黑、白、灰阶梯、三基色、交点色、超色域色和透明边缘。自然照片能暴露颜色问题，但无法替代这些边界样本。

## 11. 与其他算法的关系

| 关系 | 算法 | 连接点 |
|---|---|---|
| 前序概念 | [Gamma、传递函数与线性光](01-10-gamma-and-transfer-functions.md) | 通用编码、解码与线性光处理 |
| 后序 | [RGB、HSV、YCbCr 与 Lab 转换](01-16-color-space-conversions.md) | 从设备 RGB 到 XYZ、色差和视频表示 |
| 同章 | [重采样与插值](01-05-resampling-and-interpolation.md) | 在 sRGB 编码域或线性光域插值 |
| 后序 | [标量量化](01-12-scalar-quantization.md) | 编码完成后的有限码字与误差 |
| 同章 | [有序抖动](01-13-ordered-dithering.md)、[Floyd-Steinberg](01-14-floyd-steinberg-error-diffusion.md) | 降低低位深色带，但不恢复色域 |
| 共享概念 | [颜色空间与线性光](../concepts/颜色空间与线性光.md) | 基色、白点、传递函数与处理域分层 |
