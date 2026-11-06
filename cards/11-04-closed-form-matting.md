---
id: 11-04
title: Closed-Form Matting
chapter: "11"
family:
  - 局部线性颜色模型
  - 图拉普拉斯正则
status: 复核
formulation: 局部线性模型 / 稀疏线性系统
first_published: 2006
source: Levin、Lischinski、Weiss（2006），题录待核验
implementations:
  - 自定义 matting Laplacian
  - 稀疏共轭梯度求解
---

# Closed-Form Matting

## 1. 问题与假设
给定图像 $I$ 和用户 scribble 或 trimap，从 alpha 合成方程估计连续透明度。核心假设是前景和背景颜色在小窗口内近似落在同一条颜色线上，因此 alpha 可以由局部颜色模型传播。

该模型适合自然图像软边，但要求局部颜色近似一维；当窗口跨越多条颜色线、强纹理或透明层叠时，局部线性假设失效。闭式指给定模型后是稀疏线性系统，不表示 alpha 与真实场景解释在所有情况下唯一。

## 2. 数学定义
在窗口 $w_j$ 内，用局部颜色线写

$$
I_i
=
\alpha_i F_j+(1-\alpha_i)B_j,
\qquad i\in w_j.
$$

等价的局部约束是

$$
I_i=\alpha_i a_j^T I_i+b_j,
$$

其中 $a_j,b_j$ 为窗口参数，并加入正则 $\varepsilon\|a_j\|_2^2$。消去 $a_j,b_j$ 后得到

$$
J(\alpha)=\alpha^T L\alpha,
$$

$L$ 为 matting Laplacian，其第 $(i,j)$ 项为

$$
L_{ij}
=
\sum_{k:(i,j)\in w_k}
\left[
\delta_{ij}
-\frac{1}{|w_k|}
\left(
1+
(I_i-\mu_k)^T
\left(\Sigma_k+\frac{\varepsilon}{|w_k|}I_3\right)^{-1}
(I_j-\mu_k)
\right)
\right].
$$

其中 $\mu_k,\Sigma_k$ 是窗口均值与颜色协方差。约束项取

$$
E(\alpha)
=
\alpha^T L\alpha
+
\lambda\sum_{i\in\mathcal C}
\left(\alpha_i-\gamma_i\right)^2 ,
$$

得到 $(L+\lambda D)\alpha=\lambda D\gamma$。若使用硬 scribble，则固定已知 alpha，仅在未知像素求解。窗口在图像边界采用裁剪或镜像，二者对应不同的有效窗口集合。

## 3. 核心推导
局部模型把每个窗口中的颜色变化表示为 alpha 的仿射函数。对 $a_j,b_j$ 最小化后，alpha 的二次代价保留为图拉普拉斯形式。图的最小特征向量对应平滑模式，用户约束选择其中符合标记的线性组合。因此闭式算法既在做边缘保持插值，也在通过 local color line 把 alpha 从标注传播到相似颜色区域。

## 4. 解的性质
- 固定窗口参数后，$L$ 对称半正定；加入约束后通常正定。
- $\varepsilon$ 控制局部颜色线的稳定性，过大趋于普通平滑，过小会噪声敏感。
- 解能保持颜色边缘，但不能保证颜色相同的不连通区域具有正确 alpha。
- 硬约束可以消除整体平移歧义，软约束的尺度由 $\lambda$ 决定。
- 图像和窗口边界改变邻接图，进而改变传播路径。

## 5. 离散算法
```text
Algorithm 1: Closed-Form Matting
1. 输入图像、约束图、窗口半径和 epsilon。
2. 为每个窗口计算均值、协方差和局部颜色线贡献。
3. 把贡献累加为稀疏 matting Laplacian L。
4. 组装软约束矩阵 D 与目标 alpha gamma，或固定硬约束。
5. 求解 (L+lambda D) alpha = lambda D gamma。
6. 将 alpha 截断到 [0,1]，保留残差与条件数诊断。
7. 输出 alpha、Laplacian 邻接统计和约束残差。
```

## 6. 参数与尺度
窗口半径通常为若干像素，$\varepsilon$ 与颜色方差尺度相关；$\lambda$ 控制软标注可信度。窗口越大，可跨过更多结构，但局部颜色线假设越弱。图像分辨率变化时，窗口半径应随物理尺度调整，$\varepsilon$ 也要按颜色方差重新校准。

## 7. 复杂度与数值问题
设像素数 $N$、窗口大小 $s$、每像素非零邻居数 $k$。构造 $L$ 约为 $O(Ns^2)$，稀疏矩阵有 $O(Nk)$ 非零元；CG 每轮为 $O(Nk)$，总时间取决于条件数和迭代数。稠密分解为 $O(N^3)$，不适合大图。常见问题是协方差奇异、$\varepsilon$ 过小、窗口越界、约束不足和颜色线交叉。

## 8. 历史来源与关系
Levin、Lischinski、Weiss 在 2006 年提出 Closed-Form Matting，把局部颜色线模型化为 matting Laplacian 和稀疏线性系统；精确题名、会议卷期与 DOI 待核验。它是传统自然图像抠图最重要的基线之一，连接 Bayesian Matting、Poisson Matting，并被 Spectral Matting、KNN Matting 和后续图拉普拉斯传播方法继承。

## 9. 工程选型
| 需求 | 选择 | 后果 |
|---|---|---|
| 自然软边 | 小窗口 matting Laplacian | 颜色线近似好，边缘保持 |
| 交互式标注 | 软 scribble + CG | 实时性与精度可调 |
| 大图内存受限 | 分块 + 重叠求解 | 块边界可能不一致 |
| 同色不连通区域 | 增加空间/非局部约束 | 传播更全局，成本增加 |

## 10. 失效场景与诊断
| 症状 | 原因 | 诊断 |
|---|---|---|
| alpha 泄漏到同色区域 | 颜色线相同但空间不连通 | 显示 Laplacian 邻接和分量 |
| 结果全灰或约束无效 | 线性系统退化或约束权重过小 | 检查 $L$ 零空间与残差 |
| 细纹理被抹平 | $\varepsilon$ 过大或窗口过大 | 扫描 $\varepsilon$ 与窗口半径 |
| 边缘出现色带 | 截断后未重估 F,B | 分离检查 alpha 与前景色 |

## 11. 与其他算法的关系
入口：[第 11 章](../README.md)。与 [Bayesian Matting](11-03-bayesian-matting.md) 都使用局部颜色统计；与 [Spectral Matting](11-08-spectral-matting.md) 共享 matting Laplacian；与 [Poisson Matting](11-05-poisson-matting.md) 分别处理颜色线与 alpha 梯度。
