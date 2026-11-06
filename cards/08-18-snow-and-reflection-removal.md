---
id: "08-18"
title: 传统去雪与去反光
chapter: "08"
family:
  - 退化建模
  - 多图层分离
  - 传统先验
status: 复核
formulation: 分层观测模型 / 稀疏与低秩先验
first_published: 2010s（候选范围，待核验）
source: 候选清单合并记为传统去雪/去反光；具体文献待核验
implementations:
  - 方向稀疏雪层
  - 低秩或梯度反光层
---

# 传统去雪与去反光

> 去雪和去反光都面对叠加或遮挡层，但层结构不同：雪条纹是局部、方向性的高亮结构，反光常沿玻璃或表面平滑且可能低秩。传统方法通过退化模型、稀疏/低秩先验和交替分离恢复背景。

相关页面：[第 08 章](../README.md)、[08-17 传统去雨层分离](08-17-traditional-deraining.md)、[08-13 低秩图像复原](08-13-low-rank-image-restoration.md)。

## 1. 问题与假设

统一写成

$$
\mathbf y=\mathbf x+\mathbf s+\mathbf n
\quad\text{或}\quad
\mathbf y=(1-\boldsymbol\alpha)\odot\mathbf x
+\boldsymbol\alpha\odot\mathbf r+\mathbf n,
$$

其中 $\mathbf x$ 是背景，$\mathbf s$ 是雪层，$\mathbf r$ 是反光层，$\boldsymbol\alpha\in[0,1]$ 是空间混合系数。雪层假设为方向性、局部稀疏或可在形状字典下表示；反光层假设为平滑、低秩、梯度稀疏，或在玻璃边界内局部一致。真实雪会遮挡并散射光，镜面反射还会有偏振和视角依赖，简单加性/alpha 混合只是近似。

## 2. 数学定义

对去雪采用

$$
\min_{\mathbf x,\mathbf s}
\frac12\|\mathbf y-\mathbf x-\mathbf s\|_2^2
+\lambda_x R_x(\mathbf x)
+\lambda_s\|\mathbf s\|_1
+\mu_s\|D_d\mathbf s\|_1,
$$

其中 $D_d$ 是沿雪条纹方向的差分。去反光可写为

$$
\min_{\mathbf x,\mathbf r}
\frac12\|\mathbf y-\mathbf x-\mathbf r\|_2^2
+\lambda_x\operatorname{TV}(\mathbf x)
+\lambda_r\|\mathbf r\|_*,
$$

若使用 alpha 混合，则需额外估计 $\boldsymbol\alpha$，并施加 $0\le\alpha\le1$。图像边界、反光区域边界和镜面掩码必须分别定义；边界外的像素不能参与低秩或方向惩罚。

## 3. 核心推导

固定干扰层后，背景子问题为

$$
\widehat{\mathbf x}
=\arg\min_{\mathbf x}
\frac12
\begin{cases}
\|\mathbf y-\mathbf x-\mathbf s\|_2^2, & \text{加性},\\
\|\mathbf y-(1-\boldsymbol\alpha)\odot\mathbf x-\boldsymbol\alpha\odot\mathbf r\|_2^2, & \text{alpha},
\end{cases}
+\lambda_x R_x(\mathbf x),
$$

可用 TV、非局部或字典先验求解。固定背景后，雪层残差 $\mathbf q=\mathbf y-\mathbf x$ 通过 $\ell_1$ 软阈值或方向字典更新；反光层通过核范数近端

$$
\operatorname{prox}_{\tau\|\cdot\|_*}(\mathbf Q)
=\mathbf U\operatorname{diag}(\max(\sigma_i-\tau,0))\mathbf V^{\mathsf T}.
$$

若混合系数未知，固定两层后对 $\alpha$ 做逐像素约束最小二乘，并投影到 $[0,1]$；或使用偏振/多曝光辅助观测。

## 4. 解的性质

层分离的解通常不唯一：把背景高频误放入雪层、把平滑反光误放入背景，都能得到相近观测。方向、稀疏和低秩先验越强，可辨识性越好，但误分离风险也越高。加性模型要求两层能量可比；alpha 模型需要额外约束，否则 $(\mathbf x,\mathbf r,\alpha)$ 存在尺度/互补解。强雪遮挡使背景像素信息缺失，任何单图方法都无法完全恢复。

## 5. 离散算法

```text
1. 判断退化类型：雪条纹、玻璃反光还是混合；定义观测范围和掩码。
2. 选择线性光或 alpha 混合空间，估计噪声和饱和区域。
3. 初始化 x=y，干扰层 s/r=0，设定方向/低秩权重。
4. 固定干扰层，用 TV/非局部/字典更新背景。
5. 固定背景，对残差做方向稀疏或核范数软阈值。
6. 若有 alpha，逐像素更新并投影到 [0,1]，再归一化。
7. 交替至能量稳定，保存各层和边界/饱和掩码。
```

图像外边界采用镜像或复制；雪层与反光层的内部边界应使用分割掩码，不能用同一块边界正则。彩色图像需明确 alpha 在通道间共享还是独立。

## 6. 参数与尺度

雪条纹方向和尺度决定方向差分与字典原子大小；反光低秩程度决定矩阵化方式和 $\lambda_r$。$\lambda_x,\lambda_s,\lambda_r$ 随噪声、动态范围和颜色空间变化，不能跨曝光直接复用。图像缩放后，雪条纹宽度、反光平滑尺度和掩码边界都要重新标定。alpha 混合中还应限制最大遮挡比例。

## 7. 复杂度与数值问题

每轮背景求解为 $O(KN)$ 或更高；雪字典编码约 $O(NdK)$，反光核范数 SVD 约 $O(\min(mn^2,m^2n))$。存储需保存背景、干扰层和 alpha。雪层饱和、反光镜面高光、强边缘和缺失掩码会让优化陷入“层交换”；SVD 重复奇异值和非唯一 alpha 会拖慢收敛。

## 8. 历史来源与关系

候选清单把传统去雪/反光合并到 2010s 的退化建模与多图层分离，具体原始工作、年份、题录和 DOI 待核验。它与去雨共享稀疏方向层模型，与低秩复原共享反光层/背景层分解。与基于深度网络的天气去除不同，本卡只讨论传统先验和可解释的层模型，不把两类方法的性能混在一起。

## 9. 工程选型

去雪应优先使用方向和尺度匹配的形态学/字典先验；去反光应利用掩码、低秩或偏振/多视角等额外信息。单图反光分离的歧义很大，工程上应把层估计与不确定掩码一起输出。若雪层已饱和，应标记不可恢复区域，而不是用强平滑制造虚假纹理。

## 10. 失效场景与诊断

- 背景高光被当成反光层：低秩权重过大；检查层图像和掩码。
- 雪点残留或纹理被抹掉：方向/尺度不匹配；调整字典和稀疏阈值。
- 颜色发灰：alpha 混合或线性光假设错误；检查通道共享。
- 分离层互换：目标多解；增加边界/幅度约束并用合成真值诊断。
- 高光完全饱和：观测缺失；标记不可恢复区并避免伪造结构。

## 11. 与其他算法的关系

[08-17 传统去雨层分离](08-17-traditional-deraining.md) 给出局部方向结构分离的基础；[08-13 低秩图像复原](08-13-low-rank-image-restoration.md) 解释反光/背景矩阵分解。两者都属于天气或遮挡层分离，但去雪的遮挡比例与去反光的 alpha 混合更需要独立掩码。
