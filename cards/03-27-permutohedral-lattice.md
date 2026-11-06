---
id: 03-27
title: Permutohedral Lattice
chapter: "03"
family:
  - 高维滤波
  - 稀疏晶格
  - 双边上采样
status: 复核
first_published: 2010
source: Adams 等关于 Permutohedral Lattice 的高维滤波工作；题录待核验
implementations:
  - 自定义 splat-blur-slice 晶格
  - 高维滤波研究代码待核验
formulation: 离散高维滤波
---
# Permutohedral Lattice
## 1. 问题与假设
Permutohedral Lattice 用稀疏的 $(d+1)$ 顶点单纯形覆盖 $d$ 维特征空间，完成 splat、blur、slice，从而近似高维 Gaussian 滤波。彩色图像常用特征 $x=(p_1/\sigma_s,p_2/\sigma_s,R/\sigma_r,G/\sigma_r,B/\sigma_r)$，空间和颜色尺度共同定义邻域。
- 输入特征点 $x_i\in\mathbb R^d$，每个点带值 $f_i$ 和权重 $w_i$。
- 图像边界通过空间坐标夹取或镜像延拓；晶格不依赖矩形图像边界，但依赖有限特征范围。
- 每个点被分配到所在单纯形的 $d+1$ 个晶格顶点；权重满足和为 1。
- 模糊只在晶格邻接方向进行；核宽与特征坐标缩放共同决定有效 Gaussian 尺度。
## 2. 数学定义
设晶格顶点集合为 $\mathcal V$，点 $i$ 到顶点 $v$ 的分配权重为 $S_{vi}$。splat 定义为：
$$
A_v=\sum_iS_{vi}w_if_i,\qquad
W_v=\sum_iS_{vi}w_i.
$$
在晶格上执行可分离模糊 $B$，再 slice 回点：
$$
\widehat f_i=
\frac{\sum_vS_{vi}(BA)_v}
{\sum_vS_{vi}(BW)_v+\epsilon}.
$$
矩阵形式为
$$
\widehat f=\operatorname{diag}\left(S^\mathsf TBW\right)^{-1}S^\mathsf TBA.
$$
二维/三维晶格的邻接模糊通常沿生成方向组合；具体核权由目标 Gaussian 近似定义。
## 3. 核心推导
规则高维网格的节点数随 $d$ 指数增长，而 permutohedral lattice 的每个单纯形只有 $d+1$ 个顶点，并且节点只在实际特征附近创建。splat 把散点数据投影到晶格，blur 在稀疏邻接图上聚合，slice 使用同一组重心坐标插值回去。
整条链路是线性算子；分母的归一化保证常数输入保持常数。与双边网格相比，它不分配完整笛卡尔积网格，但构建、哈希和邻接遍历带来额外常数。
## 4. 解的性质
- 权重非负且已归一化时，输出是输入值的凸组合。
- 相邻特征映射到共享晶格顶点，远特征在稀疏图中分离；这是高维 Gaussian 的稀疏近似。
- 晶格对坐标缩放敏感；空间和颜色尺度必须按物理意义预缩放。
- 晶格模糊是可分离近似，其核可能具有方向偏差，并非任意高维各向同性 Gaussian 的精确值。
- 节点哈希与顶点顺序不影响理想数学结果，但会影响浮点舍入和并行确定性。
- 图像空间边界外没有真实样本，边缘延拓策略会影响 splat 与 slice 的对称性。
## 5. 离散算法
```text
Algorithm 1: Permutohedral splat-blur-slice
1. 输入 d 维特征 x_i、值 f_i、权重 w_i、空间/颜色尺度。
2. 查找每个 x_i 所在单纯形，计算 d+1 个重心权重。
3. 将 f_i*w_i 与 w_i splat 到对应顶点。
4. 按晶格方向对 A,W 执行多遍邻接模糊。
5. 用原重心权重 slice，A/W 得到归一化输出。
6. 输出并记录特征缩放、晶格边界和模糊核。
```
## 6. 参数与尺度
- 特征维度 $d$ 决定每点分配的顶点数；彩色空间加二维空间坐标通常使 $d=5$。
- 空间尺度 $\sigma_s$ 和颜色尺度 $\sigma_r$ 在嵌入晶格前施加；改变任一都改变距离的度量。
- 模糊遍数和核权控制近似 Gaussian 的尺度；不能把它等同于图像像素半径。
- 权重 $w_i$ 可用于置信度或采样密度校正，但会破坏朴素均匀采样下的尺度解释。
## 7. 复杂度与数值问题
固定 $d$ 时，单点查找和 splat/slice 约 $O(d^2)$，全部 $N$ 点与少量模糊遍合计通常记作 $O(Nd^2)$，空间 $O(Nd)$；常数由哈希、缓存和邻接图决定。
常见问题是特征坐标未缩放、单纯形重心之和不为 1、跨零坐标取整错误、稀疏节点溢出、浮点并列导致不同顶点分配，以及分母过小。
## 8. 历史来源与关系
Permutohedral lattice 源于高维滤波的快速算法，Adams 等的工作把 splat-blur-slice 与稀疏晶格结合。它与双边网格同属高维聚合，但存储结构更稀疏，常用于高维联合滤波和双边求解器。
## 9. 工程选型
| 约束 | 选择 | 代价 |
|---|---|---|
| 中高维特征 | Permutohedral lattice | 实现复杂、常数高 |
| 低维彩色+空间 | 双边网格可能更简单 | 网格体积大 |
| 超大数据 | 稀疏聚合与分块 | 顶点哈希和负载均衡 |
| 可微或硬件实现 | 固定顶点规则或近似 | 稀疏性受限 |
## 10. 失效场景与诊断
| 现象 | 原因 | 最小诊断 |
|---|---|---|
| 输出出现块状 | 单纯形分配或核过窄 | 对单个脉冲检查插值权重 |
| 颜色串扰 | $\sigma_r$ 过大或坐标未缩放 | 扫描尺度并打印特征距离 |
| 边缘偏暗 | 归一化分母错误 | 常值图检查 A/W |
| 结果不确定 | 浮点并列、哈希顺序或并行竞态 | 固定顶点排序后复跑 |
## 11. 与其他算法的关系
Permutohedral lattice 是 [双边网格](03-26-bilateral-grid.md) 的稀疏高维替代；其矩阵形式直接服务于 [Fast Bilateral Solver](03-33-fast-bilateral-solver.md) 的权重乘法；与 [双边滤波](03-11-bilateral-filtering.md) 共享空间/值域核。参见[符号约定](../concepts/符号与数学约定.md)。
