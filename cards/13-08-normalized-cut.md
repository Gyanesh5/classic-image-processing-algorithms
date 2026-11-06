---
id: 13-08
title: Normalized Cut
chapter: "13"
family:
  - 谱图划分
  - 归一化割
  - 广义特征值
status: 复核
first_published: 2000
source: Shi 与 Malik（2000），题录待核验
implementations:
  - scikit-learn spectral clustering
  - 自定义稀疏 Laplacian 特征求解
formulation: 归一化图割 / 谱松弛
---

# Normalized Cut

> Normalized Cut 用割边总权除以两侧与全图的连接量，避免普通最小割偏好很小的孤立区域。精确划分是离散组合问题，工程上用归一化图拉普拉斯的前几个特征向量做连续松弛，再在谱嵌入上分割。

## 1. 问题与假设
给定无向加权图 $G=(V,E,W)$，把顶点分成两类 $A$ 和 $B=V\setminus A$。顶点可以代表像素、超像素或任意样本，边权表示颜色、空间距离或局部相似性。

假设 $W$ 非负且对称，图连通或各连通分量单独处理。图像外不创建顶点；像素图通常只连接邻域或近邻，若直接稠密连接，内存和特征求解代价会急剧增加。归一化割的“面积”是连接权重体积，不是像素几何面积。

## 2. 数学定义
割和连接量定义为

$$
\operatorname{cut}(A,B)=\sum_{i\in A,j\in B}w_{ij},
\qquad
\operatorname{assoc}(A,V)=\sum_{i\in A,j\in V}w_{ij}.
$$

归一化割准则为

$$
\operatorname{Ncut}(A,B)=
\frac{\operatorname{cut}(A,B)}{\operatorname{assoc}(A,V)}+
\frac{\operatorname{cut}(A,B)}{\operatorname{assoc}(B,V)}.
$$

令 $W=(w_{ij})$、度矩阵 $D=\operatorname{diag}(d_i)$ 且 $d_i=\sum_jw_{ij}$，$L=D-W$。令 $b=\operatorname{assoc}(A,V)/\operatorname{assoc}(B,V)$，二分类指示向量取 $x\in\{1,-b\}^N$，从而 $x^\top D\mathbf 1=0$。松弛后求

$$
\min_{x\ne0}\frac{x^\top L x}{x^\top D x},
\qquad
\mathbf1^\top D x=0.
$$

图像边界的权重缺失被视为“图外无连接”；不应把填充像素误当成真实零相似顶点。

## 3. 核心推导
对二值指示向量 $x$，有

$$
x^\top Lx=(1+b)^2\operatorname{cut}(A,B),
\qquad
x^\top Dx=(1+b)\operatorname{assoc}(A,V).
$$

直接松弛得到广义特征值问题

$$
Lx=\lambda Dx.
$$

其第一个非平凡特征向量 $x$ 给出二分类松弛。若改解对称归一化问题 $L_{\mathrm{sym}}v=\lambda v$，其中 $L_{\mathrm{sym}}=D^{-1/2}LD^{-1/2}$，则恢复 $x=D^{-1/2}v$。将特征值排序并在多个阈值处扫描 Ncut 代价，可选择近似离散划分。

## 4. 解的性质
- $L$ 半正定，零特征值数等于图的连通分量数。
- 连续特征向量不直接给出二值分割，必须再做阈值、符号或聚类。
- 结果对边权尺度、邻接半径和颜色空间敏感。
- 图不连通时，小特征向量可能只描述一个孤立分量，不能盲目解释为语义物体。
- 谱松弛是近似；阈值扫描也不是对所有离散划分的全局保证。

## 5. 离散算法
```text
Algorithm 1: Two-way Normalized Cut
1. 构造对称非负权重 W，并移除零度和重复边。
2. 计算度 d=D*1，形成稀疏 Laplacian L=D-W。
3. 求广义特征问题 L*x = lambda*D*x 的前两个特征对；若解 L_sym*v = lambda*v，则取 x=D^(-1/2)*v。
4. 取第一个非平凡特征向量 x，按 x 的排序或若干阈值扫描候选划分。
5. 对每个候选计算 Ncut，选最小代价并记录阈值。
6. 若需多类，保存前 k 个特征向量后做归一化聚类。
```

像素图较大时，可将局部邻域图先聚合为超像素，但这一步引入额外近似。

## 6. 参数与尺度
相似度 $w_{ij}=\exp(-d_{ij}^2/\sigma^2)$ 中，$\sigma$ 的单位与特征距离一致；空间距离和颜色距离通常需要不同带宽。邻接半径以像素或物理长度表示，分辨率改变后应重设。多通道颜色和纹理特征应先标准化，否则某个大尺度通道会支配 $W$。

## 7. 复杂度与数值问题
设顶点数 $N$、边数 $m$。构造图和 Laplacian 为 $O(N+m)$；稠密全特征分解最坏为 $O(N^3)$。稀疏 Lanczos、LOBPCG 等求前 $k$ 个特征对的成本依赖谱间隙和迭代数，通常每轮约 $O(m)$，内存为 $O(Nk+m)$。阈值扫描若排序为 $O(N\log N)$。

风险包括零度顶点、近重复特征值、权重未对称、归一化方式混用，以及在过大的像素图上构造稠密 $W$。诊断时检查连通分量数、特征值间隙、正负特征向量和 Ncut 代价。

## 8. 历史来源与关系
Shi 与 Malik 在 2000 年提出 Normalized Cuts and Image Segmentation，将归一化割与图拉普拉斯特征问题联系起来；完整卷期和页码待核验。本卡不填写 DOI。后续谱聚类文献进一步讨论了归一化 Laplacian、随机游走解释和 $k$ 类扩展。

Normalized Cut 与 [谱聚类](13-17-spectral-clustering.md)共享特征分解框架，与 [Graph Cuts 分割](13-09-graph-cuts.md)共享图划分语言，但后者通常直接优化离散能量，本卡先做连续谱松弛。

## 9. 工程选型
| 需求 | 选择 | 主要代价 |
|---|---|---|
| 小图精确二分类 | 稠密特征分解 | 可解释但不适合大图 |
| 大图近似分割 | 稀疏近邻图 + Lanczos | 收敛和参数敏感 |
| 超像素层级 | 局部图划分 | 上游粒度决定上限 |
| 多类分割 | $k$ 个特征向量 + 聚类 | 需要选择 $k$ |

## 10. 失效场景与诊断
| 症状 | 可能原因 | 最小诊断 |
|---|---|---|
| 分出一个极小区域 | 权重或邻接过密 | 查看 assoc 与边权分布 |
| 特征向量噪声大 | 谱间隙小或图连通 | 打印特征值和残差 |
| 多类结果不稳定 | $k$ 选择或归一化错误 | 比较 eigengap 与聚类目标 |
| 内存耗尽 | 稠密像素图 | 改为稀疏邻接或超像素 |

## 11. 与其他算法的关系
章节入口见[第 13 章](../README.md)。本卡是[谱聚类](13-17-spectral-clustering.md)在二分类归一化割上的具体形式；与 [Graph Cuts 分割](13-09-graph-cuts.md)相比，一个通过谱松弛近似离散划分，一个通过子模能量的最小割精确求解二值标记。
