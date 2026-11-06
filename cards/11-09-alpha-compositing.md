---
id: 11-09
title: Alpha 混合
chapter: "11"
family:
  - 透明度合成
  - Porter-Duff
status: 复核
formulation: 逐像素线性混合
first_published: 1984
source: Porter、Duff（1984），题录待核验
implementations:
  - 自定义预乘 alpha 合成
  - OpenCV/Pillow 合成流程
---

# Alpha 混合

## 1. 问题与假设

给定前景颜色 $F$、前景透明度 $\alpha$ 和背景颜色 $B$，计算合成像素。Alpha 表示覆盖比例，可把图像、文字、粒子或软抠图结果叠加到另一图像上。

基本假设是每个像素是前景和背景颜色的线性混合，$\alpha\in[0,1]$ 且颜色在线性光空间。若在 sRGB 编码值上直接线性混合，暗部和高光边缘可能不物理一致；若 alpha 未预乘，重复合成还可能出现光晕。

## 2. 数学定义

非预乘 alpha 的 over 合成为

$$
C_o=\alpha F+(1-\alpha)B,
\qquad
\alpha_o=\alpha,
$$

若背景本身也有透明度 $\alpha_b$，完整的 over 规则是

$$
\alpha_o=\alpha+(1-\alpha)\alpha_b,
\qquad
C_o=
\frac{\alpha F+(1-\alpha)\alpha_bB}
{\max(\epsilon,\alpha_o)}.
$$

预乘形式令 $F'=\alpha F$、$B'=\alpha_bB$，则

$$
C'_o=F'+(1-\alpha)B',
\qquad
\alpha_o=\alpha+(1-\alpha)\alpha_b.
$$

定义域是像素网格 $\Omega$，alpha 在图像边界外通常取零或按画布延拓；若采用周期/镜像画布，必须显式说明。背景覆盖不到的位置不能假定为黑色，否则会污染边缘颜色。

## 3. 核心推导

把像素颜色看成有限面积上的覆盖积分，alpha 是前景覆盖比例，over 运算来自优先级顺序：前景先覆盖部分背景，剩余 $(1-\alpha)$ 面积看到背景。预乘把颜色与覆盖率合并，使 over 变成线性加权，并保证嵌套合成满足结合律。重复对同一前景做合成相当于多次覆盖，不等于一次 alpha 乘法。

## 4. 解的性质

- $\alpha=0$ 返回背景，$\alpha=1$ 返回前景；中间值为连续插值。
- 非预乘 over 对前景和背景顺序不交换，符合遮挡语义。
- 预乘 over 满足结合律，适合多层合成和缓存。
- 线性光、编码光和色调映射空间中的结果不同。
- 图像边界和画布 alpha 决定是否出现黑边或透明色污染。

## 5. 离散算法

```text
Algorithm 1: Alpha Compositing
1. 统一颜色空间与 alpha 表示，检查是否预乘。
2. 把前景和背景颜色转换到同一线性光空间。
3. 若为预乘，计算 C' = F' + (1-alpha)B'。
4. 若为非预乘，计算 C = alpha F + (1-alpha)B。
5. 更新输出 alpha；对 alpha=0 的单色分量使用安全除法。
6. 截断到有效范围，再转换回目标显示空间。
7. 输出非预乘颜色、alpha 和中间覆盖掩码。
```

## 6. 参数与尺度

Alpha 无量纲，范围为 $[0,1]$；颜色应与其编码空间一致。混合参数通常不是可调阈值，而是由抠图、掩码或几何覆盖决定。缩放图像时，alpha 需要与颜色一起重采样；对预乘颜色先重采样、再除以 alpha 可避免边缘变暗。

## 7. 复杂度与数值问题

逐像素合成通常为 $O(HWC)$，额外存储为 $O(HW)$。主要问题是 alpha 与颜色未预乘配对、重叠区域重复乘法、$\alpha_o=0$ 除零、低 alpha 下的量化和高光截断。幂等性应通过“把目标替换为源”而不是把同一源覆盖两次来实现。

## 8. 历史来源与关系

Porter 与 Duff 在 1984 年系统化数字图像合成算子，over 是其中最基本的规则；正式题录待核验。Alpha 混合位于色键、差异抠图、Bayesian/Closed-Form 抠图之后，是多尺度融合和 Poisson 编辑的最终显示层。它与 Feather Blending 的区别是前者是合成代数，后者负责构造渐变 alpha 或权重。

## 9. 工程选型

| 需求 | 选择 | 原因 |
|---|---|---|
| 普通图层叠加 | 预乘 over | 线性、结合律、适合缓存 |
| 透明背景输出 | 非预乘或预乘 PNG | 需按文件格式约定 |
| 多层合成 | 预乘 alpha | 避免重复除以 alpha |
| 物理正确边缘 | 线性光混合 | 减少亮度错误 |

## 10. 失效场景与诊断

| 症状 | 原因 | 诊断 |
|---|---|---|
| 边缘黑圈/白圈 | 颜色与 alpha 未预乘或空间错误 | 检查预乘标记和线性光 |
| 多层叠加变亮 | 同一层重复合成 | 记录覆盖次数，替换而非累加 |
| 透明像素出现颜色 | alpha=0 仍有非零 RGB | 清零或保持预乘颜色 |
| 输出色域截断 | 编码空间混合或越界 | 线性光混合后再 tone map |

## 11. 与其他算法的关系

入口：[第 11 章](../README.md)。[色键抠图](11-01-chroma-key-matting.md)、[Closed-Form Matting](11-04-closed-form-matting.md) 和 [KNN Matting](11-07-knn-matting.md) 输出 alpha；[Feather Blending](11-10-feather-blending.md) 构造软权重；[Poisson Image Editing 母卡](11-13-poisson-image-editing.md) 在合成前重建颜色。
