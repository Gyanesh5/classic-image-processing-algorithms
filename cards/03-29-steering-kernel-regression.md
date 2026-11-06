---
id: 03-29
title: Steering Kernel Regression
chapter: "03"
family:
  - 局部多项式回归
  - 自适应核
  - 结构张量
status: 复核
first_published: 待核验
source: Takeda 等关于 Steering Kernel Regression 的系列工作；题录待核验
implementations:
  - 自定义结构张量与加权最小二乘
  - 研究实现待核验
formulation: 离散局部回归 / 加权最小二乘
---
# Steering Kernel Regression
## 1. 问题与假设
Steering Kernel Regression（SKR）在每个像素邻域拟合低阶多项式曲面，并根据结构张量伸长或压扁核，使回归沿边缘而不是跨边缘收集样本。
- 观测为 $y_i=I_i$，图像在规则网格 $\Omega$ 上；彩色图可逐通道回归或共享方向核。
- 局部多项式阶数 $P$ 通常为 1 或 2；更高阶增加方差和边界敏感性。
- 邻域在边界处只使用有效像素，权重重新归一化；结构张量使用对称或夹取延拓。
- 核矩阵正定；结构张量的特征值加入稳定项，避免跨零边缘奇异。
- 目标是一个局部估计，不假设全图单一平滑尺度。
## 2. 数学定义
对中心 $x$ 和邻域点 $x_i$，令 $\Delta_i=(x_i-x)/h$。结构张量取
$$
J_i=G_\rho*\left(\nabla I_i\nabla I_i^\mathsf T\right),
\qquad
C_i=(J_i+\epsilon I)^{-1/2}.
$$
Steering 核为
$$
K_i=\frac{\sqrt{\det C_i}}{2\pi h^2}
\exp\left(-\frac12\Delta_i^\mathsf TC_i\Delta_i\right),
$$
其中 $h>0$ 是空间尺度，$\epsilon>0$ 防止平坦区矩阵奇异。局部多项式设计向量为
$$
\mathbf r_i=\left[1,\Delta_{i,1},\Delta_{i,2},
\Delta_{i,1}^2,\Delta_{i,1}\Delta_{i,2},\Delta_{i,2}^2\right]^\mathsf T.
$$
回归系数和像素估计为
$$
\widehat{\boldsymbol\beta}(x)=
\arg\min_{\boldsymbol\beta}
\sum_iK_i\left[y_i-\boldsymbol\beta^\mathsf T\mathbf r_i\right]^2,
\qquad
\widehat I(x)=\mathbf e_1^\mathsf T\widehat{\boldsymbol\beta}(x).
$$
## 3. 核心推导
对固定 $x$ 构造矩阵 $R$，其第 $i$ 行为 $\mathbf r_i^\mathsf T$，并令 $W=\operatorname{diag}(K_i)$。正规方程为
$$
R^\mathsf TWR\,\widehat{\boldsymbol\beta}
=R^\mathsf TW\mathbf y,
$$
因此 $\widehat{\boldsymbol\beta}=(R^\mathsf TWR)^{-1}R^\mathsf TW\mathbf y$，输出常数项 $\beta_0$。
当结构张量在某方向梯度大时，$C_i$ 沿该方向压低权重、沿切线扩张权重，使邻域样本更多来自同一侧结构。$h$ 控制局部尺度，$P$ 控制能拟合的几何复杂度；二者共同决定偏差与方差。
## 4. 解的性质
- 固定邻域和正定核时，加权最小二乘有唯一解；核权重非负，估计是局部观测的线性组合。
- 各向同性 $C_i=I$ 时退化为普通局部多项式核回归。
- 结构方向估计错误会把核拉向错误方向，强噪声下尤其明显。
- 阶数越高越能拟合弯曲边缘，但外推、振铃和边界噪声也越强。
- 邻域截断会破坏核的平移不变性，边缘像素的有效样本数减少。
- 彩色逐通道独立方向可能产生色边；共享亮度结构可统一方向但会丢失色度边缘。
## 5. 离散算法
```text
Algorithm 1: SKR
1. 输入 I、h、rho、epsilon、多项式阶数和邻域大小。
2. 计算平滑梯度、结构张量、特征值/特征向量与 C_i。
3. 对每个像素：
   3.1 枚举有效邻域，构造设计向量 r_i 和 steering 权重 K_i。
   3.2 累加 R^T W R 与 R^T W y。
   3.3 求解正规方程，取 beta_0 为输出。
4. 记录边界、正则化、方向和通道共享策略。
```
## 6. 参数与尺度
- $h$ 是空间尺度，单位像素；增大 $h$ 会降低方差并模糊细节。
- $\rho$ 是结构张量积分尺度，决定方向估计的空间范围。
- $\epsilon$ 相对 $J_i$ 特征值必须可追踪；若先将图像归一化，需同步改变它。
- 多项式阶数和邻域大小共同决定有效自由度；不能只增加阶数而不扩大邻域。
- sRGB 与线性光上的梯度不同，方向估计会随颜色空间改变。
## 7. 复杂度与数值问题
设邻域大小 $|\mathcal N|$、特征维数 $p$。每像素构建设计矩阵和分解约 $O(|\mathcal N|p^2+p^3)$；整图 $O(N|\mathcal N|p^2)$，内存 $O(N+|\mathcal N|p)$。方向估计的卷积另计。
常见问题是 $R^\mathsf TWR$ 病态、邻域有效点少于参数数、梯度在平坦区为零、边界样本不足、使用未平滑梯度导致方向抖动和特征向量符号跳变。
## 8. 历史来源与关系
Steering Kernel Regression 由 Takeda 等系统发展，把经典核回归、局部多项式与结构张量结合，用于去噪、去模糊和插值。它是双边滤波之外的另一条“局部方向自适应”路线。
## 9. 工程选型
| 约束 | 选择 | 代价 |
|---|---|---|
| 边缘方向强的恢复 | SKR 高阶回归 | 正规方程成本高 |
| 实时保边平滑 | 双边/导向滤波 | 局部模型较简单 |
| 需要拟合曲面 | 二阶局部多项式 | 噪声和边界敏感 |
| 彩色保结构 | 共享方向核 | 色度边缘可能丢失 |
## 10. 失效场景与诊断
| 现象 | 原因 | 最小诊断 |
|---|---|---|
| 边缘方向抖动 | 梯度未平滑或 $\rho$ 太小 | 显示方向场与核椭圆 |
| 平坦区被过度拟合 | 邻域太小或正则不足 | 输入常值噪声图 |
| 边缘出现振铃 | 阶数高且有效点少 | 降低阶数并比较 |
| 色边 | 逐通道独立核 | 比较共享亮度结构 |
## 11. 与其他算法的关系
SKR 与 [双边滤波](03-11-bilateral-filtering.md) 都用局部值域权重，但 SKR 用结构张量改变空间核；与 [Perona-Malik](03-19-perona-malik-diffusion.md) 的局部方向扩散相比，它是回归而非 PDE；与 [BM3D](03-23-bm3d.md) 的块相似性相比，它使用连续几何模型。参见[符号约定](../concepts/符号与数学约定.md)。
