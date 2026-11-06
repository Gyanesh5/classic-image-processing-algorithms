---
id: "08-09"
title: 稀疏编码
chapter: "08"
family:
  - 过完备表示
  - L1 正则
  - 凸优化
status: 复核
formulation: 基追踪 / LASSO / 非凸稀疏约束
first_published: 1990s-2000s（候选范围，待核验）
source: 候选清单记为 L1 稀疏表示；具体文献待核验
implementations:
  - 坐标下降
  - ISTA / FISTA
  - OMP
---

# 稀疏编码

> 稀疏编码用少量字典原子表示信号，在重构误差和表示代价之间取舍。固定字典下，$\ell_1$ 版本是凸的，可用软阈值、坐标下降或近端算法求解；$\ell_0$ 版本更直接但通常非凸。

相关页面：[第 08 章](../README.md)、[08-08 K-SVD](08-08-ksvd.md)、[08-10 字典学习](08-10-dictionary-learning.md)。

## 1. 问题与假设

给定字典 $\mathbf D\in\mathbb R^{d\times K}$ 和观测向量 $\mathbf y\in\mathbb R^d$，假设 $\mathbf y\approx\mathbf D\boldsymbol\alpha$，其中 $\boldsymbol\alpha\in\mathbb R^K$ 只有少量非零项。字典通常过完备 $K>d$，原子为单位范数。若用于图像块，需要先确定块大小、均值处理、边界和颜色空间；若 $d>K$，只能拟合字典张成空间。

## 2. 数学定义

LASSO（基追踪去噪）形式为

$$
\widehat{\boldsymbol\alpha}
=\arg\min_{\boldsymbol\alpha\in\mathbb R^K}
\frac12\|\mathbf y-\mathbf D\boldsymbol\alpha\|_2^2
+\lambda\|\boldsymbol\alpha\|_1.
$$

$\lambda\ge0$ 控制稀疏度。硬稀疏版本为

$$
\min_{\boldsymbol\alpha}\frac12\|\mathbf y-\mathbf D\boldsymbol\alpha\|_2^2
\quad\text{s.t.}\quad\|\boldsymbol\alpha\|_0\le T.
$$

若 $\mathbf D$ 的列归一化，$\lambda$ 与噪声水平和信号尺度有关。图像稀疏编码应对每个块独立求解，再通过重叠块平均或加权聚合重建。

## 3. 核心推导

若 $\mathbf D$ 为正交矩阵，令 $\mathbf z=\mathbf D^{\mathsf T}\mathbf y$，目标变为逐坐标的

$$
\min_{\alpha_k}\frac12(z_k-\alpha_k)^2+\lambda|\alpha_k|,
$$

闭式解为

$$
\widehat\alpha_k=\operatorname{sign}(z_k)\max(|z_k|-\lambda,0).
$$

过完备或非正交字典下，坐标下降逐一更新 $\alpha_k$，把其他原子贡献移到残差：

$$
r_{-k}=\mathbf y-\sum_{\ell\ne k}\mathbf d_\ell\alpha_\ell,
\qquad
\alpha_k\leftarrow
\frac{1}{\|\mathbf d_k\|_2^2}
\eta_{\lambda}\left(\mathbf d_k^{\mathsf T}r_{-k};\lambda\right).
$$

ISTA 则用 $\alpha^{+}=\eta_{\lambda/L}(\alpha-\frac1L\mathbf D^{\mathsf T}(\mathbf D\alpha-\mathbf y))$，$L$ 取 $\mathbf D^{\mathsf T}\mathbf D$ 的最大特征值。

## 4. 解的性质

LASSO 目标凸，但不一定严格凸；当字典原子线性相关或 $K>d$ 时，解可能不唯一。$\lambda$ 越大，非零项越少；当 $\lambda>\|\mathbf D^{\mathsf T}\mathbf y\|_\infty$ 时，零解成为最优。$\ell_0$ 问题通常非凸，OMP 只给贪心近似。稀疏解的可辨识性与字典的互相干性、支撑集条件等有关，不能用“稀疏”自动等同于真实结构。

## 5. 离散算法

```text
1. 归一化字典原子，选择 lambda 或 T，并核验 D 的维度。
2. 计算 D^T y 与 Lipschitz 常数 L 或初始化残差。
3. 选择求解器：坐标下降、ISTA/FISTA、ADMM 或 OMP。
4. 迭代更新系数，保留稀疏阈值、停止容差和最大次数。
5. 检查 KKT/对偶残差，而非只看系数变化。
6. 用 D alpha 重建块；对重叠块按覆盖权重聚合。
7. 处理图像边界块时使用掩码，避免把填充值当成可编码信号。
```

颜色块应明确是独立通道编码还是通道拼接。若通道共享支撑，可使用组稀疏；若独立编码，则可能产生颜色通道不一致。

## 6. 参数与尺度

$\lambda$ 与数据项、字典归一化和噪声方差共同决定稀疏度。固定 $T$ 更易控制复杂度但不直接对应噪声统计。字典的尺度改变会使等效 $\lambda$ 改变；原子若未单位化，坐标下降的阈值也要按列范数调整。块大小、重叠步长和聚合权重会影响重建，且应随图像分辨率一致缩放。

## 7. 复杂度与数值问题

每次乘法 $\mathbf D\boldsymbol\alpha$ 为 $O(dK)$；ISTA 的一步为 $O(dK)$，总成本依赖收敛次数。坐标下降每轮 $O(dK)$，主动集实现可更快。字典相干性高、条件数差或 $\lambda$ 极小时收敛慢。大图像块编码会产生高内存；重叠块需要额外聚合缓存。数值误差可能制造极小非零系数，应设置阈值或使用稀疏容器。

## 8. 历史来源与关系

候选清单将稀疏编码列为 1990s-2000s 的 $\ell_1$ 表示路线，具体原始题录与 DOI 待核验。它连接压缩、去噪、超分辨率和字典学习：固定字典时是稀疏编码，联合更新字典时是字典学习。Lasso、基追踪、OMP 和非负稀疏编码是不同求解与约束变体，不能互换名称。

## 9. 工程选型

坐标下降或 FISTA 适合中等字典和可调精度；OMP 适合严格限制非零个数且需要快速近似。应保存字典版本、块协议、$\lambda$ 或 $T$ 及停止准则。对去噪任务，$\lambda$ 应随噪声尺度调整；对超分辨率，训练和推理的字典、块大小和特征定义必须完全一致。

## 10. 失效场景与诊断

- 系数几乎全为零：$\lambda$ 超过 $\|\mathbf D^{\mathsf T}\mathbf y\|_\infty$；降低阈值或检查字典尺度。
- 重建过拟合噪声：$\lambda$ 太小或 $T$ 太大；增加正则并用验证块判断。
- 颜色块出现色斑：通道共享/独立策略不匹配；检查支撑集和颜色空间。
- 边界块失真：填充值参与编码；使用边界掩码或单独字典。
- 结果不收敛：字典相干性高或步长未按 $L$ 设置；检查对偶残差。

## 11. 与其他算法的关系

[08-08 K-SVD](08-08-ksvd.md) 在稀疏编码外层增加字典更新；[08-10 字典学习](08-10-dictionary-learning.md) 讨论一般交替策略。[08-07 小波收缩去噪](08-07-wavelet-shrinkage-denoising.md) 是正交基下的特殊闭式情形。低秩方法和 EPLL 可看作对块组使用不同先验。
