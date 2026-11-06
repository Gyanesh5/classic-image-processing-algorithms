---
id: 05-17
title: Harris 角点
chapter: "05"
family:
  - 局部自相关
  - 结构张量
  - 角点响应
status: 复核
first_published: 1988
source: Harris、Stephens 的角点与边缘联合检测工作，正式题录待核验
implementations:
  - OpenCV cornerHarris
  - scikit-image corner_harris
  - 自定义 Gaussian 结构张量 + 响应 + 非极大值抑制
formulation: 离散局部自相关
---

# Harris 角点

Harris 角点检测器用邻域内梯度外积的结构张量描述小平移下的图像变化。两个主方向都有显著变化时给出高响应，单方向变化对应边缘，平坦区域响应接近零。响应本身不是概率，阈值和非极大值抑制决定最终角点。

## 1. 问题与假设

输入是单通道图像 $I:\Omega\to\mathbb{R}$。目标是检测在平移下局部强度自相关明显、且邻近位置不易重复的角点候选。假设输入已按适当尺度平滑，像素间距已知，边界处理明确，目标是强度角点而不是语义角点；曲线高曲率、纹理斑点和交叉线也可能产生高响应。颜色图像必须先定义通道梯度融合，不能默认为任意通道最大值。

## 2. 数学定义

对窗口权重 $w$ 和小位移 $u=(u_1,u_2)$，图像自相关为

$$
E(u)=\sum_{x\in\mathcal W}
w(x)\left[I(x+u)-I(x)\right]^2.
$$

一阶展开 $I(x+u)\approx I(x)+\nabla I(x)^{\mathsf T}u$ 后，

$$
E(u)\approx u^{\mathsf T}\mathbf M u,
\qquad
\mathbf M=
\sum_{x\in\mathcal W}w(x)
\nabla I(x)\nabla I(x)^{\mathsf T}.
$$

把 $\mathbf M$ 的较大、较小特征值记为 $\lambda_1\geq\lambda_2\geq0$。Harris 响应常用

$$
R=\det(\mathbf M)-\kappa\,\operatorname{tr}(\mathbf M)^2
=\lambda_1\lambda_2-\kappa(\lambda_1+\lambda_2)^2,
$$

其中 $\kappa$ 是无量纲参数。也可使用归一化响应 $R/(\operatorname{tr}\mathbf M)^2+\epsilon$，但不同定义改变阈值解释。离散梯度应包含像素间距

$$
g_1=\frac{I[r+1,c]-I[r-1,c]}{2h_1},
\qquad
g_2=\frac{I[r,c+1]-I[r,c-1]}{2h_2}.
$$

## 3. 核心推导

$\mathbf M$ 对称半正定，因此可作特征分解 $\mathbf M=\lambda_1 e_1e_1^{\mathsf T}+\lambda_2e_2e_2^{\mathsf T}$。自相关在特征方向上的曲率分别是 $\lambda_1,\lambda_2$：

$$
E(u)=\lambda_1(e_1^{\mathsf T}u)^2+
\lambda_2(e_2^{\mathsf T}u)^2.
$$

边缘只有一个显著特征值，平坦区两者都小，角点要求两者都大。Harris 用行列式和迹避免每次显式特征分解；若不希望 $\kappa$ 的负值过强，可使用 $\lambda_2$ 响应（Shi-Tomasi）。经典流程还包括局部极大值抑制、阈值和角点坐标亚像素修正。

## 4. 解的性质

结构张量对正交坐标旋转协变，因此理想连续模型下响应对角点旋转不变；离散梯度和窗口采样使其只近似旋转等变。正比例亮度缩放使 $\mathbf M$ 和 $R$ 按平方缩放，绝对阈值不可复用；加常数完全消失。重复纹理会出现多个等价角点，单一窗口无法区分。边界处缺少邻域像素，零填充会制造高梯度，复制边界会抑制但改变局部统计。平移后角点位置随离散网格和插值近似移动。

## 5. 离散算法

```text
Algorithm 1: Harris 角点检测
1. 固定灰度/线性通道、像素间距、平滑 sigma、窗口 rho、kappa、边界。
2. 计算平滑梯度 g1,g2，并形成 g1^2,g1g2,g2^2。
3. 用非负窗口核求和得到 M 的三个独立分量。
4. 计算 det(M)-kappa*trace(M)^2，并标记可能的数值异常。
5. 在空间邻域做非极大值抑制；比较前处理边界。
6. 按响应阈值筛选，并按间距抑制重复角点。
7. 可选地用局部二次模型/梯度精化到亚像素坐标。
```

## 6. 参数与尺度

预平滑尺度 $\sigma$ 决定噪声和小纹理，积分尺度 $\rho$ 决定角点空洞与邻近结构混合；窗口越大对角点定位越粗。$\kappa$ 通常取小正数，但不同归一化下不能盲抄。阈值可用相对最大响应、分位数或绝对结构张量表值；后者的单位是强度平方/长度平方。多分辨率检测需每层重新定义阈值和抑制半径。

## 7. 复杂度与数值问题

计算梯度、三项外积和可分离窗口求和通常为 $O(HW)$（大窗口直接卷积为 $O(HWK)$），存储 $O(HW)$；候选排序/非极大值抑制另计。整数 8 位输入在外积和窗口求和时容易溢出，应转为浮点或足够位宽。$\operatorname{tr}^2$ 与 $\det$ 可能相近，直接相减损失有效位；高动态范围应先检查尺度归一化。$\kappa$ 过大时边缘可能产生负响应，接近零的响应不要只靠符号筛选。

## 8. 历史来源与关系

Harris 与 Stephens 在 1988 年提出用自相关矩阵联合检测角点和边缘，正式题名、会议/期刊与出版信息待核验。其局部矩阵与 [结构张量](04-07-structure-tensor.md) 属于同一数学对象。Shi-Tomasi 用最小特征值替代 Harris 组合响应，常用于跟踪；FAST 则用环形强度测试直接加速角点检测。本卡不列未核验 DOI。

## 9. 工程选型

| 需求 | 选择 | 后果 |
|---|---|---|
| 经典角点基线 | Harris 响应 | 稳定，参数少但阈值敏感 |
| 跟踪角点 | Shi-Tomasi/最小特征值 | 与光流可用性对应 |
| 低延迟 | FAST/尺度金字塔 | 速度快，旋转/尺度需专门处理 |
| 边缘区分 | 两个特征值或行列式项 | 比单梯度更可靠 |
| 多尺度 | 金字塔 Harris | 要重标定窗口和阈值 |

## 10. 失效场景与诊断

| 现象 | 原因 | 最小诊断 |
|---|---|---|
| 图像边界一圈角点 | 零填充制造梯度 | 常数图与边界模式对比 |
| 边缘被大量检测 | 只用迹或阈值过低 | 显示 lambda1,lambda2 |
| 正确角点响应为负 | kappa/归一化不匹配 | 改用最小特征值验证 |
| 整幅图响应接近零 | 灰度缩放或整数溢出 | 检查梯度/矩阵量级 |
| 旋转后漏检 | 离散窗口和梯度各向异性 | 旋转合成棋盘格测试 |

## 11. 与其他算法的关系

相关入口：[第 05 章](../README.md)、[Shi-Tomasi](05-18-shi-tomasi-corner-detector.md)、[FAST](05-19-fast-corner-detector.md)、[SIFT](05-22-sift.md)、[结构张量](04-07-structure-tensor.md)、[Canny](05-07-canny-edge-detection.md)。Harris 是结构张量角点判据的代表；SIFT 在尺度空间用 Hessian 选点而非 Harris 自相关。
