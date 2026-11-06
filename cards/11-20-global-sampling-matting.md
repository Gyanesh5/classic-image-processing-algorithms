---
id: "11-20"
title: Global Sampling Matting
chapter: "11"
family:
  - Alpha 抠图
  - 全局采样
  - 颜色线拟合
status: 复核
first_published: 2010s
source: Global Sampling Matting 题录待核验；候选年份见第 12 节
implementations:
  - 自定义 trimap 采样与 kd-tree 检索
  - 全局样本对代价搜索
formulation: 离散 / 样本对优化
---

# Global Sampling Matting

> Global Sampling Matting 从整个 trimap 已知前景和背景区域收集颜色样本，为每个未知像素搜索最合适的样本对，再由 alpha 合成方程计算透明度。它用全局样本降低局部窗口缺少正确前景或背景颜色的风险。

## 1. 问题与假设
给定图像 $\mathbf I$、trimap 和已知前景/背景样本集合 $\mathcal S_F,\mathcal S_B$，估计未知像素 alpha。每个未知像素至少应有一个能解释其观测的候选颜色对。

本卡假设：

- trimap 已知区域可信，前景和背景样本没有严重混入。
- 同一未知像素的局部前景和背景可由某个全局样本对近似；若真实颜色不在样本集合中，方法无法精确恢复。
- 观测遵循 alpha 合成方程；颜色距离和 alpha 投影在同一颜色空间计算。
- 样本搜索可加入空间距离、颜色相似性或局部先验，但应在代价中显式写出。
- 图像边界不额外生成样本；trimap 边界不清时，样本污染是首要风险。

## 2. 数学定义
对候选前景 $\mathbf F_s\in\mathcal S_F$ 和背景 $\mathbf B_t\in\mathcal S_B$，先求最优 alpha：

$$ \alpha_{st,i} = \operatorname{clip} \left( \frac{ (\mathbf I_i-\mathbf B_t)^\mathsf T (\mathbf F_s-\mathbf B_t) }{ \|\mathbf F_s-\mathbf B_t\|_2^2 }, 0,1 \right), \qquad \mathbf F_s\ne\mathbf B_t. $$

对应重建与颜色残差为：

$$ \widehat{\mathbf I}_{st,i} = \alpha_{st,i}\mathbf F_s +(1-\alpha_{st,i})\mathbf B_t, \qquad r_{st,i} = \|\mathbf I_i-\widehat{\mathbf I}_{st,i}\|_2^2. $$

样本对代价可写为：

$$ C_{st,i} = r_{st,i} +\tau_s d_s(i,s) +\tau_b d_b(i,t), $$

其中 $d_s,d_b$ 是可选的空间或颜色正则，$\tau_s,\tau_b\ge0$。选择：

$$ (s_i^*,t_i^*) = \arg\min_{s\in\mathcal S_F,\,t\in\mathcal S_B} C_{st,i}, \qquad \widehat\alpha_i=\alpha_{s_i^*t_i^*,i}. $$

若使用图平滑，可再把 $\widehat\alpha_i$ 当作数据项，解一个带 trimap 硬约束的图拉普拉斯系统。边界外的邻接项被省略，不能把透明边界值强加到图像外。

## 3. 核心推导
固定样本对时，把颜色线写成 $\mathbf B_t+\alpha(\mathbf F_s-\mathbf B_t)$。最小二乘投影使残差与颜色线正交：

$$ \mathbf I_i-\widehat{\mathbf I}_{st,i} \perp (\mathbf F_s-\mathbf B_t). $$

由此得到上面的 alpha 闭式解。若真实观测严格在颜色线上，且 alpha 未被截断，则残差为零；若落在 $[0,1]$ 之外，截断会产生端点误差。

全局搜索把“局部窗口里可能没有真实背景色”的问题转化为“在全局样本集合中寻找最解释当前像素的样本对”。代价较小表示颜色线和空间正则共同支持该解释，而不只是某个单独颜色接近观测。

## 4. 解的性质
- 对固定样本集合、正则权重和搜索范围，每个像素的样本对最优解可枚举得到。
- 投影 alpha 在 $[0,1]$ 内时可解释为颜色线位置；截断后应重新计算残差。
- 样本集合越完整，颜色解释能力越强，但错误样本和计算量也增加。
- 没有空间先验时，远处相似颜色可能与局部真实前景互换，产生纹理或结构错误。
- 全局逐像素选择可能产生空间噪声，需要代价平滑、图正则或邻域一致性。
- 颜色空间与白平衡不一致会直接改变残差和 alpha。

