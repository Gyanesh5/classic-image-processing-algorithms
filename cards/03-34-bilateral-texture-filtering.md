---
id: 03-34
title: Bilateral Texture Filtering
chapter: "03"
family:
  - 纹理平滑
  - 结构保持
  - Patch Shift
status: 复核
first_published: 2014
source: Cho、Lee、Kang 与 Lee 的 Bilateral Texture Filtering；DOI 已核验
implementations:
  - 自定义 patch shift 与双边核
  - 原研究实现待核验
formulation: 离散 patch 分析 / 双边滤波
---
# Bilateral Texture Filtering
## 1. 问题与假设
Bilateral Texture Filtering（BTF）在双边滤波的值域核中加入局部 patch 分析。它先把像素移到“最能代表局部纹理且不含强结构边缘”的 patch，再用移动后的强度比较，因此同类纹理获得相近权重，而主要结构边缘仍被保留。
- 输入为目标图像 $I$，先讨论标量亮度；彩色图用向量色差或共享结构图。
- patch 大小、搜索半径和置信尺度固定；边界 patch 只比较有效像素。
- patch shift 在有限搜索域内求最小代价，图像外候选不允许。
- 局部结构分数由平滑梯度或结构张量给出；尺度与 patch 半径一致。
- 输出仍是原像素值的归一化双权重平均，patch shift 只改变范围核的自变量。
## 2. 数学定义
设 $P_p$ 为以 $p$ 为中心的 patch，$E_{\mathrm{str}}(q)$ 为平滑结构响应。定义位移能量
$$
Q_p(\delta)=
\frac{\|P_p-P_{p+\delta}\|_{2,a}^2}{|\mathcal P|}
+\gamma\,E_{\mathrm{str}}(p+\delta)
+\eta\|\delta\|_2^2,
\qquad \|\delta\|_\infty\le R.
$$
选取
$$
\delta_p=\arg\min_{\delta}Q_p(\delta),
\qquad
\widetilde I_p=I_{p+\delta_p}.
$$
BTF 权重和输出为
$$
w(p,q)=
G_{\sigma_s}(\|p-q\|_2)
G_{\sigma_r}(|\widetilde I_p-\widetilde I_q|),
\qquad
\widehat I_p=
\frac{\sum_qw(p,q)I_q}{\sum_qw(p,q)+\epsilon}.
$$
$\gamma$ 控制“避开强结构”的强度，$\eta$ 抑制不合理远移；这些参数与论文原始 patch 评分参数的对应关系待核验。
## 3. 核心推导
普通双边滤波直接用 $I_p-I_q$ 判断相似。纹理内部相邻像素可能跨越多个明暗周期，单像素差值大而被误判为边缘；结构边缘的真实强度跳变又可能小于纹理峰值。
patch shift 把像素代表值从易受相位影响的单点换成附近低结构 patch，使同类纹理的代表强度接近。随后范围核在“纹理相位”上近似不变，在主要结构两侧仍保持大差异，从而实现纹理与结构分离。
归一化分母保证常数图输出不变；若 $\delta_p=0$，BTF 退化为在 patch 选择后的普通双边滤波。
## 4. 解的性质
- 权重非负时输出是输入的凸组合；patch shift 不直接修改待平均的像素值。
- 平坦区结构分数小，常选择近零位移，接近普通双边平滑。
- 强结构附近的候选被 $E_{\mathrm{str}}$ 惩罚，减少跨结构移动。
- 位移对噪声和 patch 内容敏感，可能在同一纹理区域跳动，造成块状或闪烁。
- 搜索半径 $R$ 大时能捕获更远纹理，但误匹配和计算成本上升。
- 彩色逐通道位移可能造成通道错位；共享结构分数可减少该风险。
## 5. 离散算法
```text
Algorithm 1: BTF 可执行流程
1. 输入 I、patch 半径、搜索半径 R、sigma_s,sigma_r、gamma,eta。
2. 计算平滑结构响应 E_str，并用有效像素归一化 patch 距离。
3. 对每个像素枚举有限 delta，求 Q_p 最小者，得到 shift 与 I_tilde。
4. 在双边搜索窗内计算空间权重和基于 I_tilde 的范围权重。
5. 归一化加权原像素 I_q，输出 I_hat。
6. 记录边界、参数映射、shift 图和并列规则。
```
## 6. 参数与尺度
- $\sigma_s$ 是平均空间尺度，$\sigma_r$ 是代表强度的值域尺度；与普通双边含义相近。
- patch 半径决定纹理统计窗口，应覆盖至少一个纹理周期；太小会受单点相位影响。
- 搜索半径 $R$ 决定可寻找代表 patch 的距离，与图像像素同单位。
- $\gamma$ 必须与 $E_{\mathrm{str}}$ 的单位匹配；$\eta$ 与位移平方同单位。
- 输入归一化或颜色空间改变后，$\sigma_r$、$\gamma$ 和结构响应都要重新标定。
## 7. 复杂度与数值问题
设 patch 像素数为 $B$、位移候选数为 $S$、双边邻域数为 $K$。patch shift 约 $O(NSB)$，滤波约 $O(NK)$；总时间随 $S,B,K$ 增长，内存主要保存 shift 图、代表强度和输出。原论文的计算量高于普通双边滤波。
常见问题是边界 patch 零填充、位移重复计分、$E_{\mathrm{str}}$ 未归一化、纹理周期大于搜索半径、范围核仍用未移动强度，以及 shift 图闪烁。
## 8. 历史来源与关系
Cho、Lee、Kang 与 Lee 在 2014 年提出 Bilateral Texture Filtering，论文将其描述为对经典双边滤波值域核的 patch 分析修改。它先保留结构再平滑纹理，与 RTV、WLS 等全局正则路线形成对照。
## 9. 工程选型
| 约束 | 选择 | 代价 |
|---|---|---|
| 纹理强、结构需保留 | BTF patch shift | 搜索与 patch 成本 |
| 实时保边 | 普通双边或 Domain Transform | 纹理可能残留 |
| 离线结构分离 | RTV/WLS | 全局求解成本 |
| 视频 | 固定 shift 平滑或时域一致约束 | 可能滞后 |
## 10. 失效场景与诊断
| 现象 | 原因 | 最小诊断 |
|---|---|---|
| 纹理未去除 | $R$ 小于纹理尺度 | 增大搜索半径 |
| 主结构被抹平 | $\gamma$ 太小 | 显示 shift 跨边缘图 |
| 块状闪烁 | patch shift 不稳定 | 对相邻帧/小扰动比较 shift |
| 彩色错位 | 逐通道独立位移 | 改用共享结构图 |
## 11. 与其他算法的关系
BTF 是 [双边滤波](03-11-bilateral-filtering.md) 的 patch 引导扩展；与 [RTV](03-18-relative-total-variation.md) 都用结构/纹理分离，但 BTF 是局部滤波；与 [Local Laplacian](03-32-local-laplacian-filter.md) 相比，它不依赖多尺度金字塔。参见[符号约定](../concepts/符号与数学约定.md)。
