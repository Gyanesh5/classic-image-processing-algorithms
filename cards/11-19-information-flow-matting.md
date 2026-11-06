---
id: "11-19"
title: 颜色线图传播抠图
chapter: "11"
family:
  - 颜色线传播
  - Alpha 抠图
  - 图正则
status: 复核
first_published: 待核验
source: 颜色线图传播抠图；候选清单 11-19 的原算法与题录待核验
implementations:
  - 自定义颜色线采样与图拉普拉斯求解
formulation: 离散 / 局部颜色线 + 图传播
---

# 颜色线图传播抠图

> 颜色线图传播抠图把局部可解释的颜色线信息沿图像邻域传播到未知 alpha 区域。每个像素先由前景/背景颜色端点形成 alpha 证据，再由带置信度的图正则把可靠信息扩散到相邻像素。

## 1. 问题与假设
观测满足 alpha 合成方程：

$$ \mathbf I_i = \alpha_i\mathbf F_i +(1-\alpha_i)\mathbf B_i, \qquad \alpha_i\in[0,1]. $$

trimap 把像素分为确定前景 $\mathcal F$、确定背景 $\mathcal B$ 和未知区域 $\mathcal U$。本卡假设：

- 已知区域提供可靠的前景或背景颜色样本，未知像素可以由局部颜色线或近邻样本解释。
- 颜色线 $L_i$ 连接一组候选 $\mathbf F_i,\mathbf B_i$，观测 $\mathbf I_i$ 到该线段的投影给出 alpha 证据。
- 证据越接近颜色线、线段越长且端点越稳定，置信度越高。置信度函数的具体形式属于实现选择，必须写入参数表。
- 未知区域的空间传播采用固定邻接图；若使用多尺度或长程边，应单独声明。
- 已知 alpha 通过硬约束或大权重数据项固定；边界处理不能把未知区域与图像外样本直接混同。

## 2. 数学定义
对候选颜色端点 $(\mathbf F_i,\mathbf B_i)$，若 $\mathbf F_i\ne\mathbf B_i$，观测在线段上的投影给出：

$$ \widehat\alpha_i = \operatorname{clip} \left( \frac{ (\mathbf I_i-\mathbf B_i)^\mathsf T (\mathbf F_i-\mathbf B_i) }{ \|\mathbf F_i-\mathbf B_i\|_2^2 }, 0,1 \right). $$

重建残差和垂直距离为：

$$ \mathbf e_i = \mathbf I_i -\left[ \widehat\alpha_i\mathbf F_i +(1-\widehat\alpha_i)\mathbf B_i \right], \qquad d_i=\|\mathbf e_i\|_2. $$

令置信度 $w_i=\rho(d_i,\|\mathbf F_i-\mathbf B_i\|)\ge0$。未知 alpha 的图传播能量可写为：

$$ E(\alpha) = \sum_{i\in\mathcal U} w_i(\alpha_i-\widehat\alpha_i)^2 +\lambda \sum_{(i,j)\in\mathcal E} g_{ij}(\alpha_i-\alpha_j)^2 +\mu \sum_{i\in\mathcal F\cup\mathcal B} (\alpha_i-t_i)^2, $$

其中 $t_i=1$ 对 $\mathcal F$，$t_i=0$ 对 $\mathcal B$。$g_{ij}$ 是边传导率，$(\mathcal E)$ 可只连接未知像素及其已知邻域。若把已知区域作为硬约束，则令 $\mu\to\infty$ 或从未知量中消去。

图像边界采用复制或裁剪后的有效邻接；图像外不创建未知节点。若使用周期边界，必须在能量和数据结构中一致实现。

## 3. 核心推导
对未知 alpha 求偏导，得到：

$$ \frac{\partial E}{\partial\alpha_i} = 2w_i(\alpha_i-\widehat\alpha_i) +2\lambda \sum_{j\sim i}g_{ij}(\alpha_i-\alpha_j) +2\mu(\alpha_i-t_i)\mathbf 1_{i\in\mathcal F\cup\mathcal B}. $$

令偏导为零，可组装稀疏系统：

$$ \left(W+\lambda L_g+\mu H\right)\boldsymbol\alpha = W\widehat{\boldsymbol\alpha}+\mu H\mathbf t, $$

其中 $W=\operatorname{diag}(w_i)$，$L_g$ 是边权图拉普拉斯，$H$ 是已知区域指示对角阵。若 trimap 已知值作为硬约束，则把对应行替换为单位方程，避免同时使用大 $\mu$ 导致病态。

颜色线模型解释了为什么 alpha 证据有置信度：当观测远离线段时，投影 alpha 仍存在，但颜色解释不可靠；当 $w_i=0$ 时，该像素由邻域传播决定。若所有边权为零，未知像素只能由非零 $w_i$ 或已知约束决定。

