---
id: "08-13"
title: 低秩图像复原
chapter: "08"
family:
  - 矩阵分解
  - 缺失数据
  - 鲁棒先验
status: 复核
formulation: 秩约束或核范数正则
first_published: 2000s-2010s（候选范围，待核验）
source: 候选清单记为低秩图像/视频复原；具体文献待核验
implementations:
  - 核范数近端
  - 截断 SVD 与矩阵分解
---

# 低秩图像复原

> 低秩图像复原把整幅图像、视频帧集合或相似块组视为近似低秩矩阵，在缺失、噪声或稀疏干扰下恢复主结构。秩约束能表达重复行列和全局相关性，但必须明确低秩是对像素、通道还是块组成立。

相关页面：[第 08 章](../README.md)、[08-12 WNNM](08-12-wnnm.md)、[08-09 稀疏编码](08-09-sparse-coding.md)。

## 1. 问题与假设

设观测矩阵 $\mathbf Y\in\mathbb R^{m\times n}$ 来自低秩分量 $\mathbf L$，并可能含稀疏异常 $\mathbf S$、噪声或缺失掩码 $\mathbf M$。常见模型为

$$
\mathbf M\odot\mathbf Y=\mathbf M\odot(\mathbf L+\mathbf S+\mathbf N)
\quad\text{或}\quad
\mathbf Y=\mathbf L+\mathbf S.
$$

$\odot$ 是逐元素乘积。对图像，$\mathbf L$ 可能是全图、颜色通道、对齐视频帧或相似块组；不同选择导出不同算法。“图像低秩”不是自然定律，只有在全局结构或成组块确实近似秩很低时才成立。边界缺失与观测缺失应分别定义。

## 2. 数学定义

秩最小化可写为

$$
\min_{\mathbf L}\operatorname{rank}(\mathbf L)
\quad\text{s.t.}\quad
\|\mathbf M\odot(\mathbf Y-\mathbf L)\|_F\le\varepsilon,
$$

其凸松弛为

$$
\min_{\mathbf L}\|\mathbf L\|_*
+\lambda\|\mathbf S\|_1
\quad\text{s.t.}\quad
\mathbf Y=\mathbf L+\mathbf S
$$

或带缺失/噪声的

$$
\min_{\mathbf L,\mathbf S}
\frac12\|\mathbf M\odot(\mathbf Y-\mathbf L-\mathbf S)\|_F^2
+\lambda_*\|\mathbf L\|_*
+\lambda_1\|\mathbf S\|_1.
$$

$\|\mathbf L\|_*=\sum_i\sigma_i(\mathbf L)$ 是核范数，$\|\mathbf S\|_1=\sum_{i,j}|S_{ij}|$ 是稀疏惩罚。

## 3. 核心推导

核范数的近端算子为

$$
\operatorname{prox}_{\tau\|\cdot\|_*}(\mathbf Z)
=\mathbf U\operatorname{diag}(\max(\boldsymbol\sigma-\tau,0))\mathbf V^{\mathsf T},
$$

其中 $\mathbf Z=\mathbf U\operatorname{diag}(\boldsymbol\sigma)\mathbf V^{\mathsf T}$。在完整观测且 $\mathbf Y=\mathbf L+\mathbf S$ 的 RPCA 模型中，交替方向乘子法更新

$$
\mathbf L^{k+1}=\operatorname{prox}_{\mu^{-1}\lambda_*}(\mathbf Y-\mathbf S^k+\mu^{-1}\mathbf Q^k),
$$

$$
\mathbf S^{k+1}=\operatorname{prox}_{\mu^{-1}\lambda_1}(\mathbf Y-\mathbf L^{k+1}+\mu^{-1}\mathbf Q^k),
$$

再由约束残差更新对偶变量 $\mathbf Q$。缺失观测时，数据项只在 $\mathbf M=1$ 的像素上生效。

## 4. 解的性质

核范数是秩的凸包式松弛，带合适参数时可恢复低秩结构；但这依赖低秩、稀疏与采样条件。全局目标通常凸（固定权重），解可能因秩亏和尺度而不唯一。$\lambda_*$ 大时秩更低，$\lambda_1$ 大时异常更稀疏；数值变换、颜色缩放和缺失比例会改变平衡。矩阵化方式决定“低秩”的物理含义，不能跨任务混用。

## 5. 离散算法

```text
1. 定义矩阵化：图像、通道、视频帧或块组，并构造观测掩码 M。
2. 选择核范数、稀疏项和噪声模型，设定 lambda_*、lambda_1。
3. 初始化 L（例如 Y 的均值/低秩近似）和 S=0。
4. 对 L 做 SVD 软阈值，对 S 做逐元素软阈值。
5. 只在 M=1 处计算数据残差，更新乘子或最近观测投影。
6. 监控奇异值尾、稀疏度、残差和掩码内误差。
7. 输出分解、参数、矩阵化方式和边界/缺失定义。
```

对图像块组，重建后仍需重叠聚合；对视频，帧对齐误差会使运动破坏低秩性。

## 6. 参数与尺度

$\lambda_*$ 与 $\lambda_1$ 取决于矩阵尺寸、噪声和像素尺度。一个常用起点与 $\sqrt{\max(m,n)}$ 有关，但只是经验缩放，必须用验证数据校准。缺失比例高时，低秩问题可辨识性下降。若对颜色通道做不同缩放，相当于改变奇异值惩罚；应先把所有通道统一到可比较量纲。

## 7. 复杂度与数值问题

每次完整 SVD 为 $O(\min(mn^2,m^2n))$，大矩阵需随机化/截断 SVD 或因子分解；存储 $O(mn)$。核范数近端会偏向大奇异值，低对比结构可能被压掉。掩码矩阵乘法要避免把缺失当作零值；不完整数据、重复奇异值和尺度悬殊会让收敛慢或解不稳定。

## 8. 历史来源与关系

候选清单把低秩图像复原归入 2000s-2010s 的矩阵分解与缺失数据路线，具体原始工作、年份和 DOI 待核验。它连接鲁棒主成分分析、矩阵补全和低秩块去噪。WNNM 是块组上的加权核范数特例；字典学习则用少量原子表示，而不是限制矩阵秩。低秩与稀疏是两条相关但不等价的先验。

## 9. 工程选型

低秩方法适合固定相机视频背景、对齐重复帧、颜色/通道相关矩阵或强重复块组。选择矩阵化方式应先做探索性奇异值分析；若能便宜地得到低秩近似，就不要盲目上完整 RPCA。对实时任务，使用截断 SVD、增量 SVD 和分块处理，并单独处理运动或对齐误差。

## 10. 失效场景与诊断

- 主结构被压掉：核范数权重太大；检查奇异值谱和残差。
- 异常被摊入低秩分量或求解极慢：提高 $\lambda_1$ 并查看 S 图，或改用随机/截断 SVD。
- 缺失区域出现模糊：掩码数据项或初始化错误；确认只在观测处计算残差。
- 视频有重影或缺失区域变糊：先检查帧配准、掩码数据项和低秩模型。

## 11. 与其他算法的关系

[08-12 WNNM](08-12-wnnm.md) 将核范数加权并应用到相似块组；[08-09 稀疏编码](08-09-sparse-coding.md) 用字典原子表达稀疏结构。低秩分离也常与传统去雨/去反射中的层分离相连，但必须分别定义低秩层与稀疏层的物理模型。
