---
id: 11-05
title: Poisson Matting
chapter: "11"
family:
  - 梯度域抠图
  - 泊松重建
status: 复核
formulation: 梯度域积分 / PDE
first_published: 2004
source: Sun 等（2004），题录待核验
implementations:
  - 自定义 alpha 梯度积分
  - 稀疏拉普拉斯求解
---

# Poisson Matting
## 1. 问题与假设
给定图像和已知前景/背景颜色估计，利用 alpha 混合方程的梯度恢复连续 alpha。它把抠图看成带边界约束的 Poisson 重建，而不是逐像素独立阈值。
核心假设是局部前景和背景颜色变化相对于 alpha 边缘较慢，因而 alpha 的梯度主要由图像梯度决定。若前景或背景内部有明显纹理、$F\approx B$，或颜色估计跨过 alpha 边界，梯度近似会失效。

## 2. 数学定义
由
$$
I=\alpha F+(1-\alpha)B
$$
取梯度：
$$
\nabla I
=
\alpha\nabla F+(1-\alpha)\nabla B
+(F-B)\nabla\alpha.
$$
在局部平滑假设 $\nabla F\approx\nabla B\approx0$ 下，对每个空间导数用颜色差做最小二乘投影：
$$
\mathbf g
\approx
\frac{
\begin{bmatrix}
\partial_{x_1}\mathbf I^T(\mathbf F-\mathbf B)\\
\partial_{x_2}\mathbf I^T(\mathbf F-\mathbf B)
\end{bmatrix}
}{\|\mathbf F-\mathbf B\|_2^2}
\approx
\nabla\alpha.
$$
最小二乘积分目标为

$$
\min_{\alpha}
\int_{\Omega}
\left\|
\nabla\alpha-\mathbf g
\right\|_2^2\,dx,
\qquad
\alpha|_{\partial\Omega}=\alpha_0,
$$
其 Euler-Lagrange 方程为

$$
\Delta\alpha=\nabla\cdot\mathbf g.
$$

边界 $\partial\Omega$ 由 trimap 或用户标注给值；图像域外不参与积分。前景/背景估计应逐像素或局部更新，否则 $F-B$ 的误差会被积分成低频漂移。

## 3. 核心推导
离散化后在 4 邻域上最小化

$$
\sum_{(p,q)}
\left|
(\alpha_q-\alpha_p)-g_{pq}
\right|^2 ,
$$

其中 $g_{pq}$ 是颜色差分在 $\mathbf F-\mathbf B$ 上的最小二乘投影。对内部像素求导得到图拉普拉斯方程：

$$
|N_p|\alpha_p-\sum_{q\in N_p}\alpha_q
=
\sum_{q\in N_p}g_{pq}
+\text{边界项}.
$$

它把局部梯度证据融合为一个全局一致 alpha。边界值决定整体偏移；若只有梯度而没有 Dirichlet 边界，alpha 只能确定到常数。

## 4. 解的性质
- 固定 $\mathbf g$ 时，带边界项的能量为凸二次问题，通常有唯一解。
- 结果匹配梯度而非逐像素颜色，低频误差可能表现为整体透明或实心偏移。
- $F-B$ 接近零时梯度被放大，需加入置信度和正则。
- 边界标注、颜色估计和梯度积分共同决定解，不能把失败都归因于 Poisson 求解器。
- 前后景纹理违反平滑假设时，边缘可能被错误传进 alpha。

## 5. 离散算法
```text
Algorithm 1: Poisson Matting
1. 输入图像，估计局部前景 F、背景 B 和 trimap 边界。
2. 对每条像素邻接边计算 I 的差分与 F-B 的稳定估计。
3. 截断或加权不可信梯度，构造稀疏拉普拉斯系统和右端项。
4. 写入 Dirichlet 边界 alpha_0。
5. 用 CG/多重网格求解，检查残差与边界一致性。
6. 将 alpha 截断到 [0,1]，必要时重新估计 F,B。
7. 输出 alpha、梯度置信度和系统残差。
```

## 6. 参数与尺度
梯度置信度应随 $|F-B|$、局部方差和噪声调整；拉普拉斯离散尺度由像素间距决定。边界膨胀宽度要和发丝尺度匹配。多尺度积分时，粗层负责低频、细层修正边缘；每层都需重新定义 Dirichlet 边界，避免固定错误常数。

## 7. 复杂度与数值问题
设未知像素 $n$、邻接边 $e$。稀疏矩阵存储为 $O(n+e)$，CG 每轮 $O(n+e)$，总时间取决于条件数和迭代数；直接稀疏分解可能远高于此。$F-B$ 小、掩码边界长或图像噪声大时条件数变差；需限制梯度、设置 Tikhonov 正则并检查 NaN。

## 8. 历史来源与关系
Poisson Matting 把 alpha 梯度积分与古典 Poisson 重建连接，2004 年前后提出；作者名单、正式题录和 DOI 待核验。它继承 Poisson Image Editing 的梯度域思想，并与 Closed-Form Matting 的局部颜色线、Bayesian Matting 的概率模型互为补充。前序还包括 PDE 修补和梯度域融合。

## 9. 工程选型
| 需求 | 选择 | 后果 |
|---|---|---|
| 清晰自然边界 | 梯度 + Dirichlet 边界 | 连续平滑，依赖颜色估计 |
| 纹理前景 | 梯度置信度 + 局部重建 | 需更多用户交互 |
| 大图求解 | 多重网格或预条件 CG | 实现复杂，内存可控 |
| 抑制漂移 | 增加边界/数据项 | 可能削弱梯度连续性 |

## 10. 失效场景与诊断
| 症状 | 原因 | 诊断 |
|---|---|---|
| alpha 整体偏移 | 缺少可靠边界或 $F-B$ 偏置 | 固定边界重算并比较均值 |
| 纹理进入 alpha | 前背景不平滑假设失效 | 可视化梯度置信度与残差 |
| 边缘振铃 | 小分母、噪声和离散差分 | 扫描截断阈值和正则 |
| CG 收敛慢 | 掩码长、条件数高 | 记录残差、迭代数和预条件效果 |

## 11. 与其他算法的关系
入口：[第 11 章](../README.md)。与 [Poisson Image Editing 母卡](11-13-poisson-image-editing.md) 共享梯度积分；[Closed-Form Matting](11-04-closed-form-matting.md) 处理局部颜色线；[结构感知修补](10-15-structure-aware-inpainting.md) 也使用各向异性/梯度域边界。
