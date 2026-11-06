---
id: 11-08
title: Spectral Matting
chapter: "11"
family:
  - 谱分解
  - 软分割基
status: 复核
formulation: 图拉普拉斯特征分解
first_published: 2008
source: Levin、Rav-Acha、Lischinski（2008），题录待核验
implementations:
  - 自定义 matting Laplacian 特征分解
  - 稀疏谱基与约束组合
---

# Spectral Matting

## 1. 问题与假设

给定图像和少量用户约束，构造 matting Laplacian 的低频特征向量，把 alpha 表示为若干全局软分割基的线性组合。它适合自动生成多层软 matte，而不只是单个二值前景。

假设图像边界和颜色结构能被 Laplacian 的少量低频模式描述；强纹理、相似颜色和多个独立物体可能被同一个低频模式混合。谱基是全局的，局部小结构需要足够多的基或额外约束。

## 2. 数学定义

令 $L$ 为 matting Laplacian，$D$ 为图度矩阵（若使用归一化版本则解广义问题）。求前 $K$ 个特征对：

$$
L\mathbf v_k=\lambda_k\mathbf v_k,
\qquad
0=\lambda_1\le\lambda_2\le\cdots\le\lambda_K .
$$

把特征向量组成矩阵 $V=[\mathbf v_1,\ldots,\mathbf v_K]$，用系数 $\mathbf c$ 表示 alpha：

$$
\boldsymbol\alpha=V\mathbf c.
$$

软分割基的平滑代价为 $ \mathbf c^TV^TLV\mathbf c$。若有组件约束，可加上

$$
\min_{\alpha,\mathbf c}
\alpha^TL\alpha
+
\lambda\|\alpha-V\mathbf c\|_2^2
+
\sum_{i\in\mathcal C}
(\alpha_i-\gamma_i)^2 .
$$

图像边界通过窗口裁剪进入 $L$；纯谱基通常没有 Dirichlet 外部边界，用户约束是 alpha 的识别边界。若做多层分量，还需约束各分量和为一或分别归一化。

## 3. 核心推导

图拉普拉斯二次形式使低频特征向量在颜色相邻处变化缓慢。选择较小的特征值相当于保留全局软边界和颜色簇，较大的特征值对应细节或噪声。给定谱基后，alpha 的估计变成低维最小二乘；若直接把每个特征向量解释为 matte，会得到正负或未归一化分量，需要非负化、稀疏化和用户约束。

## 4. 解的性质

- $L$ 对称半正定，特征值非负；小特征值模式最平滑。
- 谱基正交，但单个特征向量不天然是有效 alpha。
- 特征分解结果对图构造、窗口尺度和颜色归一化敏感。
- $K$ 太小无法表达多层边界，太大则增加噪声和计算。
- 用户约束决定基的线性组合，不能自动解决语义歧义。

## 5. 离散算法

```text
Algorithm 1: Spectral Matting
1. 构造图像 matting Laplacian L 和有效像素图。
2. 设置基数量 K，求最小的 K 个特征对。
3. 对特征向量做符号/尺度归一化，筛除退化模式。
4. 组合基并加入用户前景/背景约束。
5. 解低维最小二乘或约束 alpha 系统。
6. 生成软分量，执行非负化、稀疏化与和约束。
7. 输出基、alpha、特征值和约束残差。
```

## 6. 参数与尺度

窗口半径决定 $L$ 的局部颜色尺度；$K$ 决定全局自由度；$\lambda$ 和用户约束控制基拟合与标注忠实度。图像分辨率越大，所需基数量和小特征值求解精度可能变化。若使用归一化 Laplacian，度矩阵版本及边界处理必须与实现一致。

## 7. 复杂度与数值问题

设像素数 $N$、基数量 $K$、每像素邻接数 $r$。直接全特征分解为 $O(N^3)$，不可用于大图；Lanczos、LOBPCG 等稀疏迭代求前 $K$ 个特征向量通常每轮 $O(Nr)$，总代价取决于收敛。存储 $V$ 为 $O(NK)$。近重复特征值、图不连通和小 $K$ 会造成基不稳定。

## 8. 历史来源与关系

Spectral Matting 由 Levin、Rav-Acha、Lischinski 在 2008 年提出，利用 matting Laplacian 的谱基生成软分割；完整题录待核验。它是 Closed-Form Matting 的全局谱扩展，并与谱分割、KNN Matting、图割 alpha 传播共享图拉普拉斯结构。它不替代局部颜色采样，而是提供另一种全局表示。

## 9. 工程选型

| 需求 | 选择 | 后果 |
|---|---|---|
| 多层软分割 | 较大 $K$ + 非负组合 | 需要后处理和内存 |
| 单物体快速抠图 | 小 $K$ + 硬约束 | 细节可能不足 |
| 大图 | 稀疏迭代特征求解 | 收敛与初始化要调 |
| 交互编辑 | 低频基 + 局部修正 | 细节需额外采样 |

## 10. 失效场景与诊断

| 症状 | 原因 | 诊断 |
|---|---|---|
| 多个物体被合并 | 低频基不足或约束太少 | 增加 $K$，检查特征值间隙 |
| 出现负 alpha/振铃 | 基线性组合未加约束 | 加入非负与和约束后重解 |
| 纹理区域斑点 | 高频特征被噪声主导 | 限制 $K$，增强图平滑 |
| 求解极慢 | 全分解或 $K$ 太大 | 改用稀疏迭代并检查残差 |

## 11. 与其他算法的关系

入口：[第 11 章](../README.md)。与 [Closed-Form Matting](11-04-closed-form-matting.md) 共享 matting Laplacian；与 [KNN Matting](11-07-knn-matting.md) 共享非局部图传播；与 [Poisson Matting](11-05-poisson-matting.md) 分别从谱基和梯度域恢复 alpha。
