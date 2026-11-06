---
id: "11-14"
title: Mixed Gradient Poisson Editing
chapter: "11"
family:
  - 梯度域
  - Poisson 编辑
  - 混合梯度
status: 复核
first_published: 2003-2004
source: Poisson 图像编辑的混合梯度变体；题录状态见第 12 节
implementations:
  - OpenCV seamlessClone 的 MIXED_CLONE
  - 自定义稀疏 Poisson 求解
formulation: 变分 / 离散稀疏线性系统
---

# Mixed Gradient Poisson Editing

> 混合梯度 Poisson 编辑在源图梯度与目标图梯度之间逐点或逐边选择更强者，再把选出的向量场积分为图像。它能让插入区域既带入源对象的结构，又保留目标图中的强边缘。

## 1. 问题与假设
给定目标图像 $T$、源图像 $S$ 和编辑区域 $\Omega$，目标是重建 $F$，使其在 $\Omega$ 内部近似匹配混合梯度场，并在边界 $\partial\Omega$ 上与 $T$ 连续。

本卡假设：

- $S$ 与 $T$ 已对齐到同一像素网格，且区域边界可信。
- 梯度在声明的颜色空间中计算；跨颜色空间比较梯度幅值没有自动的物理意义。
- 逐点选择使用固定规则，不随求解迭代改变；因此选定引导场后仍是二次变分问题。
- 对彩色图，通常按通道计算梯度，或使用共享的梯度幅值规则；两种方式会产生不同色边。
- 掩码边界可以是硬约束、软羽化约束或带数据项的近似边界，必须在离散系统中区分。

## 2. 数学定义
在连续域中，令 $g_S=\nabla S$，$g_T=\nabla T$。逐点混合规则可写为：

$$ \mathbf v(x) = \begin{cases} g_S(x), & \|g_S(x)\|_2\ge\|g_T(x)\|_2,\\ g_T(x), & \text{otherwise}, \end{cases} \qquad x\in\Omega. $$

等号处的选择是约定，不改变概念，但会影响可重复实现。重建能量为：

$$ \min_F \int_{\Omega}\|\nabla F-\mathbf v\|_2^2\,dx \quad \text{s.t.} \quad F|_{\partial\Omega}=T|_{\partial\Omega}. $$

其 Euler-Lagrange 方程是带 Dirichlet 边界的 Poisson 方程：

$$ \Delta F=\nabla\cdot\mathbf v \quad\text{in }\Omega. $$

离散后在内部像素集合上求解：

$$ L_{\Omega}\mathbf f_{\Omega}=\mathbf b, $$

其中 $L_{\Omega}$ 是四邻域或八邻域图拉普拉斯，右端项包含固定边界值和选定梯度。边界外不参与求解；若改用 Neumann 边界，必须增加额外数据项或约束以消除常数零空间。

## 3. 核心推导
固定 $\mathbf v$ 后，对能量求一阶变分：

$$ \delta J = 2\int_{\Omega} \langle\nabla F-\mathbf v,\nabla\delta F\rangle\,dx. $$

分部积分得：

$$ -2\int_{\Omega} \langle\Delta F-\nabla\cdot\mathbf v,\delta F\rangle\,dx +2\int_{\partial\Omega} \langle\nabla F-\mathbf v,\mathbf n\rangle\delta F\,ds. $$

在内部令第一项为零得到 Poisson 方程；在 Dirichlet 边界上 $\delta F=0$，于是边界值直接固定。离散时，将每个有向边的梯度差与选定边梯度对应，得到五点或九点稀疏系统。

混合规则只选择已有梯度，不会凭空产生源和目标都不存在的边缘。若两图的梯度方向冲突，最小二乘积分会给出一个折中势函数，而不是逐点精确满足所有边梯度。

## 4. 解的性质
- 固定边界和选定引导场时，能量严格凸；内部解唯一。
- 若目标梯度在整区被选中，解趋近于目标图；若源梯度在整区被选中，解趋近于普通 Poisson 克隆。
- 选择算子是逐点非线性操作，但求解阶段仍是线性系统。
- 边界颜色决定解的绝对偏移；只匹配梯度不能确定常数项。
- 强目标边缘可以穿过插入区域，但也可能在颜色差异大时形成不真实的纹理连接。
- 不连续的方向选择会产生不可积向量场；此时 Poisson 解是其最小二乘投影。