## 4. 解的性质
- 固定颜色端点、置信度和边权后，能量是凸二次型；至少一个数据项或已知约束保证解可辨识。
- 对可靠颜色线，投影 alpha 与合成方程一致；对不可解释颜色，残差应降低其影响。
- 传播结果是空间平滑的证据融合，不是对任意 alpha 都正确的物理光学解。
- 颜色端点选择错误时，图正则只会平滑错误证据，无法自动恢复真实前景。
- 过大的 $\lambda$ 会压过局部颜色线，导致细发丝和透明边缘被抹平；过小则无法穿过低置信度区域。
- 颜色空间不一致会改变距离和投影，尤其在跨色相或高光区域。

## 5. 离散算法
```text
Algorithm 1: Color-line graph propagation
1. 读取图像、trimap、颜色空间和候选样本采集规则。
2. 为每个未知像素选择 F_i、B_i 端点，计算 alpha 证据与残差。
3. 由残差、线长和样本稳定性计算置信度 w_i。
4. 建立未知像素邻接图，计算边传导率 g_ij 和 L_g。
5. 组装 (W + lambda*L_g + mu*H) alpha = W*alpha_hat + mu*H*t。
6. 求解、裁剪到 [0,1]，固定 trimap 已知值并输出。
7. 记录端点采样范围、置信度函数、边权和求解残差。
```

大规模图像可使用预条件共轭梯度、多重网格或分块求解；颜色端点采集可借助 kd-tree。

## 6. 参数与尺度
关键参数包括候选样本半径或样本数、置信度函数 $\rho$、传播强度 $\lambda$、边传导率半径和硬约束阈值。$\lambda$ 的相对意义依赖数据项权重 $w_i$；若置信度整体缩放，等效的 $\lambda$ 也会改变。

在 sRGB 中计算颜色距离与时，投影仍是代数运算，但不自动等于物理光混合。若切换到线性 RGB，端点和正则参数都应重新核验。

## 7. 复杂度与数值问题
设未知像素数为 $U$，候选端点数分别为 $S_F,S_B$，邻接边数为 $O(U)$。逐像素枚举所有端点对的最坏时间为 $O(US_FS_B)$；使用空间索引、聚类或局部筛选可降低常数和候选数。图求解每轮为 $O(U)$，总时间取决于迭代次数；存储为 $O(U+S_F+S_B)$。

当 $\mathbf F_i\approx\mathbf B_i$ 时，投影分母接近零，必须跳过该候选或增加置信度惩罚。低置信度像素过多时，系统接近无约束；应检查已知样本覆盖率、残差分布、矩阵对角项和求解残差。

## 8. 历史来源与关系
候选清单把 11-19 记为 2009 年的 Information-Flow Matting；在原始公式核验前，本卡改称“颜色线图传播抠图”，不声称复现原算法。作者、题名和正式出版信息见第 12 节待核验项。本卡不填写 DOI。

它与 Closed-form Matting 共享颜色线/局部线性思想，但本卡显式把局部证据送入图拉普拉斯传播。它与 [Guided Filter 抠图](11-18-guided-filter-matting.md) 的区别是前者更依赖局部回归和初始 alpha，后者强调候选颜色线与传播置信度。它与 [Global Sampling Matting](11-20-global-sampling-matting.md) 都使用前景/背景样本，但样本范围和代价聚合方式不同。

## 9. 工程选型
| 需求 | 模型选择 | 主要风险 |
|---|---|---|
| 细发丝传播 | 局部颜色线 + 低平滑 | 低置信度断流 |
| 大面积半透明 | 多点样本 + 全局正则 | 端点歧义 |
| 实时预览 | 降采样端点与粗图 | 细节损失 |
| 纯色背景 | 简单采样通常足够 | 不必使用复杂信息流 |
| 复杂纹理背景 | 多候选与稳健置信度 | 计算和图规模上升 |

## 10. 失效场景与诊断
| 现象 | 可能原因 | 最小诊断 |
|---|---|---|
| 未知区 alpha 全为常数 | 数据项覆盖不足 | 检查非零 $w_i$ 比例 |
| 发丝被抹平 | 图平滑过强 | 降低 $\lambda$ 并查看边权 |
| 颜色渗入 | 端点选择错误 | 可视化候选颜色线残差 |
| alpha 出现硬块 | trimap 约束过宽 | 检查已知区域腐蚀边界 |
| 求解不稳定 | 分母小或权重动态范围大 | 统计线长、残差与对角项 |

## 11. 与其他算法的关系
- [Global Sampling Matting](11-20-global-sampling-matting.md) 使用更广的样本对并做全局代价选择。
- [Guided Filter 抠图](11-18-guided-filter-matting.md) 提供局部线性回归的快速 alpha 细化。
- [Poisson Image Editing](11-13-poisson-image-editing.md) 处理合成后的梯度一致性，不估计 alpha。
- 任务与 trimap 约定见[第 11 章](../README.md)。
