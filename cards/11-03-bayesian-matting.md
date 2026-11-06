---
id: 11-03
title: Bayesian Matting
chapter: "11"
family:
  - 贝叶斯颜色模型
  - 局部采样
status: 复核
formulation: 概率生成模型 / 二次优化
first_published: 2001
source: Chuang、Curless、Salesin、Szeliski（2001），题录待核验
implementations:
  - 自定义前景/背景高斯聚类
  - alpha 一维搜索与局部最小二乘
---

# Bayesian Matting

## 1. 问题与假设

给定图像和 trimap（确定前景、确定背景、未知区域），在未知像素的邻近已知颜色中学习前景和背景分布，再联合估计 $F,B,\alpha$。相比硬阈值，它把颜色不确定性显式放进概率模型。

假设局部前景和背景颜色可分别用高斯或高斯混合近似，观测噪声为零均值，未知像素是局部颜色的线性混合。若真实前景/背景颜色高度重叠或采样窗跨过其他物体，后验会多峰。

## 2. 数学定义

定义观测模型

$$
\mathbf C=\alpha\mathbf F+(1-\alpha)\mathbf B+\eta,
\qquad
\eta\sim\mathcal N(0,\sigma_C^2I).
$$

前景和背景颜色先验取局部高斯：

$$
\mathbf F\sim\mathcal N(\mu_F,\Sigma_F),
\qquad
\mathbf B\sim\mathcal N(\mu_B,\Sigma_B).
$$

固定 $\alpha$ 时，后验在 $F,B$ 上的负对数（省略与 $F,B$ 无关项）为

$$
J(F,B)
=
(\mathbf F-\mu_F)^T\Sigma_F^{-1}(\mathbf F-\mu_F)
+
(\mathbf B-\mu_B)^T\Sigma_B^{-1}(\mathbf B-\mu_B)
+
\frac{1}{\sigma_C^2}
\|\mathbf C-\alpha\mathbf F-(1-\alpha)\mathbf B\|_2^2 .
$$

这是关于 $F,B$ 的条件二次拟合，可解出 $6\times 6$ 线性系统。比较不同 $\alpha$ 还需完整的边缘后验：

$$
p(\alpha\mid\mathbf C)\propto
p(\alpha)\int p(\mathbf C\mid\mathbf F,\mathbf B,\alpha)
p(\mathbf F)p(\mathbf B)\,d\mathbf F\,d\mathbf B.
$$

trimap 已知区域是硬边界，局部采样窗口不能穿出图像域；窗口外采用裁剪而不是零值。

## 3. 核心推导

对 $F,B$ 求一阶条件，得到带正则的加权最小二乘。把最优 $F(\alpha),B(\alpha)$ 代回条件目标得到拟合分数；比较 $\alpha$ 时还需加入 $-\log p(\alpha)$ 与边缘似然，高斯积分会贡献二次项和协方差行列式项，不能只比较拟合残差。局部颜色可分时边缘后验尖锐，颜色重叠时展宽。

## 4. 解的性质

- 固定 alpha 的 $F,B$ 子问题凸，协方差正定时有唯一解。
- alpha 的后验可能多峰，取全局最大需要合适搜索而非只看单点。
- 协方差估计对样本数和异常颜色敏感，需正则化。
- trimap 边界决定先验样本；边界画错会直接污染后验。
- 半透明物体需要足够多不同背景观测，否则颜色分解不可辨识。

## 5. 离散算法

```text
Algorithm 1: Bayesian Matting
1. 输入图像、trimap、局部窗口半径和协方差正则化。
2. 在确定前景/背景区域收集颜色样本并估计均值、协方差。
3. 对未知像素枚举 alpha 候选或做一维优化。
4. 固定 alpha 求解 F,B 的二次最小化。
5. 计算观测残差、颜色先验和条件拟合得分。
6. 补齐 alpha 先验与边缘似然后选择最高后验，输出 F,B 和置信度。
7. 对 alpha 清理时保留弱证据区域，并记录 trimap 边界误差。
```

## 6. 参数与尺度

窗口半径应大于发丝尺度但小于对象颜色变化尺度；协方差正则化 $\epsilon I$ 防止小样本奇异。噪声方差 $\sigma_C^2$ 控制数据项权重，应与真实噪声和颜色空间一致。窗口和压缩尺度相关，放大图像后不能直接复用像素半径。

## 7. 复杂度与数值问题

设未知像素 $N$、局部样本 $S$、颜色维数 $d=3$、alpha 候选数 $K$。每个候选求解 $2d\times2d$ 系统，时间约 $O(NKS d^2)$；空间为 $O(NS)$ 或按块流式处理。协方差病态、颜色溢出和异常样本会放大误差，需 Cholesky/伪逆与截断。过度平滑颜色分布会降低区分力。

## 8. 历史来源与关系

Chuang 等提出 Bayesian Matting，把局部前景/背景颜色统计与 alpha 合成结合，2001 年前后；完整题名和出版信息待核验。它承接色键和差异抠图，后续与 Closed-Form Matting 的局部线性模型、Robust Matting 的采样置信度和 KNN Matting 的非局部传播相连。

## 9. 工程选型

| 需求 | 选择 | 后果 |
|---|---|---|
| 自然图像软边 | 高斯颜色模型 + 局部窗口 | 对采样质量敏感 |
| 多色前景 | 高斯混合模型 | 聚类数与初始化复杂 |
| 快速交互 | 小窗口、少量 alpha 候选 | 颜色重叠时误差增大 |
| 高置信输出 | 保留后验分布和方差 | 内存与计算增加 |

## 10. 失效场景与诊断

| 症状 | 原因 | 诊断 |
|---|---|---|
| alpha 随机跳变 | 颜色重叠、后验多峰 | 显示后验曲线和前三个峰 |
| 边缘被同色背景吃掉 | trimap 采样污染 | 检查局部均值协方差来源 |
| 求解 NaN | 协方差奇异或分母为零 | 检查正则化矩阵条件数 |
| 发丝过度透明/实心 | 局部窗口过大或噪声权重错误 | 缩小窗口并重估 $\sigma_C$ |

## 11. 与其他算法的关系

入口：[第 11 章](../README.md)。[Closed-Form Matting](11-04-closed-form-matting.md) 用局部颜色线替代显式高斯后验；[Robust Matting](11-06-robust-matting.md) 改善坏样本；[KNN Matting](11-07-knn-matting.md) 扩展为非局部传播。