## 5. 离散算法
```text
Algorithm 1: Mixed gradient Poisson editing
1. 对齐 S、T，建立内部区域掩码和边界索引。
2. 用声明的前向/中心差分计算 gS 和 gT。
3. 对每条内部边或每个像素比较梯度幅值并生成 v。
4. 组装稀疏图拉普拉斯 L，写入固定边界值和 div(v)。
5. 用共轭梯度、多重网格或稀疏直接法求解 L f = b。
6. 将 f 写回 T，并在掩码外保持目标像素不变。
7. 记录梯度选择规则、边界宽度和求解残差。
```

对彩色图，若按通道独立选择，可能在各通道选择不同方向；应检查是否出现色边。

## 6. 参数与尺度
混合规则的主要参数是梯度范数定义、差分核、邻域结构和掩码边界宽度。若使用软掩码 $W$，可将边界约束改为数据项或加权边界，但这会改变目标函数，不能继续称为纯 Dirichlet 问题。

求解容差、预条件器和正则项影响数值结果。像素间距、核缩放和图像范围会改变梯度幅值与 Poisson 右端项，跨分辨率比较参数时应重新标定。

## 7. 复杂度与数值问题
设区域内像素数为 $n$，边数为 $m$，则梯度计算为 $O(n)$，稀疏矩阵存储为 $O(n+m)$，共轭梯度每轮为 $O(n+m)$。总时间取决于迭代次数，直接法通常为超线性并可能消耗大量内存。

若掩码狭长、颜色跨度大或边界条件不连续，条件数会升高。应监测残差、迭代次数、边界梯度误差和最终区域的低频漂移。选择规则在平坦区域容易受噪声影响，可先对输入做可解释的预处理，但必须说明它改变了引导场。

## 8. 历史来源与关系
混合梯度 Poisson 编辑属于 Pérez、Gangnet 与 Blake 在 2003 年建立的梯度域编辑家族，具体变体的题录年份与版本信息待核验。候选清单将本条目列为 2003-2004 年方法；本卡不填写未经核验的 DOI。

它与标准 Poisson Image Editing 的区别仅在引导场构造；与 Screened Poisson 的区别是后者增加像素数据项；与 Membrane Interpolation 的区别是后者不引入源结构梯度。

## 9. 工程选型
| 需求 | 引导场 | 求解路线 |
|---|---|---|
| 保留目标强边缘 | 源/目标逐边取较强梯度 | 稀疏 Poisson |
| 普通无缝粘贴 | 只用源梯度 | 标准 Poisson |
| 抑制颜色漂移 | 加像素数据项 | Screened Poisson |
| 实时预览 | 粗网格混合梯度 | 多重网格或降采样 |
| 透明边缘 | 羽化掩码或 alpha 约束 | 带数据项的变分模型 |

## 10. 失效场景与诊断
| 现象 | 可能原因 | 最小诊断 |
|---|---|---|
| 区域内部出现新接缝 | 梯度选择方向频繁翻转 | 可视化 \|gS\|-\|gT\| 与选择边 |
| 插入对象纹理消失 | 目标边缘持续胜出 | 临时固定为源梯度对照 |
| 色边 | 各通道选择不一致 | 统一选择规则后比较通道结果 |
| 颜色整体漂移 | 边界或低频项不一致 | 检查边界值和区域均值 |
| 求解很慢 | 掩码大且条件数高 | 记录 CG 残差与迭代数 |

## 11. 与其他算法的关系
- [Poisson Image Editing](11-13-poisson-image-editing.md) 是本卡的固定源梯度母方法。
- [Screened Poisson Reconstruction](11-15-screened-poisson-reconstruction.md) 增加数据项以稳定低频。
- [Membrane Interpolation](11-16-membrane-interpolation.md) 提供无引导梯度的 Laplace 对照。
- 梯度域概念见[梯度域](../concepts/梯度域.md)。
