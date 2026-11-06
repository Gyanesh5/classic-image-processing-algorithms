---
id: 03-21
title: 全变差 TV 滤波
chapter: "03"
family:
  - 变分正则
  - 凸优化
  - 保边平滑
status: 复核
first_published: 1992
source: Rudin、Osher 与 Fatemi 的全变差去噪工作；题录待核验
implementations:
  - 自定义 primal-dual 求解
  - scikit-image denoise_tv_chambolle
formulation: 变分 / 离散凸优化
---
# 全变差 TV 滤波
## 1. 问题与假设
给定含噪图像 $f:\Omega\to\mathbb R$，估计去噪图像 $u$。默认观测模型为 $f=u+n$，其中 $n$ 是零均值噪声；TV 的数据项也可按噪声统计量替换。
本卡采用以下假设：
- $\Omega\subset\mathbb R^2$ 为有界图像域，先讨论单通道；彩色图像默认使用向量 TV，而不是逐通道独立处理。
- $u$ 属于有界变差空间，允许阶跃边缘，但不允许无界振荡。
- 边界采用 Neumann 条件 $\partial_n u=0$，避免把域外常值延拓误当作图像内容。
- 各向同性 TV 的模长是 $\|\nabla u\|_2$；除非明确注明，不把逐分量绝对值之和当作同一模型。
- $\lambda>0$ 平衡保真与总变差，单位由图像强度和空间尺度共同决定。
- 数值实现必须固定差分步长、散度伴生算子和边界规则。
## 2. 数学定义
连续 ROF 能量写为：
$$
E(u)
=
\frac12\int_\Omega (u-f)^2\,dx
+\lambda\int_\Omega \|\nabla u(x)\|_2\,dx .
$$
其 Euler-Lagrange 方程为：
$$
u-f-\lambda\nabla\cdot
\left(\frac{\nabla u}{\|\nabla u\|_2}\right)=0,
\qquad
\frac{\partial u}{\partial n}=0.
$$
为避免平坦区除零，可采用正则化 TV：
$$
\operatorname{TV}_\epsilon(u)
=
\int_\Omega\sqrt{\|\nabla u\|_2^2+\epsilon^2}\,dx ,
\qquad \epsilon>0.
$$
离散形式令 $\mathbf u,\mathbf f\in\mathbb R^N$，$K$ 为前向差分矩阵：
$$
\min_{\mathbf u}
\frac12\|\mathbf u-\mathbf f\|_2^2
+\lambda\sum_{p\in\Omega}
\sqrt{(K_x\mathbf u)_p^2+(K_y\mathbf u)_p^2+\epsilon^2}.
$$
$K_x,K_y$ 在边界处只保留有效前向边；其负伴随给出与 Neumann 条件相容的离散散度。
## 3. 核心推导
对可微 TV 项作变分，边界项因 $\partial_n u=0$ 消失，得到
$$
\frac{\delta E}{\delta u}
=
u-f-\lambda
\nabla\cdot\left(
\frac{\nabla u}{\|\nabla u\|_2}
\right)=0.
$$
令 $\mathbf p$ 近似归一化梯度，则 $\|\mathbf p\|_2\le1$，鞍点问题为：
$$
\min_{\mathbf u}\max_{\|\mathbf p_p\|_2\le\lambda}
\frac12\|\mathbf u-\mathbf f\|_2^2
+\langle K\mathbf u,\mathbf p\rangle .
$$
Chambolle-Pock 交替更新：
$$
\mathbf u^{k+1}
=
\frac{\mathbf u^k-\tau K^\mathsf T\mathbf p^k+\tau\mathbf f}
{1+\tau},
\qquad
\mathbf p^{k+1}
=
\operatorname{proj}_{\|\cdot\|_2\le\lambda}
\left(\mathbf p^k+\sigma K\bar{\mathbf u}^{k+1}\right),
$$
其中通常取 $\tau\sigma\|K\|^2<1$，$\bar{\mathbf u}$ 为惯性外推。
## 4. 解的性质
- 未正则化 TV 是凸但不必严格凸的；连续模型可退化为常值图，离散解在数据项下通常唯一。
- 总变差在分段常值图像上有限，因此允许锐利阶跃；这也导致平滑斜坡出现阶梯化。
- TV 会降低低对比度纹理，强噪声下可能产生块状结构。
- 适当参数下映具有界；最大最小值原理仍取决于离散算子和优化格式，不能仅由连续能量推断。
- 各向同性 TV 对角向边缘较公平；各向异性 TV 的方向偏差更大。
## 5. 离散算法
```text
Algorithm 1: Chambolle-Pock TV 去噪
1. 输入 f、lambda、迭代数 K、步长 tau,sigma 和 eps。
2. 初始化 u=f、u_bar=f、p=0。
3. 重复 K 次：
   3.1 g = grad(u_bar)，在边界只取有效前向差分。
   3.2 p = p + sigma*g。
   3.3 对每个像素把 p 的二维模长投影到 lambda：
       p = p * min(1, lambda/(||p||+eps))。
   3.4 u_new = (u + tau*div(p) + tau*f)/(1+tau)，
       div 使用 grad 的负伴随。
   3.5 u_bar = 2*u_new-u；更新 u=u_new。
4. 输出 u，并记录边界、eps、步长和停止准则。
```
## 6. 参数与尺度
- 输入若从 $[0,255]$ 归一化到 $[0,1]$，$\lambda$ 必须重新标定；它并非与分辨率无关。
- $\lambda$ 越大，去噪越强、阶梯和细节损失越明显；$\lambda\to0$ 时解趋近 $f$。
- $\epsilon$ 过小会使梯度归一化病态，过大则把 TV 推向二次平滑。
- 若像素间距不是 1，差分和 TV 积分都要乘相应尺度；二维梯度模长不能误用一维步长。
- 停止准则应同时检查相对能量、原始残差和更新量，不以固定迭代次数代替收敛判断。
## 7. 复杂度与数值问题
设 $N=HW$，迭代次数为 $K$，通道数为 $C$。每次 primal-dual 更新需要两次局部差分扫描，时间 $O(NC)$，内存 $O(NC)$；总时间 $O(KNC)$，通常为 $O(1/K)$ 量级的鞍点误差界。
常见问题是梯度与散度不互为负伴随、边界补零造成虚假边缘、固定小 $\epsilon$ 导致 NaN，以及把逐通道 TV 误当成向量 TV。彩色向量 TV 需先聚合通道梯度模长，再共享对偶变量。
## 8. 历史来源与关系
TV 去噪由 Rudin、Osher 与 Fatemi 在 1992 年提出，后来成为全变差复原、修补、去模糊和压缩感知的共同正则模型。其凸形式与分裂算法推动了图像逆问题中的一阶优化。
## 9. 工程选型
| 约束 | 选择 | 代价 |
|---|---|---|
| 强边缘、分段常值先验 | ROF/TV | 纹理和斜坡损失 |
| 需要快速迭代 | primal-dual 或 ADMM | 步长和停止条件敏感 |
| 需要减少阶梯 | Huber/TV-$\ell_1$ 等变体 | 不再等价于严格 TV |
| 彩色图像 | 向量 TV | 单步计算量增加，但颜色连续性更好 |
## 10. 失效场景与诊断
| 现象 | 原因 | 最小诊断 |
|---|---|---|
| 平坦区出现棋盘 | 差分/散度边界不一致 | 输入常值图，检查更新残差 |
| 纹理被抹成块 | $\lambda$ 过大 | 扫描 $\lambda$，观察 TV 与残差 |
| 边缘位置漂移 | 求解未收敛或步长过大 | 改变迭代数并比较边缘一阶矩 |
| 输出偏色 | 逐通道独立 TV | 比较向量 TV 和亮度引导版本 |
## 11. 与其他算法的关系
TV 与 [Perona-Malik 扩散](03-19-perona-malik-diffusion.md) 共享边缘保持，但前者是全局凸能量；与 [RTV](03-18-relative-total-variation.md) 相比，TV 不区分同向结构与交错纹理；与 [WLS](03-16-weighted-least-squares-smoothing.md) 相比，TV 使用 $\ell_1$ 梯度而 WLS 使用二次梯度。详见[符号约定](../concepts/符号与数学约定.md)。
