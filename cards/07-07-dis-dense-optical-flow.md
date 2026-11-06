---
id: 07-07
title: DIS 稠密光流
chapter: "07"
family:
  - 稠密光流
  - 逆搜索
  - 多尺度优化
status: 复核
first_published: 2016
source: Kroeger 等（2016）Fast Optical Flow Using Dense Inverse Search；题录待核验
implementations:
  - OpenCV DISOpticalFlow
  - 自定义多尺度 patch inverse search
formulation: 稀疏种子逆搜索 / 稠密插值与变分精化
---

# DIS 稠密光流

> DIS 用低成本的 patch 逆搜索在稀疏种子处估计位移，再插值和精化为稠密场。它把昂贵匹配集中在有信息的区域，适合实时工程，但种子不足、运动边界和弱纹理处的填充仍依赖额外正则化。

## 1. 问题与假设

给定两帧 $I_0,I_1$，估计稠密位移 $\mathbf d_p$。算法假设局部 patch 能提供足够约束、相邻像素运动在局部近似一致，且多尺度初值能把较深的位置带入逆搜索的局部区域。输入应有统一亮度与尺度，模型不要求全图严格平滑，但需要稠密化规则。

稀疏种子可从残差、纹理或固定网格选择；它们不是特征点检测器的同义词。边界外 patch 像素不能当作真实观测，需使用有效掩码或声明的填充。遮挡像素应通过前后向一致性另行诊断。

## 2. 数学定义

在位置 $p$ 的 patch $\mathcal P_p$ 上定义 warp 残差

$$
r_p(x;\mathbf d)=I_1(x+\mathbf d)-I_0(x),
\qquad x\in\mathcal P_p.
$$

给定当前 $\mathbf d$，Gauss-Newton 逆搜索增量为

$$
\Delta\mathbf d_p=
-\left(\sum_{x\in\mathcal P_p}
w_x\mathbf J_x^{\mathsf T}\mathbf J_x+\epsilon I\right)^{-1}
\sum_{x\in\mathcal P_p}w_x\mathbf J_x^{\mathsf T}r_p(x;\mathbf d_p),
$$

其中 $\mathbf J_x=\nabla I_1(x+\mathbf d_p)$。得到种子场 $\widehat{\mathbf d}_p$ 后，稠密化可写为

$$
\min_{\mathbf d}
\sum_p w_p\|\mathbf d_p-\widehat{\mathbf d}_p\|_2^2
+\lambda\sum_{(p,q)\in\mathcal E}\|\mathbf d_p-\mathbf d_q\|_1
+\mu\|\nabla\mathbf d_p\|_2^2 .
$$

各项权重和实际 DIS 实现中的 scouting、patch 大小及精化步骤应以参考实现为准。

## 3. 核心推导

固定当前位移，令 patch 残差沿位移方向线性化：

$$
r_p(x;\mathbf d+\Delta\mathbf d)
\approx r_p(x;\mathbf d)+\mathbf J_x\Delta\mathbf d.
$$

最小化加权平方残差即得逆搜索方程。粗层低分辨率图像先给出大位移候选，细层只需在候选附近做小增量，从而减少搜索成本。稠密阶段把可信种子传播到邻域，并在边缘处使用 TV 或中值约束保持运动跳变。

## 4. 解的性质

每个 patch 在当前点附近是局部二次问题；全图多尺度、种子选择和 TV 稠密化使目标一般非凸。patch 内运动不一致或 Hessian 病态时，逆搜索增量可能不稳定。种子场覆盖不足会导致弱纹理区域由平滑先验主导，而不是由观测决定。

结果依赖前后向一致性、金字塔和种子密度。它适合中低分辨率或受约束的实时场景，不等同于高精度全局优化。像素位移仍不是物理速度。

## 5. 离散算法

```text
1. 构建多尺度图像并计算粗层 patch 描述/梯度。
2. 用低分辨率搜索或固定网格生成位移种子。
3. 对每个种子执行若干次逆搜索增量更新。
4. 将可信种子位移插值到全图，并标记不可靠区域。
5. 用 TV、鲁棒平滑或局部加权平均进行稠密精化。
6. 上采样至细层，重复搜索和精化，输出流与置信度。
```

边界 patch 应采用有效像素权重；双线性插值及梯度计算需与金字塔重采样一致。若使用前向/后向一致性，正反向流必须共享坐标与尺度定义。

## 6. 参数与尺度

patch 半径、种子间隔、粗层搜索范围、精化迭代数和 TV 权重共同决定速度与质量。patch 越大越稳定，但跨越运动边界的风险越高。金字塔层数决定大位移上限，层间位移要按尺度正确缩放。

OpenCV 的 `preset` 会联动多个参数，不能把预设名当作论文原始参数。分辨率变化时，patch 和搜索范围通常以像素计；帧率变化则只影响物理速度换算。报告应包含分辨率、层数、patch 尺寸和平滑权重。

## 7. 复杂度与数值问题

若只在 $M$ 个种子处理 $P$ 个 patch 像素，搜索成本约为 $O(MP)$；稠密插值和固定迭代精化约为 $O(KLN)$。相比全图逐像素穷举，常数显著下降，但内存仍为 $O(N)$ 至 $O(LN)$。实际复杂度受候选数、patch 重叠和缓存影响。

常见问题是粗层种子过少、patch 跨界、梯度归一化不一致、TV 权重过大、前后向流符号不统一，以及把 OpenCV 预设当作可跨版本复现的实验配置。应查看种子覆盖、残差、前后向差异和不同 preset 的消融结果。

## 8. 历史来源与关系

Kroeger 等人在 2016 年提出 Dense Inverse Search，利用快速 patch 逆搜索生成候选，再以多尺度和稠密化获得光流。它继承了 Lucas-Kanade 的局部逆搜索思想，同时借鉴变分方法的稠密正则。与 Farneback 相比，DIS 更强调实时性和工程配置；与 TV-L1 相比，其核心加速来自种子搜索。

## 9. 工程选型

| 场景 | 选择 | 主要代价 |
|---|---|---|
| 实时视频、中等精度 | DIS | 依赖种子与预设 |
| 精细小位移 | 金字塔 LK 或鲁棒变分 | 速度较慢 |
| 强遮挡 | DIS + 前后向检查 | 模型仍无遮挡标签 |
| 可复现实验 | 固定全部参数并报告版本 | preset 不够 |

## 10. 失效场景与诊断

弱纹理、快速大位移、重复纹理和遮挡会造成种子缺失或错误传播。若输出在平坦区随机跳变，检查稠密化权重和种子覆盖率；若边缘被抹平，检查 patch 大小与 TV 权重；若结果与官方实现差异大，检查颜色转换、插值和预设展开。前后向流、残差、种子图和尺度一致性是主要诊断项。

## 11. 与其他算法的关系

局部逆搜索原理见[Lucas-Kanade 光流](07-02-lucas-kanade-optical-flow.md)，多尺度传播见[金字塔 Lucas-Kanade](07-03-pyramidal-lucas-kanade.md)。TV 精化与[DIS 稠密光流](07-07-dis-dense-optical-flow.md)实现相关，非光滑模型见[TV-L1 光流](07-05-tv-l1-optical-flow.md)。