## 5. 离散算法
```text
Algorithm 1: Global sampling matting
1. 从 trimap 前景/背景区域采集可靠颜色样本。
2. 为未知像素建立候选样本集合或 kd-tree 查询规则。
3. 对每个候选 F_s、B_t，计算投影 alpha、截断后重建和代价。
4. 选择代价最小的样本对，保存 alpha、残差和端点。
5. 可选：用代价或置信度构造数据项，做图拉普拉斯平滑。
6. 固定 trimap 已知 alpha，裁剪到 [0,1] 并输出。
```

若图像很大，可先按空间块、颜色聚类或近似最近邻缩小候选集。

## 6. 参数与尺度
参数包括样本数、样本采样步长、搜索范围、颜色空间、空间正则权重和置信度阈值。空间距离 $d_s,d_b$ 若以像素为单位，需要与颜色残差的尺度匹配；在 $[0,1]$ 与 $[0,255]$ 颜色范围下不能直接复用同一组权重。

样本集合过小会漏掉真实端点，过大会增加错误匹配和 $O(S_FS_B)$ 搜索成本。对高分辨率图像，样本坐标与图像坐标必须使用同一像素中心约定。

## 7. 复杂度与数值问题
设未知像素数为 $U$，前景、背景样本数分别为 $S_F,S_B$。枚举全部样本对的朴素时间为 $O(US_FS_B)$，空间为 $O(S_F+S_B+U)$；kd-tree、聚类或局部候选筛选可降低实际查询数，但最坏界仍取决于候选对数量。图平滑额外需要 $O(IU)$ 时间。

当 $\|\mathbf F_s-\mathbf B_t\|$ 很小时，alpha 投影数值不稳定；当 alpha 经常被截断时，颜色线端点或样本空间可能错误。诊断应统计线长、残差、截断比例、样本对空间距离和 alpha 的空间跳变。

## 8. 历史来源与关系
候选清单把 Global Sampling Matting 列为 2010 年代方法，强调全局样本选择以改进局部采样不足。常见代表工作是 He、Rhemann、Rother、Tang 与 Sun 的全局采样方法，但本卡的完整题录、年份和公式对应关系仍待核验；本卡不填写 DOI。

与 [Information-Flow Matting](11-19-information-flow-matting.md) 相比，本卡显式搜索全局样本对；与 [Guided Filter 抠图](11-18-guided-filter-matting.md) 相比，它不依赖局部线性回归作为唯一解释；与 Closed-form Matting 相比，它把颜色端点选择视作离散优化。

## 9. 工程选型
| 需求 | 样本策略 | 主要代价 |
|---|---|---|
| 颜色分布复杂 | 全局多样本 | 搜索成本高 |
| 局部背景稳定 | 局部邻域样本 | 可能缺少真实端点 |
| 快速交互 | 聚类/降采样样本 | 细结构可能丢失 |
| 空间一致 alpha | 全局得分 + 图正则 | 需要额外求解 |
| 纯色背景 | 单一背景簇 | 无需全对枚举 |

## 10. 失效场景与诊断
| 现象 | 可能原因 | 最小诊断 |
|---|---|---|
| 前景/背景颜色互换 | 样本对代价歧义 | 检查 alpha 与端点颜色 |
| alpha 呈块状噪声 | 无空间一致性 | 加入邻域代价或图平滑 |
| 细发丝缺失 | 样本采样过稀 | 提高样本密度并看残差 |
| 透明区域端点错误 | trimap 样本污染 | 检查采样区域与聚类 |
| 运行时间过高 | 全对枚举 | 统计候选对数和最近邻查询 |

## 11. 与其他算法的关系
- [Information-Flow Matting](11-19-information-flow-matting.md) 强调颜色线证据的邻域传播。
- [Guided Filter 抠图](11-18-guided-filter-matting.md) 是快速局部传播路线。
- [Poisson Image Editing](11-13-poisson-image-editing.md) 负责 alpha 之后的梯度域合成，不是抠图估计器。
- trimap 和任务边界见[第 11 章](../README.md)。
