---
id: 03-33
title: Fast Bilateral Solver
chapter: "03"
family:
  - 双边权重优化
  - 稀疏线性系统
  - 共轭梯度
status: 复核
first_published: 2016
source: Barron 与 Poole 的 Fast Bilateral Solver；题录待核验
implementations:
  - 自定义双边亲和度与共轭梯度
  - 研究实现待核验
formulation: 离散二次优化
---
# Fast Bilateral Solver
## 1. 问题与假设
Fast Bilateral Solver（FBS）把双边滤波的邻域平滑写成一个全局二次优化，用高维滤波结构快速乘双边亲和矩阵，再通过共轭梯度求解。它常用于立体、光流、上采样和抠图边缘细化。
- 输入包括目标场 $t_i$、置信度 $c_i\ge0$ 和引导特征 $x_i$。
- 在图 $G=(\Omega,E)$ 上定义双边亲和 $a_{ij}\ge0$；图像边界外没有虚拟节点。
- 引导特征通常含二维坐标和颜色/亮度，空间、值域尺度分别归一化。
- 权重可为对称或经归一化；两种约定会改变 $L$ 的尺度，但应保持能量正半定。
- 求解是全局的，输入目标缺失处可由邻近高置信样本传播。
## 2. 数学定义
定义双边亲和和加权度：
$$
a_{ij}=
\exp\left(
-\frac{\|p_i-p_j\|_2^2}{2\sigma_s^2}
-\frac{\|x_i-x_j\|_2^2}{2\sigma_r^2}
\right),
\qquad
d_i=\sum_j a_{ij}.
$$
令 $A=(a_{ij})$，$L=D-A$ 为图拉普拉斯，$C=\operatorname{diag}(c_i)$。FBS 能量为
$$
E(\mathbf z)=
\frac12(\mathbf z-\mathbf t)^\mathsf TC(\mathbf z-\mathbf t)
+\frac{\lambda}{2}\mathbf z^\mathsf TL\mathbf z,
\qquad \lambda>0.
$$
最优解满足
$$
(C+\lambda L)\mathbf z=C\mathbf t.
$$
若采用归一化亲和 $B=D^{-1}A$，应先把能量重写成相应加权形式，不能把未归一化 $L$ 直接替换成 $I-B$ 而不说明尺度。
## 3. 核心推导
对 $E(\mathbf z+\delta)-E(\mathbf z)$ 展开，一次项为
$$
\delta^\mathsf T\left(C(\mathbf z-\mathbf t)+\lambda L\mathbf z\right),
$$
二次项为 $\frac12\delta^\mathsf T(C+\lambda L)\delta$。令一次项为零即得线性系统。
$L$ 的二次型可写成
$$
\mathbf z^\mathsf TL\mathbf z
=\frac12\sum_{i,j}a_{ij}(z_i-z_j)^2\ge0,
$$
所以加入 $C$ 后系统正半定；若置信度使每个连通分量至少有一个正权节点，则正定且唯一。
## 4. 解的性质
- 数据项拉动 $z_i$ 接近 $t_i$，拉普拉斯项鼓励双边相似节点取值接近。
- 所有 $c_i=0$ 时解在连通分量内为常数；多个分量可有多解。
- $a_{ij}$ 非负时离散最大最小值原理在适当边界下成立，输出通常不越界。
- 亲和度是全图概念；实际快速乘法通过双边网格或晶格截断或近似。
- 条件数随 $\lambda$ 和权重分布变化；低置信区域收敛较慢。
- 结果依赖引导特征的颜色空间和尺度，不能从原图双边滤波完全独立理解。
## 5. 离散算法
```text
Algorithm 1: 预条件共轭梯度 FBS
1. 输入 t、置信度 c、引导特征 x、sigma_s、sigma_r、lambda。
2. 用双边网格或晶格定义 A 的快速乘子，并计算 D=A*1。
3. 令 M=C+lambda*(D-A)，b=C*t。
4. 选择对角预条件子 P，初始化 z=t。
5. 迭代 r=b-Mz，p=P^{-1}r，直到相对残差满足阈值。
6. 输出 z；记录亲和归一化、乘子误差和停止准则。
```
## 6. 参数与尺度
- $\sigma_s,\sigma_r$ 与双边滤波含义相同，但全局能量中的 $\lambda$ 还决定平滑相对数据。
- $\lambda$ 增大时更依赖双边图，可能过度平滑；减小时更接近目标场。
- 置信度 $c_i$ 的量纲必须与 $\lambda L$ 一致；把置信度全设为 1 只适合统一数据项。
- 输入动态范围改变会改变颜色距离、权重和有效条件数。
## 7. 复杂度与数值问题
设 $N$ 为节点数，$K$ 为共轭梯度迭代数，双边乘子每次约 $O(Nq)$，其中 $q$ 依赖特征维度和晶格/网格分配。总时间约 $O(KNq)$，内存 $O(N)$ 加加速结构；迭代数由条件数而非图像尺寸唯一决定。
常见问题是亲和矩阵非对称、$D$ 漏算、系统不正定、预条件子不稳定、梯度过早停止，以及把快速乘子近似误差当作精确解。
## 8. 历史来源与关系
Barron 与 Poole 在 2016 年提出 Fast Bilateral Solver，将双边滤波的平滑关系转成可高效求解的二次优化。它用高维滤波加速图权重乘法，扩展了双边滤波用于条件场传播和边缘感知重建的方式。
## 9. 工程选型
| 约束 | 选择 | 代价 |
|---|---|---|
| 稀疏目标约束 | FBS 全局传播 | 需迭代线性求解 |
| 只要局部平滑 | 普通双边 | 无全局数据融合 |
| 高维引导 | 晶格乘子 | 近似与实现复杂 |
| 强实时 | 放宽迭代或预条件 | 残差增大 |
## 10. 失效场景与诊断
| 现象 | 原因 | 最小诊断 |
|---|---|---|
| 目标点不贴合 | 置信度太低或迭代不足 | 检查高置信点残差 |
| 全局变平 | $\lambda$ 太大 | 扫描 $\lambda$ 与能量 |
| 棋盘或振铃 | 亲和/度计算错误 | 常值引导图检查 $L1$ |
| 解不唯一 | 零置信连通分量 | 检查 $C+\lambda L$ 谱 |
## 11. 与其他算法的关系
FBS 把 [双边滤波](03-11-bilateral-filtering.md) 的局部权重变成图拉普拉斯；[双边网格](03-26-bilateral-grid.md) 和 [Permutohedral Lattice](03-27-permutohedral-lattice.md) 可加速其权重乘法；[WLS](03-16-weighted-least-squares-smoothing.md) 同样是二次优化但通常使用局部差分权重。参见[符号约定](../concepts/符号与数学约定.md)。
